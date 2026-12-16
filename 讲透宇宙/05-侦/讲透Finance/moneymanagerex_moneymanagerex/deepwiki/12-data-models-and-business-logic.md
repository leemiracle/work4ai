<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 12 Data Models and Business Logic · fetched 2026-11-12 -->

# Data Models and Business Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/assetspanel.cpp](src/assetspanel.cpp)
- [src/assetspanel.h](src/assetspanel.h)
- [src/billsdepositspanel.cpp](src/billsdepositspanel.cpp)
- [src/billsdepositspanel.h](src/billsdepositspanel.h)
- [src/budgetingpanel.cpp](src/budgetingpanel.cpp)
- [src/budgetingpanel.h](src/budgetingpanel.h)
- [src/dbwrapper.cpp](src/dbwrapper.cpp)
- [src/dbwrapper.h](src/dbwrapper.h)
- [src/mmex.cpp](src/mmex.cpp)
- [src/mmex.h](src/mmex.h)
- [src/mmpanelbase.cpp](src/mmpanelbase.cpp)
- [src/mmpanelbase.h](src/mmpanelbase.h)
- [src/model/Model_Stock.cpp](src/model/Model_Stock.cpp)
- [src/model/Model_Stock.h](src/model/Model_Stock.h)
- [src/model/Model_StockHistory.cpp](src/model/Model_StockHistory.cpp)
- [src/model/Model_StockHistory.h](src/model/Model_StockHistory.h)
- [src/model/Model_Translink.h](src/model/Model_Translink.h)
- [src/stocks_list.cpp](src/stocks_list.cpp)
- [src/stocks_list.h](src/stocks_list.h)
- [src/stockspanel.cpp](src/stockspanel.cpp)
- [src/stockspanel.h](src/stockspanel.h)

</details>



## Purpose and Scope

This page documents the data model layer in MoneyManagerEx, which provides the business logic and data access interface between the UI layer and the SQLite database. The Model classes implement the repository pattern with singleton instances, caching, and CRUD operations.

For information about the database schema and upgrades, see [Database Management](#2.1). For transaction UI dialogs that use these models, see [Transaction Management](#4).

---

## Model Architecture

### Base Model Pattern and Template Structure

All data models inherit from a templated `Model<DB_Table>` base class that provides generic CRUD operations, caching, and database access. Each model maps to a specific database table defined by the `DB_Table_*_V1` schema classes.

**Diagram: Model Class Hierarchy**

```mermaid
classDiagram
    class Model~DB_Table~ {
        +instance(db)$ Model
        +instance()$ Model
        +get(id) Data*
        +all() Data_Set
        +find(predicate) Data_Set
        +save(data) int64
        +remove(id) bool
        +destroy_cache()
        #db_ wxSQLite3Database*
        #cache_ Data_Set
        #preload()
    }
    
    class Model_Category {
        +full_name(id)$ wxString
        +sub_category(data) Data_Set
        +sub_tree(data) Data_Set
        +is_hidden(id)$ bool
        +is_used(id)$ bool
    }
    
    class Model_Payee {
        +get(name) Data*
        +is_used(id)$ bool
        +is_hidden(data)$ bool
        +FilterPayees(pattern) wxArrayString
    }
    
    class Model_Checking {
        +type_id(data)$ TYPE_ID
        +status_id(data)$ STATUS_ID
        +splittransaction(id) Data_Set
        +toUSDConversionRate(id) double
    }
    
    class Model_Account {
        +type_id(data)$ TYPE_ID
        +status_id(data)$ STATUS_ID
        +FAVORITEACCT(data)$ bool
        +is_used(data)$ bool
    }
    
    class DB_Table_CATEGORY_V1 {
        +CATEGID int64
        +CATEGNAME wxString
        +PARENTID int64
        +ACTIVE bool
    }
    
    class DB_Table_PAYEE_V1 {
        +PAYEEID int64
        +PAYEENAME wxString
        +CATEGID int64
        +PATTERN wxString
    }
    
    Model~DB_Table~ <|-- Model_Category
    Model~DB_Table~ <|-- Model_Payee
    Model~DB_Table~ <|-- Model_Checking
    Model~DB_Table~ <|-- Model_Account
    
    Model_Category ..> DB_Table_CATEGORY_V1
    Model_Payee ..> DB_Table_PAYEE_V1
```

**Sources:** [src/model/Model_Category.h:20-88](), [src/model/Model_Payee.h:20-80]()

---

### Singleton Pattern Implementation

Each model is implemented as a singleton to ensure a single instance manages the database table and cache. There are two `instance()` methods:

1. **`instance(wxSQLite3Database* db)`** - Initializes or resets the singleton with a database connection
2. **`instance()`** - Returns the existing singleton instance

**Diagram: Model Initialization and Access**

```mermaid
sequenceDiagram
    participant App as mmGUIFrame
    participant ModelCat as Model_Category::instance()
    participant Singleton as Singleton~Model_Category~
    participant DB as wxSQLite3Database
    
    App->>ModelCat: instance(db)
    ModelCat->>Singleton: instance()
    Singleton-->>ModelCat: Model_Category&
    ModelCat->>ModelCat: db_ = db
    ModelCat->>ModelCat: ensure(db)
    ModelCat->>ModelCat: destroy_cache()
    ModelCat->>ModelCat: preload()
    ModelCat->>DB: SELECT * FROM CATEGORY_V1
    DB-->>ModelCat: All rows
    ModelCat->>ModelCat: cache_ populated
    ModelCat-->>App: Model_Category&
    
    Note over App,ModelCat: Later access
    App->>ModelCat: instance()
    ModelCat-->>App: Cached instance
```

**Sources:** [src/model/Model_Category.cpp:37-57](), [src/model/Model_Payee.cpp:34-53]()

---

### Database Table Mapping

Each model class is parameterized with a `DB_Table_*_V1` class that defines the schema, column names, and data types. The base `Model<>` template uses this information to generate SQL queries automatically.

| Model Class | Database Table | Key Fields | Purpose |
|-------------|----------------|------------|---------|
| `Model_Category` | `CATEGORY_V1` | `CATEGID`, `CATEGNAME`, `PARENTID` | Hierarchical transaction categories |
| `Model_Payee` | `PAYEE_V1` | `PAYEEID`, `PAYEENAME`, `PATTERN` | Transaction payees with pattern matching |
| `Model_Checking` | `CHECKINGACCOUNT_V1` | `TRANSID`, `ACCOUNTID`, `PAYEEID`, `CATEGID` | Transaction records |
| `Model_Splittransaction` | `SPLITTRANSACTIONS_V1` | `SPLITTRANSID`, `TRANSID`, `CATEGID` | Split category entries |
| `Model_Billsdeposits` | `BILLSDEPOSITS_V1` | `BDID`, `ACCOUNTID`, `NEXTOCCURRENCEDATE` | Scheduled/recurring transactions |
| `Model_Account` | `ACCOUNTLIST_V1` | `ACCOUNTID`, `ACCOUNTNAME`, `ACCOUNTTYPE` | Financial accounts |
| `Model_Currency` | `CURRENCYFORMATS_V1` | `CURRENCYID`, `CURRENCY_SYMBOL` | Currency definitions |
| `Model_Tag` | `TAG_V1` | `TAGID`, `TAGNAME` | Transaction tags |
| `Model_Taglink` | `TAGLINK_V1` | `TAGLINKID`, `REFTYPE`, `REFID`, `TAGID` | Many-to-many tag associations |
| `Model_CustomFieldData` | `CUSTOMFIELDDATA_V1` | `FIELDID`, `REFID`, `CONTENT` | User-defined field values |

**Sources:** [src/model/Model_Category.h:28](), [src/model/Model_Payee.h:27]()

---

## Model Lifecycle and Caching

### Initialization Sequence

Models are initialized during application startup when `mmGUIFrame` calls `InitializeModelTables()`. This establishes the database connection and preloads frequently-accessed data into memory.

**Diagram: Model Initialization Flow**

```mermaid
flowchart TD
    Start["mmGUIFrame constructor"]
    OpenDB["openFile(fileName)"]
    CreateDB["createDataStore()"]
    InitModels["InitializeModelTables()"]
    
    InitCat["Model_Category::instance(db)"]
    InitPayee["Model_Payee::instance(db)"]
    InitAcct["Model_Account::instance(db)"]
    InitCheck["Model_Checking::instance(db)"]
    InitOther["Other models..."]
    
    CacheLoad["preload() - Load all records"]
    CacheReady["Cache populated"]
    Ready["Models ready for use"]
    
    Start --> OpenDB
    OpenDB --> CreateDB
    CreateDB --> InitModels
    InitModels --> InitCat
    InitModels --> InitPayee
    InitModels --> InitAcct
    InitModels --> InitCheck
    InitModels --> InitOther
    
    InitCat --> CacheLoad
    InitPayee --> CacheLoad
    InitAcct --> CacheLoad
    InitCheck --> CacheLoad
    InitOther --> CacheLoad
    
    CacheLoad --> CacheReady
    CacheReady --> Ready
```

**Sources:** [src/mmframe.cpp:241-367]()

---

### Caching Strategy

Models use an in-memory cache (`cache_` member) that stores all records for reference data tables (categories, payees, accounts) and is populated on demand for transaction tables. This reduces database queries during normal operation.

**Cache Operations:**

- **`preload()`** - Loads all records from the database into `cache_`
- **`destroy_cache()`** - Clears the cache, forcing reload on next access
- **`all()`** - Returns all cached records
- **`get(id)`** - Retrieves a single record from cache by ID

**Sources:** [src/model/Model_Category.cpp:41-50](), [src/model/Model_Payee.cpp:38-47]()

---

## CRUD Operations

### Creating Records

New records are created using the `create()` method, which returns a pointer to a new `Data` structure. After populating fields, call `save()` to persist to the database.

```cpp
// Example from payeedialog.cpp
Model_Payee::Data* payee = Model_Payee::instance().create();
payee->PAYEENAME = name;
payee->CATEGID = categoryId;
int64 payeeId = Model_Payee::instance().save(payee);
```

**Sources:** [src/payeedialog.cpp:215-217]()

---

### Reading Records

Records can be retrieved using several methods:

- **`get(id)`** - Single record by primary key
- **`all()`** - All records
- **`find(predicate)`** - Filtered records using lambda predicates
- **`all(sort_column)`** - All records sorted by column

```cpp
// Get category by ID
Model_Category::Data* cat = Model_Category::instance().get(categId);

// Find all active categories
auto active = Model_Category::instance().find(Model_Category::ACTIVE(1));

// Get all categories sorted by name
auto sorted = Model_Category::instance().all(Model_Category::COL_CATEGNAME);
```

**Sources:** [src/model/Model_Category.cpp:58-70]()

---

### Updating Records

To update a record, retrieve it, modify the fields, and call `save()` again. The `save()` method detects existing records by ID and performs an UPDATE.

```cpp
// Example from categdialog.cpp
Model_Category::Data* category = Model_Category::instance().get(categId);
category->CATEGNAME = newName;
Model_Category::instance().save(category);
```

**Sources:** [src/categdialog.cpp:600-650]()

---

### Deleting Records

Records are deleted using `remove(id)`. Models typically check for usage before allowing deletion to maintain referential integrity.

```cpp
// Check if category is in use before deleting
if (!Model_Category::is_used(categId)) {
    Model_Category::instance().remove(categId);
}
```

**Sources:** [src/categdialog.cpp:700-750]()

---

## Core Model Types

### Transaction Models

Transaction models store financial transaction data and related information.

**Diagram: Transaction Model Relationships**

```mermaid
erDiagram
    Model_Checking ||--o{ Model_Splittransaction : "has splits"
    Model_Checking }o--|| Model_Account : "from account"
    Model_Checking }o--|| Model_Payee : "paid to"
    Model_Checking }o--|| Model_Category : "categorized as"
    Model_Checking ||--o{ Model_Taglink : "tagged with"
    Model_Checking ||--o{ Model_CustomFieldData : "has custom fields"
    
    Model_Billsdeposits ||--o{ Model_Budgetsplittransaction : "has splits"
    Model_Billsdeposits }o--|| Model_Account : "from account"
    Model_Billsdeposits }o--|| Model_Payee : "paid to"
    Model_Billsdeposits }o--|| Model_Category : "categorized as"
    Model_Billsdeposits ||--o{ Model_Taglink : "tagged with"
    
    Model_Checking {
        int64 TRANSID PK
        int64 ACCOUNTID FK
        int64 TOACCOUNTID FK
        int64 PAYEEID FK
        int64 CATEGID FK
        string TRANSCODE
        double TRANSAMOUNT
        string TRANSDATE
        string STATUS
        string NOTES
    }
    
    Model_Splittransaction {
        int64 SPLITTRANSID PK
        int64 TRANSID FK
        int64 CATEGID FK
        double SPLITTRANSAMOUNT
        string NOTES
    }
    
    Model_Billsdeposits {
        int64 BDID PK
        int64 ACCOUNTID FK
        int64 PAYEEID FK
        int64 CATEGID FK
        string NEXTOCCURRENCEDATE
        int REPEATS
        string STATUS
    }
```

**Key Transaction Model Methods:**

- **`Model_Checking::type_id(data)`** - Returns transaction type (Withdrawal, Deposit, Transfer)
- **`Model_Checking::status_id(data)`** - Returns transaction status (None, Reconciled, Void, etc.)
- **`Model_Checking::splittransaction(transid)`** - Retrieves split categories for a transaction
- **`Model_Billsdeposits::autoExecuteManual()`** - Checks if scheduled transaction requires user confirmation
- **`Model_Billsdeposits::autoExecuteSilent()`** - Checks if scheduled transaction auto-executes

**Sources:** [src/mmframe.cpp:534-656]()

---

### Reference Data Models

Reference data models store master data that transactions reference: categories, payees, accounts, and currencies.

#### Model_Category

Manages hierarchical transaction categories. Categories can have parent-child relationships to create multi-level classification trees.

**Key Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get(name, parentid)` | Find category by name and parent | `Data*` |
| `full_name(categId)` | Get full hierarchical name with delimiters | `wxString` |
| `sub_category(data)` | Get immediate child categories | `Data_Set` |
| `sub_tree(data)` | Get entire subtree of descendants | `Data_Set` |
| `is_hidden(categId)` | Check if category is hidden | `bool` |
| `is_used(categId)` | Check if category is referenced by transactions | `bool` |

**Category Full Name Generation:**

```cpp
// Example: "Income:Salary" or "Expenses:Food:Groceries"
wxString fullName = Model_Category::full_name(categId, ":");
```

The `full_name()` method recursively builds the category path by traversing parent relationships.

**Sources:** [src/model/Model_Category.cpp:58-120](), [src/model/Model_Category.h:45-85]()

---

#### Model_Payee

Manages transaction payees (recipients or payers). Includes pattern matching for automatic payee assignment during import.

**Key Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get(name)` | Find payee by exact name | `Data*` |
| `is_used(data)` | Check if payee is referenced | `bool` |
| `is_hidden(data)` | Check if payee is hidden | `bool` |
| `FilterPayees(pattern)` | Find payees matching wildcard pattern | `wxArrayString` |

**Payee Pattern Field:**

The `PATTERN` field stores a JSON array of wildcard/regex patterns for matching imported transaction descriptions:

```json
{
  "0": "AMAZON*",
  "1": "regex:^AMZN.*MKTPLACE"
}
```

During import, transaction descriptions are tested against each pattern in order. Patterns support:
- Wildcard characters: `?` (single char), `*` (multiple chars)
- Regex prefix: `regex:` followed by regular expression

**Sources:** [src/model/Model_Payee.cpp:55-100](), [src/payeedialog.cpp:172-196]()

---

## Business Logic Implementation

### Category Hierarchy Management

Categories support unlimited nesting levels. The hierarchy is maintained through the `PARENTID` foreign key, which references another category's `CATEGID` (or -1 for root categories).

**Diagram: Category Tree Operations**

```mermaid
flowchart TD
    Root["Category: Income (PARENTID=-1)"]
    Cat1["Category: Salary (PARENTID=Income.ID)"]
    Cat2["Category: Bonus (PARENTID=Income.ID)"]
    Cat3["Category: Expenses (PARENTID=-1)"]
    Cat4["Category: Food (PARENTID=Expenses.ID)"]
    Cat5["Category: Groceries (PARENTID=Food.ID)"]
    
    Root --> Cat1
    Root --> Cat2
    Cat3 --> Cat4
    Cat4 --> Cat5
    
    FullName["full_name(Groceries.ID)\n returns 'Expenses:Food:Groceries'"]
    SubCat["sub_category(Food)\n returns [Groceries]"]
    SubTree["sub_tree(Expenses)\n returns [Food, Groceries]"]
    
    style FullName fill:#f9f9f9
    style SubCat fill:#f9f9f9
    style SubTree fill:#f9f9f9
```

**Full Name Algorithm:**

The `full_name()` method builds the complete path by recursively traversing parent categories:

1. Start with the target category
2. Retrieve parent category by `PARENTID`
3. Prepend parent name with delimiter
4. Repeat until `PARENTID = -1` (root)

**Sources:** [src/model/Model_Category.cpp:95-120]()

---

### Category Tree Navigation

**`sub_category(data)`** - Returns immediate children only:
```cpp
// Get direct children of "Expenses"
Model_Category::Data* expenses = /* ... */;
auto children = Model_Category::sub_category(expenses);
// Returns: [Food, Transportation, Utilities, ...]
```

**`sub_tree(data)`** - Returns entire subtree recursively:
```cpp
// Get all descendants of "Expenses"
auto allDescendants = Model_Category::sub_tree(expenses);
// Returns: [Food, Groceries, Restaurants, Transportation, Gas, ...]
```

**Sources:** [src/model/Model_Category.cpp:72-94]()

---

### Payee Pattern Matching

During transaction import, the system automatically assigns payees by matching transaction descriptions against stored patterns.

**Diagram: Payee Pattern Matching Flow**

```mermaid
flowchart TD
    Import["Import transaction\nDescription: 'AMAZON MKTPLACE PMT'"]
    GetPayees["Model_Payee::instance().all()"]
    Loop["For each payee with PATTERN"]
    ParseJSON["Parse PATTERN JSON"]
    TestPatterns["Test each pattern in order"]
    
    WildcardTest{"Pattern\ntype?"}
    RegexTest["Regex match:\nregex:^AMZN.*"]
    WildcardMatch["Wildcard match:\nAMAZON*"]
    
    Match["Match found"]
    AssignPayee["Assign PAYEEID to transaction"]
    NoMatch["Continue to next payee"]
    
    Import --> GetPayees
    GetPayees --> Loop
    Loop --> ParseJSON
    ParseJSON --> TestPatterns
    TestPatterns --> WildcardTest
    
    WildcardTest -->|wildcard| WildcardMatch
    WildcardTest -->|regex:| RegexTest
    
    WildcardMatch -->|matches| Match
    RegexTest -->|matches| Match
    WildcardMatch -->|no match| NoMatch
    RegexTest -->|no match| NoMatch
    
    Match --> AssignPayee
    NoMatch --> Loop
```

**Pattern Storage Format:**

Patterns are stored as JSON with numeric keys representing priority order:

```json
{
  "0": "STARBUCKS*",
  "1": "regex:^SBX\\s+\\d+"
}
```

Pattern 0 is tested first. The first matching pattern assigns the payee.

**Sources:** [src/payeedialog.cpp:172-196](), [src/model/Model_Payee.cpp:55-100]()

---

### Data Validation Rules

Models implement validation through static methods and pre-save checks. Common validation patterns:

**Referential Integrity:**
```cpp
// Check if category is referenced before deletion
bool Model_Category::is_used(int64 id) {
    // Check Model_Checking
    if (!Model_Checking::instance().find(
        Model_Checking::CATEGID(id)).empty())
        return true;
    
    // Check Model_Billsdeposits
    if (!Model_Billsdeposits::instance().find(
        Model_Billsdeposits::CATEGID(id)).empty())
        return true;
    
    // Check split transactions
    if (!Model_Splittransaction::instance().find(
        Model_Splittransaction::CATEGID(id)).empty())
        return true;
    
    return false;
}
```

**Business Rules Enforced:**

- Categories cannot be deleted if used by transactions
- Payees cannot be deleted if referenced by transactions or scheduled transactions
- Accounts cannot be deleted if they have transaction history
- Transaction dates cannot precede account opening date
- Reconciled transactions cannot be modified if statement is locked
- Transfer transactions must have valid source and destination accounts

**Sources:** [src/model/Model_Category.cpp:122-160](), [src/accountdialog.cpp:521-542]()

---

### Model Usage in Dialogs

UI components interact with models through the singleton instances. Typical pattern:

**Diagram: Dialog-Model Interaction Pattern**

```mermaid
sequenceDiagram
    participant User
    participant Dialog as mmCategDialog
    participant Model as Model_Category
    participant DB as Database
    
    User->>Dialog: Open dialog
    Dialog->>Model: instance()
    Model-->>Dialog: Model_Category&
    Dialog->>Model: all(COL_CATEGNAME)
    Model-->>Dialog: sorted categories
    Dialog->>Dialog: fillControls() - populate tree
    
    User->>Dialog: Add new category
    Dialog->>Model: create()
    Model-->>Dialog: Data* (new record)
    Dialog->>Dialog: Set CATEGNAME, PARENTID
    Dialog->>Model: save(data)
    Model->>DB: INSERT INTO CATEGORY_V1
    DB-->>Model: CATEGID
    Model->>Model: Update cache
    Model-->>Dialog: CATEGID
    
    User->>Dialog: Edit category
    Dialog->>Model: get(id)
    Model-->>Dialog: Data*
    Dialog->>Dialog: Modify fields
    Dialog->>Model: save(data)
    Model->>DB: UPDATE CATEGORY_V1
    Model->>Model: Update cache
    
    User->>Dialog: Delete category
    Dialog->>Model: is_used(id)
    Model->>Model: Check transactions
    Model-->>Dialog: false (not used)
    Dialog->>Model: remove(id)
    Model->>DB: DELETE FROM CATEGORY_V1
    Model->>Model: Update cache
```

**Sources:** [src/categdialog.cpp:186-246](), [src/payeedialog.cpp:715-850]()

---

## Model Shutdown and Cleanup

When the application closes, models are cleaned up through the `ShutdownDatabase()` method which:

1. Saves statistics to `Model_Usage`
2. Marks database as not in use via `Model_Infotable`
3. Destroys all model caches
4. Closes database connection

```cpp
void mmGUIFrame::ShutdownDatabase() {
    if (!m_db) return;
    
    if (!Model_Infotable::instance().cache_.empty()) {
        if (!db_lockInPlace)
            Model_Infotable::instance().setBool("ISUSED", false);
    }
    
    m_db->Close();
    m_db.reset();
    
    for (auto& model : m_all_models)
        model->destroyCache();
}
```

**Sources:** [src/mmframe.cpp:415-429]()

---

## Summary

The data model layer in MoneyManagerEx provides:

- **Abstraction**: Shields UI from database details through repository pattern
- **Caching**: In-memory cache reduces database queries for reference data
- **Singleton Pattern**: Single instance per model ensures consistency
- **Type Safety**: Template-based design with strongly-typed `Data` structures
- **Business Logic**: Hierarchical categories, pattern matching, validation rules
- **Referential Integrity**: Usage checks prevent orphaned references

All database access flows through these model classes, making them the authoritative source for business logic and data operations.

---

