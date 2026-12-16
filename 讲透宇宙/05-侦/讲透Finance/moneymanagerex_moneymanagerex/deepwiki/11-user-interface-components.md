<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 11 User Interface Components · fetched 2026-11-12 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/billsdepositsdialog.cpp](src/billsdepositsdialog.cpp)
- [src/billsdepositsdialog.h](src/billsdepositsdialog.h)
- [src/constants.cpp](src/constants.cpp)
- [src/constants.h](src/constants.h)
- [src/images_list.cpp](src/images_list.cpp)
- [src/images_list.h](src/images_list.h)
- [src/mmSimpleDialogs.cpp](src/mmSimpleDialogs.cpp)
- [src/mmSimpleDialogs.h](src/mmSimpleDialogs.h)
- [src/mmframe.cpp](src/mmframe.cpp)
- [src/mmframe.h](src/mmframe.h)
- [src/mmframereport.cpp](src/mmframereport.cpp)
- [src/splittransactionsdialog.cpp](src/splittransactionsdialog.cpp)
- [src/splittransactionsdialog.h](src/splittransactionsdialog.h)
- [src/transdialog.cpp](src/transdialog.cpp)
- [src/transdialog.h](src/transdialog.h)
- [src/util.cpp](src/util.cpp)
- [src/util.h](src/util.h)

</details>



This document describes the reusable UI components, dialogs, and controls used throughout MoneyManagerEx. These components provide consistent user interaction patterns across the application, including specialized combo boxes, list controls, date pickers, and dialog systems.

For information about specific panels like the transaction panel or assets panel, see [Panel Architecture](#3.2). For details on data models that these components interact with, see [Data Models and Business Logic](#12).

---

## Overview of UI Component Architecture

MoneyManagerEx uses wxWidgets 3.2+ as its UI framework and extends it with custom controls tailored for financial data entry and display. The application uses wxAuiManager for dockable window management in `mmGUIFrame`. The component hierarchy consists of:

- **Base Controls**: Enhanced versions of standard wxWidgets controls (`mmComboBox`, `mmTextCtrl`, `mmListCtrl`)
- **Specialized Dialogs**: Transaction entry, filtering, and entity management dialogs
- **Virtual List Controls**: High-performance lists using `wxLC_VIRTUAL` for displaying large transaction sets
- **Custom Field System**: Extensible UI for user-defined fields (`mmCustomData`)
- **Theming System**: SVG-based icons with dark mode support via `mmThemeMetaColour()`

### Component Class Hierarchy

**Diagram: UI Component Inheritance and Relationships**

```mermaid
graph TB
    wxComboBox["wxComboBox"]
    wxTextCtrl["wxTextCtrl"]
    wxListCtrl["wxListCtrl<br/>wxLC_VIRTUAL"]
    wxDialog["wxDialog"]
    wxPopupTransientWindow["wxPopupTransientWindow"]
    
    mmComboBox["mmComboBox<br/>all_elements_<br/>OnSetFocus()<br/>mmDoReInitialize()"]
    mmTextCtrl["mmTextCtrl<br/>Calculate()<br/>SetCurrency()<br/>checkValue()"]
    mmListCtrl["mmListCtrl<br/>m_col_info_id<br/>sortList()<br/>OnGetItemText()"]
    
    mmComboBoxAccount["mmComboBoxAccount<br/>Model_Account::all_accounts()"]
    mmComboBoxPayee["mmComboBoxPayee<br/>Model_Payee::all_payees()"]
    mmComboBoxCategory["mmComboBoxCategory<br/>Model_Category::all_categories()"]
    mmComboBoxCurrency["mmComboBoxCurrency<br/>Model_Currency::all_currency()"]
    
    TransactionListCtrl["TransactionListCtrl<br/>m_trans vector<br/>OnGetItemAttr()"]
    billsDepositsListCtrl["billsDepositsListCtrl<br/>Model_Billsdeposits"]
    mmAssetsListCtrl["mmAssetsListCtrl<br/>Model_Asset"]
    
    mmTransDialog["mmTransDialog<br/>MODE_NEW/EDIT/DUP<br/>m_fused_data<br/>m_local_splits"]
    mmBDDialog["mmBDDialog<br/>BILLSDEPOSITS_REPEATS<br/>autoRepeatTransactionsTimer_"]
    mmFilterTransactionsDialog["mmFilterTransactionsDialog<br/>mmIsRecordMatches()<br/>mmGetJsonSettings()"]
    
    mmCalculatorPopup["mmCalculatorPopup<br/>valueTextCtrl_<br/>OnButtonPressed()"]
    
    wxComboBox --> mmComboBox
    wxTextCtrl --> mmTextCtrl
    wxListCtrl --> mmListCtrl
    wxDialog --> mmTransDialog
    wxDialog --> mmBDDialog
    wxDialog --> mmFilterTransactionsDialog
    wxPopupTransientWindow --> mmCalculatorPopup
    
    mmComboBox --> mmComboBoxAccount
    mmComboBox --> mmComboBoxPayee
    mmComboBox --> mmComboBoxCategory
    mmComboBox --> mmComboBoxCurrency
    
    mmListCtrl --> TransactionListCtrl
    mmListCtrl --> billsDepositsListCtrl
    mmListCtrl --> mmAssetsListCtrl
```

Sources: [src/mmSimpleDialogs.h:83-333](), [src/mmSimpleDialogs.cpp:263-807](), [src/mmpanelbase.h:30-134](), [src/mmchecking_list.h:22-144](), [src/transdialog.h:40-198](), [src/billsdepositsdialog.h:39-202]()

---

## Base UI Components

### Enhanced Combo Box Family

The `mmComboBox` family provides autocomplete functionality and lazy initialization for improved performance with large datasets.

#### mmComboBox Base Class

The base `mmComboBox` implements deferred initialization and case-insensitive autocomplete defined in [src/mmSimpleDialogs.h:83-105]():

**Key Features:**
- Lazy loading: Data loads only when the control receives focus via `OnSetFocus()`
- Autocomplete with case-insensitive matching using `wxComboBox::AutoComplete()`
- Pattern extraction for regex filtering via `mmGetPattern()`
- All elements stored in `std::map<wxString, int64> all_elements_` member variable
- Flag `is_initialized_` prevents duplicate initialization

**Main Methods:**
| Method | Purpose | Implementation |
|--------|---------|----------------|
| `OnSetFocus()` | Initializes autocomplete on first focus | [src/mmSimpleDialogs.cpp:283-307]() |
| `mmDoReInitialize()` | Reloads data (e.g., after adding new entity) | [src/mmSimpleDialogs.cpp:309-316]() |
| `mmSetId(int64 id)` | Sets selection by entity ID | [src/mmSimpleDialogs.cpp:318-325]() |
| `mmGetId()` | Returns currently selected entity ID | [src/mmSimpleDialogs.cpp:327-334]() |
| `mmIsValid()` | Validates that selected text matches an entity | [src/mmSimpleDialogs.cpp:418-421]() |
| `mmGetPattern()` | Returns regex-safe pattern for filtering | [src/mmSimpleDialogs.cpp:401-416]() |
| `OnTextUpdated()` | Handles text changes and Mac filtering | [src/mmSimpleDialogs.cpp:336-372]() |
| `OnKeyPressed()` | Handles special keys like Enter and colon | [src/mmSimpleDialogs.cpp:374-399]() |

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant User
    participant ComboBox as "mmComboBox"
    participant Derived as "Derived Class<br/>(e.g., mmComboBoxPayee)"
    participant DB as "Model Layer"
    
    User->>ComboBox: Focus on control
    ComboBox->>ComboBox: Check is_initialized_
    alt Not initialized
        ComboBox->>Derived: Call init()
        Derived->>DB: Fetch all entities
        DB-->>Derived: Return data
        Derived->>ComboBox: Populate all_elements_
        ComboBox->>ComboBox: Setup autocomplete
        ComboBox->>ComboBox: Set is_initialized_ = true
    end
    ComboBox-->>User: Display autocomplete list
```

Sources: [src/mmSimpleDialogs.cpp:263-422](), [src/mmSimpleDialogs.h:83-105]()

#### Specialized Combo Boxes

**mmComboBoxAccount** [src/mmSimpleDialogs.h:107-116]()
- Constructor takes `accountID` (always include) and `excludeClosed` flag
- Calls `Model_Account::instance().all_accounts(excludeClosed_)` in `init()` at [src/mmSimpleDialogs.cpp:426-429]()
- Populates dropdown with `Set(choices)` at construction for immediate display

**mmComboBoxPayee** [src/mmSimpleDialogs.h:118-127]()
- Constructor takes `payeeID` (always include) and `excludeHidden` flag
- Calls `Model_Payee::instance().all_payees(excludeHidden_)` in `init()` at [src/mmSimpleDialogs.cpp:453-456]()
- Supports pattern matching via `mmGetPattern()` for regex filtering

**mmComboBoxCategory** [src/mmSimpleDialogs.h:141-152]()
- Constructor takes `catID` (always include) and `excludeHidden` flag
- Calls `Model_Category::instance().all_categories(excludeHidden_)` in `init()` at [src/mmSimpleDialogs.cpp:520-528]()
- Stores both full category names and IDs in separate maps (`all_categories_` and `all_elements_`)
- Category delimiter retrieved from `Model_Infotable::instance().getString("CATEG_DELIMITER", ":")` at [src/mmSimpleDialogs.cpp:392]()

**mmComboBoxCurrency** [src/mmSimpleDialogs.h:129-139]()
- Calls `Model_Currency::instance().all_currency()` in `init()` at [src/mmSimpleDialogs.cpp:499]()
- Displays currency symbol and name

| ComboBox Type | init() Method | ID Field | File Reference |
|---------------|---------------|----------|----------------|
| `mmComboBoxAccount` | `Model_Account::all_accounts()` | `ACCOUNTID` | [src/mmSimpleDialogs.cpp:425-448]() |
| `mmComboBoxPayee` | `Model_Payee::all_payees()` | `PAYEEID` | [src/mmSimpleDialogs.cpp:452-475]() |
| `mmComboBoxCategory` | `Model_Category::all_categories()` | `CATEGID` | [src/mmSimpleDialogs.cpp:516-575]() |
| `mmComboBoxCurrency` | `Model_Currency::all_currency()` | `CURRENCYID` | [src/mmSimpleDialogs.cpp:498-513]() |

Sources: [src/mmSimpleDialogs.cpp:424-575](), [src/mmSimpleDialogs.h:107-152]()

### Text Controls

#### mmTextCtrl - Calculator-Enabled Text Control

`mmTextCtrl` extends `wxTextCtrl` with built-in calculator support and currency formatting:

**Key Features:**
- Inline calculation: Expressions like "100+50*2" evaluate to 200
- Currency formatting based on associated `Model_Currency::Data*`
- Support for `mmCalcValidator` to restrict input
- Integration with `mmCalculatorPopup` for GUI calculator

**Calculator Integration:**

```mermaid
graph LR
    mmTextCtrl["mmTextCtrl<br/>Amount field"]
    CalcButton["Calculator Button"]
    mmCalculatorPopup["mmCalculatorPopup<br/>Popup window"]
    mmCalcValidator["mmCalcValidator<br/>Input validation"]
    
    mmTextCtrl -->|"Uses"| mmCalcValidator
    CalcButton -->|"Opens"| mmCalculatorPopup
    mmCalculatorPopup -->|"Writes to"| mmTextCtrl
    mmTextCtrl -->|"Calculate()"| Result["Evaluated result"]
    
    style mmTextCtrl fill:#f9f9f9
    style mmCalculatorPopup fill:#f9f9f9
```

**Calculation Methods:**
| Method | Purpose |
|--------|---------|
| `Calculate()` | Evaluates expression in text field |
| `Calculate(amount, scale)` | Evaluates with specific precision |
| `checkValue(value)` | Validates and sets value |
| `SetCurrency()` | Associates currency for formatting |

Sources: [src/mmTextCtrl.h:50-130](), [src/mmSimpleDialogs.cpp:110-260]()

### Date and Time Controls

#### mmDatePickerCtrl

Provides consistent date picking across platforms with optional time input:

**Structure:**
- `wxDatePickerCtrl` for date selection
- Optional `wxTimePickerCtrl` for time (when `UseTransDateTime` option enabled)
- Calendar popup on macOS (using `mmCalendarPopup`)
- Layout methods: `mmGetLayout()` for date only, `mmGetLayoutWithTime()` for date+time

**Platform-Specific Behavior:**
- **Windows/Linux**: Native `wxDatePickerCtrl` with dropdown
- **macOS**: Custom `mmCalendarPopup` to work around platform limitations

Sources: [src/mmSimpleDialogs.h:238-277](), [src/mmSimpleDialogs.cpp:45-105]()

### Special-Purpose Controls

#### mmTagTextCtrl

Manages tag input with autocomplete and validation:

```mermaid
graph TB
    TagCtrl["mmTagTextCtrl<br/>Tag input control"]
    Model["Model_Tag<br/>Tag database"]
    TagDialog["mmTagDialog<br/>Tag management"]
    
    TagCtrl -->|"Load tags"| Model
    TagCtrl -->|"Validate"| Model
    TagCtrl -->|"Create new tag"| TagDialog
    TagDialog -->|"Save to"| Model
    
    TagCtrl -->|"GetTags()"| TagArray["wxArrayInt64<br/>Tag IDs"]
    TagCtrl -->|"SetTags(ids)"| Display["Display tag names"]
```

**Key Methods:**
| Method | Purpose |
|--------|---------|
| `SetTags(wxArrayInt64)` | Sets tags from array of tag IDs |
| `GetTags()` | Returns array of currently selected tag IDs |
| `IsValid()` | Validates all entered tags exist |
| `ValidateTagText()` | Checks and highlights invalid tags |

Sources: [src/mmSimpleDialogs.cpp:616-755](), [src/mmSimpleDialogs.h:279-305]()

#### mmColorButton

Button control for selecting user-defined colors:

**Features:**
- Displays current color as button background
- Opens `wxColourDialog` on click
- Returns color value as integer
- Used for transaction and category coloring

Sources: [src/mmSimpleDialogs.h:307-333](), [src/mmSimpleDialogs.cpp:757-807]()

#### mmCalculatorPopup

Popup calculator for amount fields defined in [src/mmSimpleDialogs.h:44-80]():

**UI Layout:**
- Value display: `valueTextCtrl_` (mmTextCtrl) at top with `mmCalcValidator`
- Grid: 5 rows × 4 columns (`wxGridSizer`) of buttons
- Buttons: `createButton()` method at [src/mmSimpleDialogs.cpp:162-169]() creates each button
- Button IDs: Special IDs `mmID_MULTIPLY`, `mmID_DIVIDE`, `mmID_DELETE` for operators
- Decimal button: `button_dec_` label set dynamically from target currency at [src/mmSimpleDialogs.h:80]()

**Key Components:**
| Member Variable | Type | Purpose |
|----------------|------|---------|
| `target_` | `mmTextCtrl*` | Target field to receive result |
| `valueTextCtrl_` | `mmTextCtrl*` | Calculator display field |
| `panel` | `wxWindow*` | Container for all controls |
| `buttonSizer` | `wxGridSizer*` | 5×4 button grid |
| `dismissedByButton_` | `bool` | Prevents reopen on Windows |

**Button Event Flow:**

**Diagram: Calculator Popup Event Sequence**

```mermaid
sequenceDiagram
    participant Btn as "Button<br/>(wxButton)"
    participant Popup as "mmCalculatorPopup<br/>OnButtonPressed()"
    participant Display as "valueTextCtrl_<br/>(mmTextCtrl)"
    participant Target as "target_<br/>(mmTextCtrl)"
    
    Btn->>Popup: wxEVT_BUTTON
    Popup->>Popup: Check button label/ID
    alt Number or "()"
        Popup->>Display: WriteText(symbol)
    else Operator (+,-,*,/)
        Popup->>Display: WriteText(operator)
    else "="
        Popup->>Display: Calculate()
    else mmID_DELETE (⌫)
        Popup->>Display: Remove(ip-1, ip)
    else "C"
        Popup->>Display: ChangeValue("")
    end
    Display->>Display: SetInsertionPointEnd()
    
    Note over Popup: User dismisses popup
    Popup->>Popup: OnDismiss()
    Popup->>Display: Calculate()
    Popup->>Target: ChangeValue(result)
    Popup->>Target: SetFocus()
```

**Popup Lifecycle Methods:**
| Method | Purpose | Implementation |
|--------|---------|----------------|
| `Popup(focus)` | Shows calculator popup | [src/mmSimpleDialogs.cpp:177-195]() |
| `OnDismiss()` | Transfers result to target | [src/mmSimpleDialogs.cpp:247-260]() |
| `OnButtonPressed()` | Handles button clicks | [src/mmSimpleDialogs.cpp:206-245]() |
| `SetValue(value)` | Initializes display value | [src/mmSimpleDialogs.cpp:197-204]() |
| `SetTarget(target)` | Sets target field | [src/mmSimpleDialogs.h:80]() |

Sources: [src/mmSimpleDialogs.cpp:110-260](), [src/mmSimpleDialogs.h:44-80]()

---

## Dialog System

MoneyManagerEx uses a comprehensive dialog system for data entry and management. The main dialog types are:

### Transaction Entry Dialogs

#### mmTransDialog - Transaction Entry

The primary dialog for creating and editing transactions (`mmTransDialog`).

**Dialog Structure:**

```mermaid
graph TB
    Dialog["mmTransDialog"]
    
    subgraph "Main Transaction Details"
        DateCtrl["Date Picker<br/>dpc_: mmDatePickerCtrl"]
        TypeChoice["Transaction Type<br/>transaction_type_: wxChoice"]
        Amount["Amount<br/>m_textAmount: mmTextCtrl"]
        ToAmount["To Amount<br/>toTextAmount_: mmTextCtrl<br/>(Advanced transfers)"]
    end
    
    subgraph "Account Selection"
        AcctCombo["Account<br/>cbAccount_: mmComboBoxAccount"]
        ToAcctCombo["To Account<br/>cbToAccount_: mmComboBoxAccount<br/>(Transfers only)"]
        PayeeCombo["Payee<br/>cbPayee_: mmComboBoxPayee<br/>(Non-transfers)"]
    end
    
    subgraph "Categorization"
        CategoryCombo["Category<br/>cbCategory_: mmComboBoxCategory"]
        SplitBtn["Split Button<br/>bSplit_: wxBitmapButton"]
        TagCtrl["Tags<br/>tagTextCtrl_: mmTagTextCtrl"]
    end
    
    subgraph "Additional Info"
        StatusChoice["Status<br/>choiceStatus_: wxChoice"]
        Number["Number<br/>textNumber_: wxTextCtrl"]
        Notes["Notes<br/>textNotes_: wxTextCtrl"]
        ColorBtn["Color<br/>bColours_: mmColorButton"]
        AttachBtn["Attachments<br/>bAttachments_: wxBitmapButton"]
    end
    
    subgraph "Custom Fields Panel"
        CustomFields["Custom Fields<br/>m_custom_fields: mmCustomDataTransaction"]
    end
    
    Dialog --> DateCtrl
    Dialog --> TypeChoice
    Dialog --> Amount
    Dialog --> ToAmount
    Dialog --> AcctCombo
    Dialog --> ToAcctCombo
    Dialog --> PayeeCombo
    Dialog --> CategoryCombo
    Dialog --> SplitBtn
    Dialog --> TagCtrl
    Dialog --> StatusChoice
    Dialog --> Number
    Dialog --> Notes
    Dialog --> ColorBtn
    Dialog --> AttachBtn
    Dialog --> CustomFields
```

**Dialog Modes:**

The dialog operates in three modes defined by `m_mode`:

| Mode | Description | Initialization |
|------|-------------|----------------|
| `MODE_NEW` | New transaction | Uses `Model_Checking::getEmptyData()` |
| `MODE_EDIT` | Edit existing | Loads from `Fused_Transaction::getFusedData()` |
| `MODE_DUP` | Duplicate transaction | Loads data but assigns new ID |

**Control Visibility Logic:**

Transaction type affects which controls are visible:

```mermaid
graph LR
    Type{Transaction Type}
    
    Type -->|Withdrawal/Deposit| PayeeMode["Show: cbPayee_<br/>Hide: cbToAccount_, toTextAmount_"]
    Type -->|Transfer| TransferMode["Show: cbToAccount_<br/>Hide: cbPayee_<br/>Optional: toTextAmount_ (advanced)"]
    
    Advanced{Advanced<br/>Checkbox}
    TransferMode --> Advanced
    Advanced -->|Checked| ShowToAmount["Show: toTextAmount_<br/>Enable different from/to amounts"]
    Advanced -->|Unchecked| HideToAmount["Hide: toTextAmount_<br/>Amounts equal"]
```

**Split Transaction Handling:**

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "mmTransDialog"
    participant SplitDlg as "mmSplitTransactionDialog"
    participant Storage as "m_local_splits"
    
    User->>Dialog: Click split button
    Dialog->>SplitDlg: Open with current splits
    SplitDlg->>User: Display split editor
    User->>SplitDlg: Edit splits
    SplitDlg->>Storage: Save splits
    SplitDlg-->>Dialog: Return with splits
    Dialog->>Dialog: Disable category/amount
    Dialog->>Dialog: Set amount = sum(splits)
```

Sources: [src/transdialog.cpp:101-1441](), [src/transdialog.h:23-198]()

#### mmBDDialog - Scheduled Transaction Entry

Dialog for creating and editing scheduled/recurring transactions (`mmBDDialog`).

**Additional Controls Beyond mmTransDialog:**

| Control | Purpose | Type |
|---------|---------|------|
| `m_date_paid` | Last payment date | `mmDatePickerCtrl` |
| `m_date_due` | Next occurrence date | `mmDatePickerCtrl` |
| `m_choice_repeat` | Repeat pattern | `wxChoice` |
| `textNumRepeats_` | Number of occurrences | `wxTextCtrl` |
| `itemCheckBoxAutoExeUserAck_` | Auto-execute with confirmation | `wxCheckBox` |
| `itemCheckBoxAutoExeSilent_` | Auto-execute silently | `wxCheckBox` |

**Repeat Types:**

The `BILLSDEPOSITS_REPEATS` array at [src/billsdepositsdialog.cpp:43-62]() defines 17 repeat patterns:

**Diagram: Scheduled Transaction Repeat Types**

```mermaid
graph TB
    RepeatType{"BILLSDEPOSITS_REPEATS<br/>std::vector<int, wxString>"}
    
    RepeatType -->|Simple| Simple["REPEAT_ONCE (0)<br/>REPEAT_WEEKLY (1)<br/>REPEAT_BI_WEEKLY (2)<br/>REPEAT_MONTHLY (3)<br/>REPEAT_QUARTERLY (5)<br/>REPEAT_YEARLY (7)"]
    RepeatType -->|Special Monthly| Special["REPEAT_MONTHLY_LAST_DAY (15)<br/>REPEAT_MONTHLY_LAST_BUSINESS_DAY (16)"]
    RepeatType -->|Parametric| Param["REPEAT_IN_X_DAYS (11)<br/>REPEAT_IN_X_MONTHS (12)<br/>REPEAT_EVERY_X_DAYS (13)<br/>REPEAT_EVERY_X_MONTHS (14)"]
    
    Simple --> NextDate["Model_Billsdeposits::nextOccurDate()"]
    Special --> NextDate
    Param --> NumRepeats["textNumRepeats_<br/>(wxTextCtrl)<br/>NUMOCCURRENCES field"]
    NumRepeats --> NextDate
```

**Auto-Execution Modes:**

Auto-execution is encoded in `REPEATS` field using multiplexing constant `BD_REPEATS_MULTIPLEX_BASE` (=100):
- `repeats % BD_REPEATS_MULTIPLEX_BASE` = actual repeat type (0-16)
- `repeats / BD_REPEATS_MULTIPLEX_BASE` = auto-execution mode:
  - `REPEAT_AUTO_NONE` (0): Manual execution
  - `REPEAT_AUTO_MANUAL` (1): Auto with user acknowledgment (`itemCheckBoxAutoExeUserAck_`)
  - `REPEAT_AUTO_SILENT` (2): Silent auto-execution (`itemCheckBoxAutoExeSilent_`)

Demultiplexing happens at [src/billsdepositsdialog.cpp:238-252]() in `dataToControls()`.

Auto-execution timer: `mmGUIFrame::autoRepeatTransactionsTimer_` triggers `OnAutoRepeatTransactionsTimer()` at [src/mmframe.cpp:582-705]().

Sources: [src/billsdepositsdialog.cpp:43-271](), [src/billsdepositsdialog.h:39-202](), [src/mmframe.cpp:582-705]()

### Filter Dialog

#### mmFilterTransactionsDialog

Advanced filtering dialog used by transaction reports and transaction lists.

**Filter Categories:**

```mermaid
graph TB
    FilterDlg["mmFilterTransactionsDialog"]
    
    subgraph "Selection Filters"
        Account["Account<br/>accountCheckBox_<br/>Multi-select support"]
        Payee["Payee<br/>payeeCheckBox_<br/>cbPayee_: mmComboBoxPayee"]
        Category["Category<br/>categoryCheckBox_<br/>With subcategory option"]
        Tags["Tags<br/>tagCheckBox_<br/>tagTextCtrl_: mmTagTextCtrl"]
    end
    
    subgraph "Date Filters"
        PeriodRange["Period Range<br/>datesCheckBox_<br/>rangeChoice_: wxChoice"]
        DateRange["Date Range<br/>dateRangeCheckBox_<br/>From/To date pickers"]
    end
    
    subgraph "Value Filters"
        Status["Status<br/>statusCheckBox_<br/>choiceStatus_: wxChoice"]
        Type["Type<br/>typeCheckBox_<br/>W/D/T checkboxes"]
        Amount["Amount Range<br/>amountRangeCheckBox_<br/>Min/max text controls"]
        Number["Transaction Number<br/>transNumberCheckBox_"]
    end
    
    subgraph "Text Filters"
        Notes["Notes<br/>notesCheckBox_<br/>notesEdit_"]
        Color["Color<br/>colorCheckBox_<br/>colorButton_: mmColorButton"]
        CustomFields["Custom Fields<br/>m_custom_fields: mmCustomDataTransaction"]
    end
    
    subgraph "Presentation Options"
        HideColumns["Hide Columns<br/>showColumnsCheckBox_<br/>Column selection"]
        GroupBy["Group By<br/>groupByCheckBox_<br/>bGroupBy_: wxChoice"]
        Chart["Chart Type<br/>chartCheckBox_<br/>bChart_: wxChoice"]
        CombineSplits["Combine Splits<br/>combineSplitsCheckBox_"]
    end
    
    FilterDlg --> Account
    FilterDlg --> Payee
    FilterDlg --> Category
    FilterDlg --> Tags
    FilterDlg --> PeriodRange
    FilterDlg --> DateRange
    FilterDlg --> Status
    FilterDlg --> Type
    FilterDlg --> Amount
    FilterDlg --> Number
    FilterDlg --> Notes
    FilterDlg --> Color
    FilterDlg --> CustomFields
    FilterDlg --> HideColumns
    FilterDlg --> GroupBy
    FilterDlg --> Chart
    FilterDlg --> CombineSplits
```

**Filter Evaluation:**

The dialog provides template methods to check if records match:

```mermaid
sequenceDiagram
    participant Caller
    participant FilterDlg as "mmFilterTransactionsDialog"
    participant Check as "mmIsRecordMatches<T>()"
    
    Caller->>FilterDlg: mmIsRecordMatches(transaction, splits)
    FilterDlg->>Check: Check each enabled filter
    
    alt Account filter enabled
        Check->>Check: Match ACCOUNTID
    end
    
    alt Date filter enabled
        Check->>Check: Match date range
    end
    
    alt Payee filter enabled
        Check->>Check: Match PAYEEID or pattern
    end
    
    alt Category filter enabled
        Check->>Check: Match CATEGID (with subcats?)
    end
    
    alt Has splits
        Check->>Check: Check split categories
    end
    
    Check-->>FilterDlg: true/false or split index
    FilterDlg-->>Caller: Match result
```

**Filter Result Types:**

| Return Value | Meaning |
|--------------|---------|
| `0` | No match |
| `1` | Transaction matches (not splits) |
| `2+` | Split transaction matches, value = split index + 1 |

**Settings Persistence:**

Filter settings are saved as JSON in `Model_Infotable`:
- Key: `"CHECK_FILTER_ID_ADV_{account_id}"` for per-account filters
- Key: `"TRANSACTIONS_FILTER"` for report mode
- Method: `mmGetJsonSettings()` serializes all filter states

Sources: [src/filtertransdialog.cpp:88-1967](), [src/filtertransdialog.h:20-283]()

### Split Transaction Dialog

#### mmSplitTransactionDialog

Manages splitting a transaction across multiple categories.

**Split Entry Structure:**

```mermaid
graph TB
    SplitDlg["mmSplitTransactionDialog"]
    
    subgraph "Split Grid"
        direction TB
        Row1["Row 1: Category | Amount | Tags | Notes button"]
        Row2["Row 2: Category | Amount | Tags | Notes button"]
        Row3["Row 3: Category | Amount | Tags | Notes button"]
        RowN["... up to 10 static rows"]
    end
    
    subgraph "Controls per Row"
        Category["mmComboBoxCategory<br/>Category selector"]
        Amount["mmTextCtrl<br/>Split amount"]
        TagCtrl["mmTagTextCtrl<br/>Tags for this split"]
        NotesBtn["wxButton<br/>Opens notes dialog"]
    end
    
    subgraph "Dialog Actions"
        Total["Total: Shows sum of splits"]
        Remaining["Remaining: Transaction - sum"]
        AddRow["Add Row button"]
        RemoveRow["Remove Row button"]
        OK["OK: Validate and save"]
    end
    
    SplitDlg --> Row1
    SplitDlg --> Row2
    SplitDlg --> Row3
    SplitDlg --> RowN
    
    Row1 --> Category
    Row1 --> Amount
    Row1 --> TagCtrl
    Row1 --> NotesBtn
    
    SplitDlg --> Total
    SplitDlg --> Remaining
    SplitDlg --> AddRow
    SplitDlg --> RemoveRow
    SplitDlg --> OK
```

**Split Data Structure:**

Each split is stored in the `Split` struct:
```cpp
struct Split {
    int64 CATEGID;          // Category ID
    double SPLITTRANSAMOUNT; // Split amount
    wxArrayInt64 TAGS;       // Tags for this split
    wxString NOTES;          // Notes for this split
};
```

**Validation Rules:**

1. At least one split must have non-zero amount
2. All splits must have valid category
3. Total can be less than or equal to transaction amount
4. Cannot exceed transaction amount (shows warning)

Sources: [src/splittransactionsdialog.cpp:147-659](), [src/splittransactionsdialog.h:20-127]()

---

## List Control System

### Virtual List Architecture

MoneyManagerEx uses virtual list controls (`wxLC_VIRTUAL` style) for efficient display of large datasets. The base class `mmListCtrl` provides column management, sorting, and styling.

#### mmListCtrl Base Class

**Key Responsibilities:**
- Column order and width persistence
- Sort state management (2-level sort)
- Item attribute styling (colors, fonts)
- Header context menu for column visibility

**Column Management:**

```mermaid
graph TB
    Info["ListColumnInfo<br/>Column metadata"]
    
    subgraph "Column Information Arrays"
        m_col_info_id["m_col_info_id<br/>Map: col_id → metadata"]
        m_col_id_nr["m_col_id_nr<br/>Array: display order"]
        m_col_nr_id["m_col_nr_id<br/>Map: display pos → col_id"]
    end
    
    subgraph "Persistence"
        Settings["Model_Setting"]
        ColOrder["Column order<br/>{prefix}_COLUMNORDER"]
        ColWidth["Column widths<br/>{prefix}_COL{id}_WIDTH"]
        SortCol["Sort column<br/>{prefix}_SORT_COL"]
        SortAsc["Sort ascending<br/>{prefix}_ASC"]
    end
    
    Info --> m_col_info_id
    m_col_id_nr --> Display["Display order"]
    m_col_nr_id --> Mapping["Position mapping"]
    
    m_col_info_id --> Settings
    m_col_id_nr --> Settings
    Settings --> ColOrder
    Settings --> ColWidth
    Settings --> SortCol
    Settings --> SortAsc
```

**Column Structure (ListColumnInfo):**

| Field | Type | Purpose |
|-------|------|---------|
| `col_id` | `int` | Unique column identifier |
| `visible` | `bool` | Default visibility |
| `header` | `wxString` | Column header text |
| `width` | `int` | Default width (_WA=auto, _WH=half) |
| `format` | `long` | Alignment (_FL=left, _FR=right, _FC=center) |
| `sortable` | `bool` | Can be used for sorting |

**Two-Level Sorting:**

Lists support two-level sorting stored in `m_sort_col_id[0]` and `m_sort_col_id[1]`:

```mermaid
sequenceDiagram
    participant User
    participant List as "mmListCtrl"
    participant Sort as "sortList()"
    participant Data as "m_trans vector"
    
    User->>List: Click column header
    List->>List: Set m_sort_col_id[0]
    List->>Sort: Call sortList()
    
    Sort->>Data: std::stable_sort(secondary)
    Note over Sort,Data: Sort by m_sort_col_id[1]
    
    Sort->>Data: std::stable_sort(primary)
    Note over Sort,Data: Sort by m_sort_col_id[0]
    
    Sort->>List: Update sort icons
    List->>List: RefreshItems()
    List-->>User: Display sorted list
```

Sources: [src/mmpanelbase.cpp:45-805](), [src/mmpanelbase.h:30-134]()

#### TransactionListCtrl

Specialized virtual list for displaying transactions in `mmCheckingPanel`.

**Column Definitions:**

```mermaid
graph LR
    subgraph "Standard Columns"
        COL_ICON["ICON"]
        COL_SN["SN (Sequence)"]
        COL_ID["ID"]
        COL_DATE["DATE"]
        COL_TIME["TIME"]
        COL_NUMBER["NUMBER"]
        COL_ACCOUNT["ACCOUNT"]
        COL_PAYEE["PAYEE_STR"]
        COL_STATUS["STATUS"]
        COL_CATEGORY["CATEGORY"]
        COL_TAGS["TAGS"]
    end
    
    subgraph "Amount Columns"
        COL_WITHDRAWAL["WITHDRAWAL"]
        COL_DEPOSIT["DEPOSIT"]
        COL_BALANCE["BALANCE"]
        COL_CREDIT["CREDIT"]
    end
    
    subgraph "Extra Columns"
        COL_NOTES["NOTES"]
        COL_DELETED["DELETEDTIME"]
        COL_UDFC01["UDFC01"]
        COL_UDFC02["UDFC02"]
        COL_UDFC03["UDFC03"]
        COL_UDFC04["UDFC04"]
        COL_UDFC05["UDFC05"]
        COL_UPDATED["UPDATEDTIME"]
    end
```

**Item Rendering:**

Each transaction item uses `wxListItemAttr` for visual styling:

| Attribute | Condition | Purpose |
|-----------|-----------|---------|
| `m_attr1` | Even row, non-reconciled | Alternate row color |
| `m_attr2` | Odd row, non-reconciled | Standard row color |
| `m_attr3` | Even row, future date | Future transaction color |
| `m_attr4` | Odd row, future date | Future transaction color |
| `m_attr5` | Even row, reconciled | Bold font |
| `m_attr6` | Odd row, reconciled | Bold font |
| `m_attr11-17` | User color 1-7 | Custom user colors |
| `m_attr21-27` | User color 1-7 + reconciled | Custom colors + bold |

**Virtual List Data Flow:**

```mermaid
sequenceDiagram
    participant wxWidgets as "wxWidgets<br/>List Control"
    participant List as "TransactionListCtrl"
    participant Data as "m_trans vector"
    participant Panel as "mmCheckingPanel"
    
    wxWidgets->>List: OnGetItemText(item, col)
    List->>List: Map col_nr to col_id
    List->>Data: Access m_trans[item]
    Data-->>List: Fused_Transaction
    List->>List: Format data for col_id
    List-->>wxWidgets: Return formatted text
    
    wxWidgets->>List: OnGetItemImage(item)
    List->>Data: Get m_trans[item].STATUS
    List-->>wxWidgets: Return icon index
    
    wxWidgets->>List: OnGetItemAttr(item)
    List->>Data: Check m_trans[item] properties
    List->>List: Select attr based on:<br/>- Row parity<br/>- Reconciled status<br/>- Future date<br/>- User color
    List-->>wxWidgets: Return wxListItemAttr*
```

**Right-Click Context Menu:**

The list provides extensive context menu operations:

| Menu Item | Event | Action |
|-----------|-------|--------|
| New Withdrawal/Deposit/Transfer | `MENU_TREEPOPUP_*` | Create new transaction |
| Edit | `MENU_TREEPOPUP_EDIT2` | Edit selected transaction(s) |
| Duplicate | `MENU_ON_DUPLICATE_TRANSACTION` | Duplicate transaction |
| Delete | `MENU_TREEPOPUP_DELETE2` | Mark as deleted |
| Restore | `MENU_TREEPOPUP_RESTORE` | Restore deleted transaction |
| Mark Reconciled/Void/etc. | `MENU_TREEPOPUP_MARK*` | Change status |
| Copy | `MENU_ON_COPY_TRANSACTION` | Copy to clipboard |
| Paste | `MENU_ON_PASTE_TRANSACTION` | Paste transactions |
| Set User Color 0-7 | `MENU_ON_SET_UDC0-7` | Apply user-defined color |
| View Other Account | `MENU_TREEPOPUP_VIEW_OTHER_ACCOUNT` | For transfers |
| Organize Attachments | `MENU_TREEPOPUP_ORGANIZE_ATTACHMENTS` | Manage attachments |

Sources: [src/mmchecking_list.cpp:45-1750](), [src/mmchecking_list.h:22-144]()

---

## Custom Fields System

### Architecture

The custom fields system allows users to define additional fields for transactions, accounts, and other entities.

**Component Structure:**

```mermaid
graph TB
    subgraph "Database Layer"
        Model_CustomField["Model_CustomField<br/>Field definitions<br/>CUSTOMFIELD_V1"]
        Model_CustomFieldData["Model_CustomFieldData<br/>Field values<br/>CUSTOMFIELDDATA_V1"]
    end
    
    subgraph "UI Layer"
        mmCustomData["mmCustomData<br/>Base class"]
        mmCustomDataTransaction["mmCustomDataTransaction<br/>Transaction fields"]
        mmCustomDataStock["mmCustomDataStock<br/>Stock fields"]
    end
    
    subgraph "Field Types"
        STRING["String Field<br/>wxTextCtrl"]
        INTEGER["Integer Field<br/>wxSpinCtrl"]
        DECIMAL["Decimal Field<br/>mmTextCtrl"]
        BOOLEAN["Boolean Field<br/>wxCheckBox"]
        DATE["Date Field<br/>mmDatePickerCtrl"]
        TIME["Time Field<br/>wxTimePickerCtrl"]
        SINGLECHOICE["Single Choice<br/>wxChoice"]
        MULTICHOICE["Multi Choice<br/>wxCheckListBox"]
    end
    
    mmCustomData --> mmCustomDataTransaction
    mmCustomData --> mmCustomDataStock
    
    Model_CustomField -->|"Defines types"| STRING
    Model_CustomField -->|"Defines types"| INTEGER
    Model_CustomField -->|"Defines types"| DECIMAL
    Model_CustomField -->|"Defines types"| BOOLEAN
    Model_CustomField -->|"Defines types"| DATE
    Model_CustomField -->|"Defines types"| TIME
    Model_CustomField -->|"Defines types"| SINGLECHOICE
    Model_CustomField -->|"Defines types"| MULTICHOICE
    
    mmCustomDataTransaction -->|"Reads"| Model_CustomField
    mmCustomDataTransaction -->|"Reads/Writes"| Model_CustomFieldData
```

**Custom Field Creation Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "Transaction Dialog"
    participant CustomPanel as "mmCustomDataTransaction"
    participant DB_Field as "Model_CustomField"
    participant DB_Data as "Model_CustomFieldData"
    
    User->>Dialog: Open transaction dialog
    Dialog->>CustomPanel: FillCustomFields()
    
    CustomPanel->>DB_Field: Find fields for reftype
    DB_Field-->>CustomPanel: Field definitions
    
    loop For each custom field
        CustomPanel->>CustomPanel: Create control by type
        CustomPanel->>DB_Data: Load existing value
        DB_Data-->>CustomPanel: Field value
        CustomPanel->>CustomPanel: Set control value
    end
    
    CustomPanel-->>Dialog: Panel ready
    Dialog-->>User: Show dialog with custom fields
    
    User->>Dialog: Save transaction
    Dialog->>CustomPanel: SaveCustomFieldData()
    
    loop For each custom field
        CustomPanel->>CustomPanel: Get control value
        CustomPanel->>DB_Data: Save(refid, fieldid, value)
    end
    
    DB_Data-->>CustomPanel: Saved
    CustomPanel-->>Dialog: Complete
```

**Field Type Implementation:**

| Type | Control | Value Storage | Validation |
|------|---------|---------------|------------|
| `STRING` | `wxTextCtrl` | Direct text | Optional regex |
| `INTEGER` | `wxSpinCtrl` | Integer as string | Min/max range |
| `DECIMAL` | `mmTextCtrl` | Decimal as string | Scale parameter |
| `BOOLEAN` | `wxCheckBox` | "TRUE"/"FALSE" | None |
| `DATE` | `mmDatePickerCtrl` | ISO date string | Date range |
| `TIME` | `wxTimePickerCtrl` | ISO time string | None |
| `SINGLECHOICE` | `wxChoice` | Selected option | Must match list |
| `MULTICHOICE` | `wxCheckListBox` | Comma-separated | None |

**Panel Toggle:**

Custom fields panel can be shown/hidden:
- Button with right arrow icon (ID: `ID_DIALOG_TRANS_CUSTOMFIELDS`)
- Expands dialog width by `m_custom_fields->GetMinWidth()`
- State persisted via dialog size in `Model_Infotable`

Sources: [src/mmcustomdata.cpp:34-685](), [src/mmcustomdata.h:20-140]()

---

## Integration with Panels

UI components integrate with panel classes to provide complete screens.

### Panel and List Integration

```mermaid
graph TB
    Panel["Panel Class<br/>(e.g., mmCheckingPanel)"]
    List["List Control<br/>(e.g., TransactionListCtrl)"]
    Header["Header Controls<br/>Filters, buttons"]
    Footer["Footer Controls<br/>Info, buttons"]
    
    subgraph "Data Flow"
        Filter["Filter Settings"]
        DataModel["Data Model<br/>(e.g., Model_Checking)"]
        DisplayData["Display Data<br/>(e.g., m_trans vector)"]
    end
    
    Panel --> Header
    Panel --> List
    Panel --> Footer
    
    Header -->|"Apply filters"| Filter
    Filter -->|"Query"| DataModel
    DataModel -->|"Load"| DisplayData
    DisplayData -->|"Display"| List
    
    List -->|"Selection events"| Panel
    Panel -->|"Update"| Header
    Panel -->|"Update"| Footer
    
    Footer -->|"New/Edit/Delete"| Dialog["Transaction Dialog"]
    Dialog -->|"Save"| DataModel
    DataModel -->|"Refresh"| Panel
```

**Panel Lifecycle:**

1. **Create**: Panel constructs header, list control, and footer
2. **Filter**: User modifies filter settings
3. **Load**: `filterList()` queries models and populates display vector
4. **Sort**: `sortList()` sorts display vector by user preference
5. **Display**: Virtual list renders items on demand via `OnGetItemText()`
6. **Select**: User selects items, panel updates footer info
7. **Action**: User triggers action (edit/delete), opens dialog
8. **Refresh**: Dialog saves changes, panel reloads data

Sources: [src/mmcheckingpanel.cpp:172-1300](), [src/mmpanelbase.cpp:45-805]()

---

## Summary Tables

### UI Component Quick Reference

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `mmComboBox` | Base combo with autocomplete | Lazy init, pattern matching |
| `mmComboBoxAccount` | Account selection | Excludes closed option |
| `mmComboBoxPayee` | Payee selection | Inline creation |
| `mmComboBoxCategory` | Category selection | Hierarchical display |
| `mmTextCtrl` | Amount input | Calculator support |
| `mmDatePickerCtrl` | Date/time selection | Platform-adaptive |
| `mmTagTextCtrl` | Tag input | Autocomplete, validation |
| `mmColorButton` | Color selection | User-defined colors |

### Dialog Reference

| Dialog | Purpose | Key Controls | Mode Support |
|--------|---------|--------------|--------------|
| `mmTransDialog` | Transaction entry | Account, payee, amount, category, splits | New/Edit/Duplicate |
| `mmBDDialog` | Scheduled transactions | + Repeat pattern, due date, auto-execute | New/Edit/Duplicate/Enter |
| `mmFilterTransactionsDialog` | Advanced filtering | 15+ filter types, presentation options | Report/Panel |
| `mmSplitTransactionDialog` | Split categories | Up to 10 split rows | N/A |

### List Control Reference

| List Control | Data Source | Special Features |
|--------------|-------------|------------------|
| `TransactionListCtrl` | `Fused_Transaction` | 2-level sort, user colors, 23 columns |
| `billsDepositsListCtrl` | `Model_Billsdeposits` | Auto-execution status, repeat info |
| `mmAssetsListCtrl` | `Model_Asset` | Asset type icons |
| `StocksListCtrl` | `Model_Stock` | Share calculations, gain/loss |

Sources: [src/mmSimpleDialogs.cpp:263-807](), [src/transdialog.cpp:101-1441](), [src/mmchecking_list.cpp:95-1750]()

---

