<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 4 Transaction Management · fetched 2026-11-12 -->

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/billsdepositsdialog.cpp](src/billsdepositsdialog.cpp)
- [src/billsdepositsdialog.h](src/billsdepositsdialog.h)
- [src/filtertransdialog.cpp](src/filtertransdialog.cpp)
- [src/filtertransdialog.h](src/filtertransdialog.h)
- [src/mmSimpleDialogs.cpp](src/mmSimpleDialogs.cpp)
- [src/mmSimpleDialogs.h](src/mmSimpleDialogs.h)
- [src/mmchecking_list.cpp](src/mmchecking_list.cpp)
- [src/mmchecking_list.h](src/mmchecking_list.h)
- [src/mmcheckingpanel.cpp](src/mmcheckingpanel.cpp)
- [src/mmcheckingpanel.h](src/mmcheckingpanel.h)
- [src/reports/transactions.cpp](src/reports/transactions.cpp)
- [src/reports/transactions.h](src/reports/transactions.h)
- [src/splittransactionsdialog.cpp](src/splittransactionsdialog.cpp)
- [src/splittransactionsdialog.h](src/splittransactionsdialog.h)
- [src/transdialog.cpp](src/transdialog.cpp)
- [src/transdialog.h](src/transdialog.h)

</details>



## Overview

Transaction management is the core subsystem of MoneyManagerEx that handles all aspects of recording and managing financial transactions. A transaction represents any movement of money: spending (withdrawals), receiving (deposits), or moving money between accounts (transfers). The system also supports scheduled/recurring transactions and split transactions that can be distributed across multiple categories.

This page provides an architectural overview of the transaction system. For detailed information about specific components:
- [Transaction Entry Dialog (4.1)](#4.1) - Creating and editing transactions
- [Split Transactions (4.2)](#4.2) - Multi-category distribution
- [Scheduled Transactions (4.3)](#4.3) - Recurring transactions
- [Transaction Display and Filtering (4.4)](#4.4) - List view and basic filters
- [Advanced Transaction Filtering (4.5)](#4.5) - Complex multi-criteria filtering

Related systems:
- [Account Management (5.3)](#5.3) - Account configuration and balance tracking
- [Category System (5.1)](#5.1) and [Payee Management (5.2)](#5.2) - Reference data
- [Import and Export System (9)](#9) - Bulk transaction operations

---

## Transaction Types

MMEX supports three fundamental transaction types, defined in `Model_Checking::TRANSCODE`:

| Type | String Value | Enum Constant | Description |
|------|--------------|---------------|-------------|
| Withdrawal | `"Withdrawal"` | `TYPE_ID_WITHDRAWAL` | Money leaving an account (expenses) |
| Deposit | `"Deposit"` | `TYPE_ID_DEPOSIT` | Money entering an account (income) |
| Transfer | `"Transfer"` | `TYPE_ID_TRANSFER` | Money moving between two accounts |

**Database Structure:**
- Withdrawals and Deposits use: `ACCOUNTID` + `PAYEEID` + `CATEGID`
- Transfers use: `ACCOUNTID` + `TOACCOUNTID` (no payee, category optional)

The transaction type is stored as a string in the `TRANSCODE` field and converted to/from `TYPE_ID` enum values using:
- `Model_Checking::type_id(string)` - String to enum
- `Model_Checking::type_name(int)` - Enum to string

**Sources:** [src/model/Model_Checking.h](), [src/transdialog.cpp:461-470](), [src/mmcheckingpanel.cpp:580-583]()

## Transaction States

Each transaction has a reconciliation status stored in the `STATUS` field:

| Status | String Value | Enum Constant | Description |
|--------|--------------|---------------|-------------|
| Unreconciled | `""` (empty) | `STATUS_ID_NONE` | Default state for new transactions |
| Reconciled | `"R"` | `STATUS_ID_RECONCILED` | Transaction verified against bank statement |
| Void | `"V"` | `STATUS_ID_VOID` | Transaction cancelled but kept for records |
| Follow Up | `"F"` | `STATUS_ID_FOLLOWUP` | Requires attention or additional action |
| Duplicate | `"D"` | `STATUS_ID_DUPLICATE` | Marked as potential duplicate |

Status conversions use similar pattern as transaction types:
- `Model_Checking::status_id(string)` - String to enum
- `Model_Checking::status_name(int)` - Enum to string
- `Model_Checking::status_key(int)` - Enum to string value

**Soft Delete:** Transactions are never permanently deleted from the database. Instead, the `DELETEDTIME` field is set to a timestamp when "deleted", allowing them to be viewed separately or restored.

**Sources:** [src/model/Model_Checking.h](), [src/filtertransdialog.cpp:48-55](), [src/mmcheckingpanel.cpp:695-696]()

---

## System Architecture

### Component Overview

The transaction management system is structured in layers, from UI presentation down to database persistence:

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph UI["UI Layer (wxWidgets)"]
        mmCheckingPanel["mmCheckingPanel<br/>(mmcheckingpanel.cpp)"]
        TransactionListCtrl["TransactionListCtrl<br/>(mmchecking_list.cpp)"]
        mmTransDialog["mmTransDialog<br/>(transdialog.cpp)"]
        mmFilterTransactionsDialog["mmFilterTransactionsDialog<br/>(filtertransdialog.cpp)"]
    end
    
    subgraph Business["Business Logic Layer"]
        FusedTransaction["Fused_Transaction::Full_Data<br/>(fusedtransaction.h)"]
        FilterLogic["mmFilterTransactionsDialog::<br/>mmIsRecordMatches()"]
    end
    
    subgraph Model["Model Layer (Database ORM)"]
        ModelChecking["Model_Checking<br/>(CHECKINGACCOUNT_V1 table)"]
        ModelSplit["Model_Splittransaction<br/>(SPLITTRANSACTIONS_V1)"]
        ModelBD["Model_Billsdeposits<br/>(BILLSDEPOSITS_V1)"]
        ModelBudgetSplit["Model_Budgetsplittransaction<br/>(BUDGETSPLITTRANSACTIONS_V1)"]
    end
    
    subgraph Supporting["Supporting Models"]
        ModelAccount["Model_Account"]
        ModelPayee["Model_Payee"]
        ModelCategory["Model_Category"]
        ModelTaglink["Model_Taglink"]
        ModelAttachment["Model_Attachment"]
        ModelCustomFieldData["Model_CustomFieldData"]
    end
    
    mmCheckingPanel -->|contains| TransactionListCtrl
    mmCheckingPanel -->|opens| mmTransDialog
    mmCheckingPanel -->|uses| mmFilterTransactionsDialog
    
    TransactionListCtrl -->|displays| FusedTransaction
    mmTransDialog -->|creates/updates| ModelChecking
    mmTransDialog -->|creates/updates| ModelSplit
    
    mmCheckingPanel -->|calls filterList| FusedTransaction
    mmFilterTransactionsDialog -->|calls| FilterLogic
    
    FusedTransaction -->|reads from| ModelChecking
    FusedTransaction -->|reads from| ModelSplit
    FusedTransaction -->|reads from| ModelBD
    FusedTransaction -->|reads from| ModelBudgetSplit
    
    ModelChecking -->|FK: ACCOUNTID| ModelAccount
    ModelChecking -->|FK: PAYEEID| ModelPayee
    ModelChecking -->|FK: CATEGID| ModelCategory
    ModelSplit -->|FK: TRANSID| ModelChecking
    ModelChecking -.->|refType/refId| ModelTaglink
    ModelChecking -.->|refType/refId| ModelAttachment
    ModelChecking -.->|refType/refId| ModelCustomFieldData
```

**Sources:** [src/mmcheckingpanel.h:39-166](), [src/mmchecking_list.h:31-135](), [src/transdialog.h:40-150](), [src/filtertransdialog.h:36-228](), [src/fusedtransaction.h]()

### Key Classes and Their Roles

| Class | File | Primary Responsibility |
|-------|------|------------------------|
| `mmCheckingPanel` | mmcheckingpanel.cpp | Main transaction panel controller; manages filtering, list display, and toolbar actions |
| `TransactionListCtrl` | mmchecking_list.cpp | Virtual list control; renders transactions efficiently with sorting and context menus |
| `mmTransDialog` | transdialog.cpp | Transaction entry/edit dialog with validation |
| `mmFilterTransactionsDialog` | filtertransdialog.cpp | Advanced multi-criteria filter configuration and matching logic |
| `Fused_Transaction` | fusedtransaction.h | Unifies regular and scheduled transactions into a single data structure |
| `Model_Checking` | model/Model_Checking.h | Database ORM for CHECKINGACCOUNT_V1 table |
| `Model_Splittransaction` | model/Model_Splittransaction.h | Database ORM for split transaction details |
| `Model_Billsdeposits` | model/Model_Billsdeposits.h | Database ORM for scheduled/recurring transactions |

**Sources:** [src/mmcheckingpanel.cpp:92-125](), [src/mmchecking_list.cpp:123-271](), [src/transdialog.cpp:101-175](), [src/filtertransdialog.cpp:88-118]()

---

## Transaction Lifecycle

### Creation and Editing Flow

```mermaid
stateDiagram-v2
    [*] --> UserAction
    
    UserAction --> NewDialog: Click New button<br/>mmCheckingPanel::onNewTransaction()
    UserAction --> EditDialog: Double-click transaction<br/>onListItemActivated()
    UserAction --> DupDialog: Click Duplicate<br/>onDuplicateTransaction()
    
    NewDialog --> mmTransDialog: MODE_NEW
    EditDialog --> mmTransDialog: MODE_EDIT
    DupDialog --> mmTransDialog: MODE_DUP
    
    mmTransDialog --> ValidateData: Click OK<br/>OnOk()
    ValidateData --> ValidationFail: mmTransDialog::ValidateData()<br/>returns false
    ValidationFail --> mmTransDialog: Show error tooltip
    
    ValidateData --> SaveToDB: Validation passes
    SaveToDB --> SaveChecking: Model_Checking::save()
    SaveChecking --> SaveSplits: If split transaction
    SaveSplits --> SaveTags: Model_Taglink::save()
    SaveTags --> SaveCustom: Model_CustomFieldData::save()
    SaveCustom --> RefreshList: mmCheckingPanel::refreshList()
    
    RefreshList --> FilterList: mmCheckingPanel::filterList()
    FilterList --> BuildFused: Build Fused_Transaction::Full_Data
    BuildFused --> ApplyFilters: Apply date and advanced filters
    ApplyFilters --> SortList: mmCheckingPanel::sortList()
    SortList --> Display: TransactionListCtrl::refreshVisualList()
    
    Display --> [*]: Transaction visible in list
```

**Key Methods:**
- `mmTransDialog::ValidateData()` - Validates all required fields before save
- `mmTransDialog::OnOk()` - Handles save button click, calls validation and save
- `mmCheckingPanel::filterList()` - Rebuilds transaction list with filters applied
- `mmCheckingPanel::refreshList()` - Triggers UI refresh of the transaction list
- `TransactionListCtrl::refreshVisualList()` - Updates virtual list display

**Sources:** [src/mmcheckingpanel.cpp:1147-1174](), [src/transdialog.cpp:670-828](), [src/mmchecking_list.cpp:361-415]()

### Deletion and Restoration Flow

```mermaid
stateDiagram-v2
    [*] --> DisplayedTrans
    
    DisplayedTrans --> DeleteAction: User presses Delete key or<br/>clicks Delete button
    DeleteAction --> ConfirmDelete: Show confirmation dialog
    ConfirmDelete --> CancelDelete: User cancels
    CancelDelete --> DisplayedTrans
    
    ConfirmDelete --> SoftDelete: User confirms
    SoftDelete --> SetDeletedTime: Set DELETEDTIME = Now()
    SetDeletedTime --> SaveDB: Model_Checking::save()
    SaveDB --> RefreshNormal: Refresh normal view
    RefreshNormal --> HiddenFromView: Transaction filtered out
    
    HiddenFromView --> ViewDeleted: User switches to<br/>Deleted Transactions view
    ViewDeleted --> DeletedDisplay: filterList() includes<br/>where DELETEDTIME != ""
    
    DeletedDisplay --> RestoreAction: User clicks Restore
    RestoreAction --> ClearDeletedTime: Set DELETEDTIME = ""
    ClearDeletedTime --> SaveDB2: Model_Checking::save()
    SaveDB2 --> RefreshDeleted: Refresh deleted view
    RefreshDeleted --> DisplayedTrans: Transaction visible again
    
    DisplayedTrans --> [*]
```

**Key Points:**
- Transactions are never permanently deleted from the database
- `DELETEDTIME` field marks transactions as deleted
- The checking panel's `isDeletedTrans()` method determines which view is active
- Deleted transactions can be restored, preserving all data including splits and attachments

**Sources:** [src/mmcheckingpanel.cpp:1333-1387](), [src/mmchecking_list.cpp:1645-1710](), [src/mmcheckingpanel.cpp:695-696]()

---

## Core Components

### mmCheckingPanel

The `mmCheckingPanel` class is the main controller for transaction views. It can display:
- A single account's transactions (`m_checking_id >= 1`)
- All transactions across accounts (`m_checking_id == -1`)
- Deleted transactions (`m_checking_id == -2`)
- Favorite accounts (`m_checking_id == -3`)
- Account group by type (`m_checking_id <= -4`)

**Key Member Variables:**

| Member | Type | Purpose |
|--------|------|---------|
| `m_checking_id` | `int64` | Determines which transactions to display |
| `m_account_id` | `int64` | Specific account ID when `m_checking_id >= 1` |
| `m_lc` | `TransactionListCtrl*` | The list control displaying transactions |
| `m_trans_filter_dlg` | `mmFilterTransactionsDialog*` | Advanced filter dialog instance |
| `m_filter_id` | `FILTER_ID` | Current filter mode (DATE_RANGE, DATE_PICKER) |
| `m_current_date_range` | `DateRange2` | Active date range filter |
| `m_scheduled_selected` | `bool` | Whether to show scheduled transactions |
| `m_balance` | `double` | Current account balance (account view only) |
| `m_flow` | `double` | Total filtered transaction amount |

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `filterList()` | Rebuilds `m_lc->m_trans` by applying all filters and merging scheduled transactions |
| `refreshList()` | Triggers visual refresh of the list control |
| `updateHeader()` | Updates header showing balance, flow, and credit limit |
| `loadFilterSettings()` | Loads filter configuration from `Model_Infotable` |
| `saveFilterSettings()` | Persists current filter state |

Detailed information about the checking panel is in [Transaction Display and Filtering (4.4)](#4.4).

**Sources:** [src/mmcheckingpanel.h:39-192](), [src/mmcheckingpanel.cpp:92-169](), [src/mmcheckingpanel.cpp:565-840]()

### TransactionListCtrl

The `TransactionListCtrl` is a virtual `wxListCtrl` that efficiently displays large transaction sets. It holds a vector `m_trans` of `Fused_Transaction::Full_Data` entries populated by `mmCheckingPanel::filterList()`.

**Column Configuration (`LIST_INFO` static array):**

Column definitions are in `TransactionListCtrl::LIST_INFO` and include ID, Date, Time, Number, Account, Payee, Status, Category, Tags, Withdrawal, Deposit, Balance, and custom fields UDFC01-UDFC05.

**Virtual List Implementation:**
- `OnGetItemText()` - Returns text for a specific row/column
- `OnGetItemColumnImage()` - Returns icon index for status column
- `OnGetItemAttr()` - Returns color/font attributes for row highlighting

See [Transaction Display and Filtering (4.4)](#4.4) for complete details.

**Sources:** [src/mmchecking_list.h:31-175](), [src/mmchecking_list.cpp:95-271](), [src/mmchecking_list.cpp:1000-1290]()

### mmTransDialog and Split Dialogs

Transaction entry is handled by `mmTransDialog`, which supports three modes: `MODE_NEW`, `MODE_EDIT`, and `MODE_DUP`. It contains combo boxes for account, payee, and category selection, along with split transaction support via `mmSplitTransactionDialog`.

These components are documented in detail in:
- [Transaction Entry Dialog (4.1)](#4.1) - Main transaction dialog
- [Split Transactions (4.2)](#4.2) - Split dialog and multi-category transactions

**Sources:** [src/transdialog.h:40-156](), [src/transdialog.cpp:101-199](), [src/splittransactionsdialog.h:64-124]()

### mmFilterTransactionsDialog

The `mmFilterTransactionsDialog` provides advanced filtering with multiple criteria including account, date range, payee, category, status, type, amount range, notes, tags, and custom fields. The core filtering logic is in `mmIsRecordMatches()` methods.

See [Advanced Transaction Filtering (4.5)](#4.5) for complete documentation.

**Sources:** [src/filtertransdialog.h:36-228](), [src/filtertransdialog.cpp:88-118]()

---

## Data Model

### Database Schema: CHECKINGACCOUNT_V1

The `Model_Checking` class is the ORM wrapper for the `CHECKINGACCOUNT_V1` table, which stores all regular transactions.

**Table Columns:**

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| `TRANSID` | INTEGER PRIMARY KEY | Unique transaction identifier | Auto-incremented |
| `ACCOUNTID` | INTEGER NOT NULL | Source account foreign key | References ACCOUNTLIST_V1 |
| `TOACCOUNTID` | INTEGER | Destination account for transfers | -1 for non-transfers |
| `PAYEEID` | INTEGER | Payee foreign key | -1 for transfers |
| `TRANSCODE` | TEXT NOT NULL | Transaction type | "Withdrawal", "Deposit", "Transfer" |
| `TRANSAMOUNT` | NUMERIC NOT NULL | Transaction amount | In source account currency |
| `STATUS` | TEXT | Reconciliation status | "", "R", "V", "F", "D" |
| `TRANSACTIONNUMBER` | TEXT | Check/reference number | Optional |
| `NOTES` | TEXT | User notes | Optional |
| `CATEGID` | INTEGER | Category foreign key | -1 for uncategorized or split |
| `TRANSDATE` | TEXT NOT NULL | Transaction date | ISO format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS |
| `FOLLOWUPID` | INTEGER | Follow-up reminder | -1 if none |
| `TOTRANSAMOUNT` | NUMERIC | Destination amount | For advanced transfers with FX |
| `COLOR` | INTEGER | User-defined color | -1 for default, 0-6 for UDC1-UDC7 |
| `DELETEDTIME` | TEXT | Soft delete timestamp | Empty if not deleted |
| `LASTUPDATEDTIME` | TEXT | Last modification time | Auto-updated |

**Key Model Methods:**

| Method | Purpose |
|--------|---------|
| `Model_Checking::instance()` | Singleton accessor |
| `Model_Checking::get(transid)` | Retrieve single transaction |
| `Model_Checking::save(data*)` | Insert or update transaction |
| `Model_Checking::TRANSDATE(data)` | Parse TRANSDATE to wxDateTime |
| `Model_Checking::account_flow(data, account_id)` | Calculate impact on account balance |
| `Model_Checking::foreignTransaction(data)` | Check if transaction is multi-currency |
| `Model_Checking::type_id(transcode)` | Convert type string to enum |
| `Model_Checking::status_id(status)` | Convert status string to enum |

**Sources:** [src/model/Model_Checking.h](), [src/model/Model_Checking.cpp]()

### Fused_Transaction: Unifying Regular and Scheduled

The `Fused_Transaction` namespace provides a unified view of both regular transactions (`Model_Checking`) and scheduled transactions (`Model_Billsdeposits`) so the checking panel can display them together.

**Key Structures:**

```cpp
namespace Fused_Transaction {
    // Transaction identifier that can be either TRANSID or BDID
    typedef std::pair<int64, bool> IdB;  // (id, is_bill)
    
    // Transaction identifier with repeat occurrence number
    typedef std::pair<int64, int> IdRepeat;  // (id, repeat_num)
    
    // Unified transaction data structure
    struct Full_Data : public Model_Checking::Data {
        int64 m_bdid;           // BDID if scheduled, -1 otherwise
        int m_repeat_num;        // Occurrence number for scheduled, 0 for regular
        wxString displaySN;      // Display sequence number (with * for scheduled)
        wxString displayID;      // Display transaction ID
        double ACCOUNT_FLOW;     // Impact on account balance
        double ACCOUNT_BALANCE;  // Running balance after this transaction
        
        // Extended data
        std::vector<Split_Data> m_splits;
        wxArrayString ATTACHMENT_DESCRIPTION;
        Model_CustomField::TYPE_ID UDFC_type[5];
        wxString UDFC_content[5];
        double UDFC_value[5];
    };
}
```

**Unification Strategy:**

| Transaction Type | `m_repeat_num` | ID Display | Source |
|------------------|----------------|------------|--------|
| Regular Transaction | 0 | `TRANSID` | `Model_Checking` |
| Scheduled (not yet entered) | 1, 2, 3... | `*BDID` | `Model_Billsdeposits::unroll()` |

The star (`*`) prefix in display columns indicates a scheduled transaction occurrence.

**Sources:** [src/fusedtransaction.h](), [src/mmcheckingpanel.cpp:615-839](), [src/fusedtransaction.cpp]()

### Split Transactions

Split transactions allow a single transaction to be distributed across multiple categories. They are stored in the `SPLITTRANSACTIONS_V1` table via `Model_Splittransaction`.

**SPLITTRANSACTIONS_V1 Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `SPLITTRANSID` | INTEGER PRIMARY KEY | Unique split record ID |
| `TRANSID` | INTEGER NOT NULL | Parent transaction foreign key |
| `CATEGID` | INTEGER | Category for this split |
| `SPLITTRANSAMOUNT` | NUMERIC | Amount allocated to this category |
| `NOTES` | TEXT | Notes specific to this split |

When a transaction has splits:
- The parent transaction's `CATEGID` is set to -1
- Multiple `Model_Splittransaction` records are created with the same `TRANSID`
- The sum of `SPLITTRANSAMOUNT` values must equal the parent transaction's `TRANSAMOUNT`

See [Split Transactions (4.2)](#4.2) for complete documentation.

**Sources:** [src/model/Model_Splittransaction.h](), [src/splittransactionsdialog.cpp:157-200]()

### Scheduled Transactions

Scheduled (recurring) transactions are stored in the `BILLSDEPOSITS_V1` table via `Model_Billsdeposits`. They have similar fields to regular transactions but include recurrence information:

**Key Fields:**
- `REPEATS`: Encodes both recurrence pattern and auto-execution mode
- `NUMOCCURRENCES`: For "Every X days/months" patterns, specifies X
- `NEXTOCCURRENCEDATE`: The next due date

The `Model_Billsdeposits::unroll()` method generates future occurrences that are merged into the transaction list when the scheduled transaction toggle is enabled.

See [Scheduled Transactions (4.3)](#4.3) for complete documentation.

**Sources:** [src/model/Model_Billsdeposits.h](), [src/billsdepositsdialog.cpp:43-62](), [src/mmcheckingpanel.cpp:643-662]()

---

## Filtering and Display Pipeline

The transaction display system uses a multi-stage filtering pipeline implemented primarily in `mmCheckingPanel::filterList()`:

**Transaction Filtering Pipeline**

```mermaid
graph TB
    Start["mmCheckingPanel::filterList()"]
    LoadRegular["Load Regular Transactions<br/>Model_Account::transactionsByDateTimeId()<br/>or Model_Checking::instance().allByDateTimeId()"]
    LoadScheduled["Load Scheduled Transactions<br/>Model_Billsdeposits::instance()"]
    UnrollScheduled["Generate Future Occurrences<br/>Model_Billsdeposits::unroll()"]
    MergeSort["Merge & Sort by Date<br/>Compare tran_date strings"]
    
    FilterDeleted{"Check DELETEDTIME<br/>isDeletedTrans() match?"}
    FilterFuture{"Ignore Future?<br/>tran_date > today?"}
    FilterDateRange{"Within Date Range?<br/>date_start <= tran_date <= date_end"}
    FilterAdvanced{"Advanced Filter?<br/>m_trans_filter_dlg-><br/>mmIsRecordMatches()"}
    
    BuildFusedData["Build Fused_Transaction::Full_Data<br/>Attach splits, tags, attachments, custom fields"]
    UpdateBalance["Update Running Balance<br/>m_balance += account_flow()"]
    AddToList["Add to m_lc->m_trans vector"]
    
    EndLoop["End of transactions"]
    
    Start --> LoadRegular
    Start --> LoadScheduled
    LoadScheduled --> UnrollScheduled
    LoadRegular --> MergeSort
    UnrollScheduled --> MergeSort
    
    MergeSort --> FilterDeleted
    FilterDeleted -->|No match| MergeSort
    FilterDeleted -->|Match| FilterFuture
    FilterFuture -->|Yes & future| EndLoop
    FilterFuture -->|No or not future| UpdateBalance
    UpdateBalance --> FilterDateRange
    FilterDateRange -->|Outside range| MergeSort
    FilterDateRange -->|In range| BuildFusedData
    BuildFusedData --> FilterAdvanced
    FilterAdvanced -->|No match| MergeSort
    FilterAdvanced -->|Match| AddToList
    AddToList --> MergeSort
    
    MergeSort --> EndLoop
```

**Key Filter Types:**

| Filter Type | Implementation | Location |
|-------------|----------------|----------|
| Date Range | String comparison on ISO dates | `mmCheckingPanel::filterList():613-632` |
| Advanced Multi-Criteria | `mmFilterTransactionsDialog::mmIsRecordMatches()` | `filtertransdialog.cpp:719-827` |
| Deleted Transactions | `isDeletedTrans() != !DELETEDTIME.IsEmpty()` | `mmcheckingpanel.cpp:695-696` |
| Future Transactions | `Option::instance().getIgnoreFutureTransactions()` | `mmcheckingpanel.cpp:601-698` |
| Scheduled Toggle | `m_scheduled_enable && m_scheduled_selected` | `mmcheckingpanel.cpp:643-662` |

**Filter Configuration Storage:**

Filter settings are persisted in `Model_Infotable` with keys:
- `CHECK_FILTER_DEDICATED_{accountId}` - Per-account filter settings
- `CHECK_FILTER_ALL` - Global filter settings (when not using per-account)
- `CHECK_FILTER_ID_ADV_{accountId}` - Advanced filter JSON configuration

See [Transaction Display and Filtering (4.4)](#4.4) and [Advanced Transaction Filtering (4.5)](#4.5) for complete details.

**Sources:** [src/mmcheckingpanel.cpp:565-840](), [src/mmcheckingpanel.cpp:481-561](), [src/filtertransdialog.cpp:179-511]()

---

## Balance Calculation and Running Totals

For single-account views (`isAccount() == true`), the checking panel calculates and displays running balance:

**Balance Calculation Algorithm:**

```
Initial: m_balance = m_account->INITIALBAL
For each transaction in chronological order:
    account_flow = Model_Checking::account_flow(tran, m_account_id)
    m_balance += account_flow
    tran->ACCOUNT_BALANCE = m_balance
    
    if (tran->STATUS == "R"):
        m_reconciled_balance += account_flow
```

**`Model_Checking::account_flow()` Logic:**

| Transaction Type | Account Role | Flow Calculation |
|------------------|--------------|------------------|
| Withdrawal | Source account | `-TRANSAMOUNT` |
| Deposit | Source account | `+TRANSAMOUNT` |
| Transfer | Source account (`ACCOUNTID`) | `-TRANSAMOUNT` |
| Transfer | Destination account (`TOACCOUNTID`) | `+TOTRANSAMOUNT` |

For multi-currency transfers, `TRANSAMOUNT` is in the source currency and `TOTRANSAMOUNT` is in the destination currency.

**Balance Display:**

The `m_balance` is displayed in the panel header along with:
- `m_reconciled_balance` - Balance of only reconciled transactions
- `m_flow` - Sum of all filtered transaction flows (can be negative)
- Credit limit usage (if account has `CREDITLIMIT != 0`)

**Note:** The balance column is only accurate when sorted by Sequence Number (SN) or Date (with `TreatDateAsSN` option). When sorted by other columns, balances are displayed but may not represent actual account state.

**Sources:** [src/mmcheckingpanel.cpp:575-710](), [src/mmcheckingpanel.cpp:372-411](), [src/model/Model_Checking.cpp:account_flow()]()

---

## Performance Optimizations

The transaction system is designed to handle large transaction sets (10,000+ transactions) efficiently:

### Virtual List Control

`TransactionListCtrl` uses `wxLC_VIRTUAL` style, which means:
- The list control does not store item data internally
- `OnGetItemText()`, `OnGetItemColumnImage()`, and `OnGetItemAttr()` are called on-demand for visible rows only
- The `m_trans` vector holds all filtered transactions, but only ~20-50 are rendered at once

**Implementation:**
```cpp
// Set virtual list size
SetItemCount(m_trans.size());

// wxListCtrl calls these methods as needed:
wxString OnGetItemText(long row, long column) const override;
int OnGetItemColumnImage(long item, long column) const override;
wxItemAttr* OnGetItemAttr(long row) const override;
```

**Sources:** [src/mmchecking_list.cpp:123-271](), [src/mmchecking_list.cpp:1000-1290]()

### Efficient Date Filtering

Date filtering in `filterList()` uses ISO date string comparisons without parsing to `wxDateTime`:

```cpp
// Fast string comparison on ISO dates (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
if (tran_date < date_start_str || tran_date > date_end_str)
    continue;
```

This is significantly faster than parsing each date to `wxDateTime` and comparing.

**Sources:** [src/mmcheckingpanel.cpp:613-632]()

### Caching and Preloading

Several data structures are preloaded once per filter operation to avoid repeated database queries:

**Pre-fetched Data in `filterList()`:**
- `trans` - All transactions from database
- `trans_splits` - All split transactions: `Model_Splittransaction::instance().get_all()`
- `trans_tags` - All transaction tags: `Model_Taglink::instance().get_all(tranRefType)`
- `trans_attachments` - All attachments: `Model_Attachment::instance().get_all()`
- `tranFieldData` - All custom field data: `Model_CustomFieldData::instance().get_all()`

This bulk loading is more efficient than querying these tables for each transaction individually.

**Sources:** [src/mmcheckingpanel.cpp:599-611](), [src/mmcheckingpanel.cpp:633-646]()

### Batch Operations

Multiple transactions can be selected and modified in batch:
- `TransactionListCtrl::onMarkTransaction()` - Mark multiple transactions as reconciled/void/etc.
- `TransactionListCtrl::onSetUserColour()` - Apply color to multiple transactions
- Bulk delete/restore operations

**Sources:** [src/mmchecking_list.cpp:1548-1602](), [src/mmchecking_list.cpp:2123-2169]()

### Database Indexes

The SQLite database has indexes on frequently queried columns:
- `CHECKINGACCOUNT_V1` has indexes on `TRANSDATE`, `ACCOUNTID`, `TOACCOUNTID`
- Queries in `Model_Account::transactionsByDateTimeId()` use these indexes for fast filtering

**Sources:** Database schema in `src/db/DB_Table_Checkingaccount_V1.h`

---

## Integration Points

The transaction management system integrates with:

- **[Account Management](#5.3):** Transactions belong to accounts and update account balances
- **[Payee Management](#5.2):** Transactions reference payees; pattern matching can auto-assign categories
- **[Category System](#5.1):** Transactions are categorized; split transactions can use multiple categories
- **[Budgeting System](#7):** Transaction amounts are compared against budget allocations
- **[Reporting System](#8):** Transactions are aggregated and analyzed in various reports
- **[Import/Export](#9):** Transactions can be imported from bank files and exported for backup

**Sources:** [src/mmcheckingpanel.cpp:606-611](), [src/transdialog.cpp:200-423]()

---

