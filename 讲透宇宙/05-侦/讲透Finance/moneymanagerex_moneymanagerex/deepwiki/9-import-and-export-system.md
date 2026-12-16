<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 9 Import and Export System · fetched 2026-11-12 -->

# Import and Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db/DB_Upgrade.h](src/db/DB_Upgrade.h)
- [src/import_export/export.cpp](src/import_export/export.cpp)
- [src/import_export/export.h](src/import_export/export.h)
- [src/import_export/qif_export.cpp](src/import_export/qif_export.cpp)
- [src/import_export/qif_export.h](src/import_export/qif_export.h)
- [src/import_export/qif_import.cpp](src/import_export/qif_import.cpp)
- [src/import_export/qif_import.h](src/import_export/qif_import.h)
- [src/import_export/qif_import_gui.cpp](src/import_export/qif_import_gui.cpp)
- [src/import_export/qif_import_gui.h](src/import_export/qif_import_gui.h)
- [src/import_export/univcsvdialog.cpp](src/import_export/univcsvdialog.cpp)
- [src/import_export/univcsvdialog.h](src/import_export/univcsvdialog.h)

</details>



## Purpose and Scope

The Import and Export System provides functionality for exchanging transaction data between MoneyManagerEx and external sources. It supports multiple file formats (CSV, XML, QIF, JSON, OFX) with configurable field mapping, data validation, duplicate detection, and pattern matching capabilities. This document covers the architecture, dialogs, parsers, and validation components.

For information about WebApp cloud synchronization, see [WebApp Integration](#9.4). For details on specific data models used during import/export, see [Data Models and Business Logic](#12).

---

## System Architecture

The import/export system consists of three primary dialog classes, supporting parsers, and shared export utilities:

```mermaid
graph TB
    subgraph "Dialog Layer"
        UNIVCSV["mmUnivCSVDialog<br/>Universal CSV/XML Handler"]
        QIFIMP["mmQIFImportDialog<br/>QIF Import UI"]
        QIFEXP["mmQIFExportDialog<br/>Multi-format Export UI"]
    end
    
    subgraph "Parser Layer"
        CSVPARSE["CSV Line Parser<br/>Delimiter & Encoding"]
        XMLPARSE["XML Parser<br/>wxXML"]
        QIFPARSE["mmQIFImport<br/>QIF Line Parser"]
        JSONGEN["RapidJSON<br/>JSON Generation"]
    end
    
    subgraph "Validation Layer"
        PAYEEMATCH["Payee Pattern Matching<br/>wxRegEx"]
        CATVALID["Category Validation<br/>Hierarchical Lookup"]
        DUPDETECT["Duplicate Detection<br/>Transaction Comparison"]
        DATEPARSE["Date Format Detection<br/>mmDates"]
    end
    
    subgraph "Export Utilities"
        EXPUTIL["mmExportTransaction<br/>Format Conversion"]
        QIFFMT["QIF Formatter"]
        CSVFMT["CSV Formatter"]
        JSONFMT["JSON Formatter"]
    end
    
    subgraph "Model Integration"
        MCHECK["Model_Checking"]
        MPAYEE["Model_Payee"]
        MCATEG["Model_Category"]
        MACCT["Model_Account"]
        MTAG["Model_Tag"]
        MCUSTOM["Model_CustomFieldData"]
    end
    
    UNIVCSV --> CSVPARSE
    UNIVCSV --> XMLPARSE
    QIFIMP --> QIFPARSE
    QIFEXP --> EXPUTIL
    
    UNIVCSV --> PAYEEMATCH
    UNIVCSV --> CATVALID
    QIFIMP --> PAYEEMATCH
    QIFIMP --> DUPDETECT
    QIFIMP --> DATEPARSE
    
    EXPUTIL --> QIFFMT
    EXPUTIL --> CSVFMT
    EXPUTIL --> JSONFMT
    QIFEXP --> JSONGEN
    
    PAYEEMATCH --> MPAYEE
    CATVALID --> MCATEG
    CSVPARSE --> MCHECK
    QIFPARSE --> MCHECK
    EXPUTIL --> MCHECK
    EXPUTIL --> MACCT
    EXPUTIL --> MTAG
    EXPUTIL --> MCUSTOM
    
    style UNIVCSV fill:#e1f5ff
    style QIFIMP fill:#e1f5ff
    style QIFEXP fill:#e1f5ff
    style EXPUTIL fill:#fff4e1
```

**Sources:**
- [src/import_export/univcsvdialog.h:75-259]()
- [src/import_export/qif_import_gui.h:34-153]()
- [src/import_export/qif_export.h:28-86]()
- [src/import_export/export.h:24-47]()

---

## Supported File Formats

| Format | Import | Export | Implementation | Key Features |
|--------|--------|--------|----------------|--------------|
| **CSV** | ✓ | ✓ | `mmUnivCSVDialog` | Custom delimiters, encoding detection, field mapping |
| **XML** | ✓ | ✓ | `mmUnivCSVDialog` | Structured data, custom field support |
| **QIF** | ✓ | ✓ | `mmQIFImportDialog`, `mmQIFExportDialog` | Quicken format, split transactions, transfers |
| **JSON** | ✗ | ✓ | `mmQIFExportDialog` | Complete data export with attachments |
| **OFX** | ✓ | ✗ | (See page 9.3) | Bank downloads, automated import |

**Sources:**
- [src/import_export/univcsvdialog.h:81-87]()
- [src/import_export/qif_export.h:34]()

---

## Universal CSV/XML Dialog System

### Dialog Architecture

The `mmUnivCSVDialog` class provides a unified interface for both CSV and XML import/export operations. It supports four dialog types controlled by the `EDialogType` enumeration:

```mermaid
graph LR
    subgraph "mmUnivCSVDialog Modes"
        IMPCSV["DIALOG_TYPE_IMPORT_CSV"]
        EXPCSV["DIALOG_TYPE_EXPORT_CSV"]
        IMPXML["DIALOG_TYPE_IMPORT_XML"]
        EXPXML["DIALOG_TYPE_EXPORT_XML"]
    end
    
    subgraph "Core Components"
        FIELDMAP["Field Mapping System<br/>csvFieldOrder_"]
        PRESET["Preset Manager<br/>m_preset_id"]
        PREVIEW["Data Preview<br/>m_list_ctrl_"]
        VALIDATOR["Data Validator<br/>validateData()"]
    end
    
    subgraph "Import Pipeline"
        FILEREAD["File Reading<br/>Encoding Detection"]
        TOKENIZE["Line Tokenization<br/>parseToken()"]
        VALIDATE["Validation<br/>tran_holder"]
        SAVE["Save to DB<br/>Model_Checking"]
    end
    
    IMPCSV --> FIELDMAP
    IMPXML --> FIELDMAP
    FIELDMAP --> PRESET
    FIELDMAP --> PREVIEW
    
    IMPCSV --> FILEREAD
    FILEREAD --> TOKENIZE
    TOKENIZE --> VALIDATE
    VALIDATE --> VALIDATOR
    VALIDATOR --> SAVE
    
    style IMPCSV fill:#e1f5ff
    style IMPXML fill:#e1f5ff
```

**Sources:**
- [src/import_export/univcsvdialog.h:81-87]()
- [src/import_export/univcsvdialog.cpp:86-141]()

### Field Mapping System

The dialog maintains a mapping between CSV columns and transaction fields using the `EUnivCvs` enumeration and `csvFieldOrder_` vector:

| Field Constant | Description | Database Mapping |
|----------------|-------------|------------------|
| `UNIV_CSV_ID` | Transaction ID | `TRANSID` |
| `UNIV_CSV_DATE` | Transaction Date | `TRANSDATE` |
| `UNIV_CSV_STATUS` | Transaction Status | `STATUS` |
| `UNIV_CSV_TYPE` | Transaction Type | `TRANSCODE` |
| `UNIV_CSV_ACCOUNT` | Account Name | `ACCOUNTID` |
| `UNIV_CSV_PAYEE` | Payee Name | `PAYEEID` |
| `UNIV_CSV_AMOUNT` | Transaction Amount | `TRANSAMOUNT` |
| `UNIV_CSV_CURRENCY` | Currency Symbol | `CURRENCYID` |
| `UNIV_CSV_CATEGORY` | Category Name | `CATEGID` |
| `UNIV_CSV_SUBCATEGORY` | Subcategory (deprecated) | Merged with `CATEGID` |
| `UNIV_CSV_TAGS` | Tags | `Model_Taglink` |
| `UNIV_CSV_TRANSNUM` | Transaction Number | `TRANSACTIONNUMBER` |
| `UNIV_CSV_NOTES` | Notes | `NOTES` |
| `UNIV_CSV_WITHDRAWAL` | Withdrawal Amount | Negative `TRANSAMOUNT` |
| `UNIV_CSV_DEPOSIT` | Deposit Amount | Positive `TRANSAMOUNT` |
| `UNIV_CSV_BALANCE` | Running Balance | (Ignored on import) |
| `UNIV_CSV_DONTCARE` | Ignored Column | (Not mapped) |

Custom fields are dynamically added starting at `UNIV_CSV_LAST + 1` with their field IDs stored in `CSVFieldName_`.

**Sources:**
- [src/import_export/univcsvdialog.h:109-128]()
- [src/import_export/univcsvdialog.cpp:102-304]()

### Configuration and Presets

Presets are stored in `Model_Setting` with keys formatted as `CSV_SETTINGS_%d` or `XML_SETTINGS_%d`. Each preset contains:

```cpp
// Preset JSON Structure (stored in Model_Setting)
{
    "SETTING_NAME": "My Bank Import",
    "DATE_MASK": "%Y-%m-%d",
    "DELIMITER": ",",
    "DECIMAL": ".",
    "ENCODING": "UTF-8",
    "FIELDS": ["Date", "Payee", "Amount", "Category"],
    "FIELD_WIDTHS": [90, 200, 100, 150],
    "AMOUNT_SIGN": 0,  // PositiveIsDeposit
    "TYPE_DEPOSIT": "Deposit",
    "IGNORE_FIRST_ROWS": 1,
    "IGNORE_LAST_ROWS": 0
}
```

Account-specific default presets are stored in `Model_Infotable` as `CSV_ACCOUNT_PRESETS` or `XML_ACCOUNT_PRESETS` with account ID mapping.

**Sources:**
- [src/import_export/univcsvdialog.cpp:223-246]()
- [src/import_export/univcsvdialog.cpp:687-841]()

### Data Preview and Validation

The dialog provides three preview tabs during import:

```mermaid
graph TB
    subgraph "Preview Tabs"
        DATATAB["Data Tab<br/>m_list_ctrl_<br/>Transaction Preview"]
        PAYEETAB["Payee Tab<br/>payeeListBox_<br/>New/Existing Status"]
        CATTAB["Category Tab<br/>categoryListBox_<br/>New/Existing Status"]
    end
    
    subgraph "Validation Process"
        VALIDATE["validateData()<br/>tran_holder"]
        PAYEECHECK["Payee Validation<br/>m_CSVpayeeNames"]
        CATEGCHECK["Category Validation<br/>m_CSVcategoryNames"]
        DATECHECK["Date Parsing<br/>wxDateTime"]
    end
    
    DATATAB --> VALIDATE
    VALIDATE --> PAYEECHECK
    VALIDATE --> CATEGCHECK
    VALIDATE --> DATECHECK
    
    PAYEECHECK --> PAYEETAB
    CATEGCHECK --> CATTAB
    
    style DATATAB fill:#e1f5ff
    style VALIDATE fill:#fff4e1
```

The `tran_holder` structure accumulates parsed data for validation:

**Sources:**
- [src/import_export/univcsvdialog.h:131-147]()
- [src/import_export/univcsvdialog.cpp:489-531]()
- [src/import_export/univcsvdialog.cpp:2445-2561]()

### Import Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Dialog as mmUnivCSVDialog
    participant Parser as Line Parser
    participant Validator
    participant PayeeMatch as Payee Matcher
    participant Model as Model_Checking
    
    User->>Dialog: OnImport()
    Dialog->>Dialog: Open file with encoding
    loop For each line
        Dialog->>Parser: Read line, split by delimiter
        Parser->>Dialog: Token array
        Dialog->>Dialog: parseToken() for each field
        Dialog->>Validator: validateData(tran_holder)
        Validator->>PayeeMatch: Pattern match (if enabled)
        PayeeMatch->>Validator: Matched payee ID
        Validator->>Dialog: Valid transaction
        Dialog->>Model: save() transaction
    end
    Dialog->>User: Display import summary
```

**Sources:**
- [src/import_export/univcsvdialog.cpp:2181-2443]()
- [src/import_export/univcsvdialog.cpp:2445-2561]()

### Export Process

Export functionality writes transactions in CSV or XML format with optional column headers:

```mermaid
graph LR
    subgraph "Export Configuration"
        ACCTSEL["Account Selection<br/>m_choice_account_"]
        DATERANGE["Date Range Filter"]
        HEADERS["Export Column Titles<br/>m_checkBoxExportTitles"]
    end
    
    subgraph "Export Process"
        FETCH["Fetch Transactions<br/>Model_Checking"]
        FORMAT["Format Data<br/>inQuotes()"]
        WRITE["Write to File<br/>wxTextOutputStream"]
    end
    
    ACCTSEL --> FETCH
    DATERANGE --> FETCH
    FETCH --> FORMAT
    FORMAT --> WRITE
    HEADERS --> WRITE
    
    style FORMAT fill:#fff4e1
```

**Sources:**
- [src/import_export/univcsvdialog.cpp:2566-2776]()

---

## QIF Import System

### QIF File Format

The QIF (Quicken Interchange Format) parser recognizes line types based on the first character:

| Line Type | Character | Field | Example |
|-----------|-----------|-------|---------|
| `Date` | D | Transaction date | `D12/31/2023` |
| `Amount` | T | Total amount | `T-100.00` |
| `Payee` | P | Payee name | `PGrocery Store` |
| `Category` | L | Category/Transfer | `LFood:Groceries` or `L[Checking]` |
| `Memo` | M | Notes | `MWeekly shopping` |
| `Status` | C | Cleared status | `CR` (reconciled) |
| `TransNumber` | N | Check/reference | `N1234` |
| `CategorySplit` | S | Split category | `SFood:Groceries` |
| `AmountSplit` | $ | Split amount | `$-50.00` |
| `MemoSplit` | E | Split memo | `EGroceries` |
| `EOTLT` | ^ | End of transaction | `^` |
| `AcctType` | ! | Account header | `!Account` or `!Type:Cash` |

**Sources:**
- [src/import_export/qif_import.h:78-99]()
- [src/import_export/qif_import.cpp:82-119]()

### QIF Import Dialog Architecture

```mermaid
graph TB
    subgraph "mmQIFImportDialog"
        UI["User Interface"]
        FILESEL["File Selection<br/>file_name_ctrl_"]
        ACCTSEL["Account Override<br/>accountDropDown_"]
        FILTERS["Filtering Options"]
    end
    
    subgraph "Filtering Configuration"
        DATEFILTER["Date Range<br/>fromDateCtrl_<br/>toDateCtrl_"]
        DUPFILTER["Duplicate Detection<br/>dupTransMethod_<br/>dupTransAction_"]
        ENCODING["Encoding Selection<br/>m_choiceEncoding"]
    end
    
    subgraph "Parsing & Validation"
        PARSE["mmReadQIFFile()"]
        DATEDETECT["Date Format Detection<br/>mmDates"]
        DECIMALDET["Decimal Separator Detection"]
        COMPLETE["completeTransaction()"]
    end
    
    subgraph "Data Preview"
        LOGTAB["Log Tab<br/>log_field_"]
        DATATAB["Transaction Tab<br/>dataListBox_"]
        ACCTAB["Account Tab<br/>accListBox_"]
        PAYEETAB["Payee Tab<br/>payeeListBox_"]
        CATTAB["Category Tab<br/>categoryListBox_"]
    end
    
    UI --> FILESEL
    UI --> ACCTSEL
    UI --> FILTERS
    
    FILTERS --> DATEFILTER
    FILTERS --> DUPFILTER
    FILTERS --> ENCODING
    
    FILESEL --> PARSE
    PARSE --> DATEDETECT
    PARSE --> DECIMALDET
    PARSE --> COMPLETE
    
    COMPLETE --> DATATAB
    COMPLETE --> ACCTAB
    COMPLETE --> PAYEETAB
    COMPLETE --> CATTAB
    PARSE --> LOGTAB
    
    style PARSE fill:#fff4e1
    style COMPLETE fill:#fff4e1
```

**Sources:**
- [src/import_export/qif_import_gui.h:34-153]()
- [src/import_export/qif_import_gui.cpp:114-418]()

### Date Format Auto-Detection

The QIF import uses `mmDates` class to automatically detect date formats by analyzing transaction dates:

```mermaid
graph LR
    subgraph "Date Detection Process"
        COLLECT["Collect Date Samples<br/>doHandleStatistics()"]
        ANALYZE["Analyze Patterns<br/>doFinalizeStatistics()"]
        SELECT["Select Format<br/>getDateFormat()"]
    end
    
    subgraph "Supported Formats"
        ISO["ISO: YYYY-MM-DD"]
        US["US: MM/DD/YYYY"]
        EU["EU: DD/MM/YYYY"]
        OTHER["Other variants"]
    end
    
    COLLECT --> ANALYZE
    ANALYZE --> SELECT
    SELECT --> ISO
    SELECT --> US
    SELECT --> EU
    SELECT --> OTHER
```

Date detection examines separators (`/`, `-`, `.`), position patterns, and value ranges to determine the most likely format.

**Sources:**
- [src/import_export/qif_import_gui.cpp:524-572]()

### Duplicate Detection Methods

The QIF importer supports three duplicate detection strategies:

```mermaid
graph TB
    subgraph "Duplicate Detection Methods"
        METHOD0["Method 0: By Transaction Number<br/>Compare TRANSACTIONNUMBER"]
        METHOD1["Method 1: By Amount & Exact Date<br/>Compare TRANSAMOUNT + TRANSDATE"]
        METHOD2["Method 2: By Amount & Nearby Date<br/>Compare TRANSAMOUNT + TRANSDATE ±3 days"]
    end
    
    subgraph "Actions on Match"
        SKIP["Action 0: Skip Transaction"]
        FLAG["Action 1: Flag as Duplicate<br/>Set STATUS = 'D'"]
    end
    
    METHOD0 --> SKIP
    METHOD0 --> FLAG
    METHOD1 --> SKIP
    METHOD1 --> FLAG
    METHOD2 --> SKIP
    METHOD2 --> FLAG
    
    style METHOD0 fill:#e1f5ff
    style METHOD1 fill:#e1f5ff
    style METHOD2 fill:#e1f5ff
```

The duplicate check compares against existing transactions in the target account, storing matched transaction IDs in `m_duplicateTransactions`.

**Sources:**
- [src/import_export/qif_import_gui.cpp:216-236]()
- [src/import_export/qif_import_gui.cpp:1233-1341]()

### Transfer Handling

QIF transfers are identified by categories enclosed in brackets `[Account Name]`. The import process:

1. Detects bracket notation in category field
2. Looks up or creates target account
3. Sets `TRANSCODE` to `Transfer`
4. Maps source account to `ACCOUNTID`
5. Maps target account to `TOACCOUNTID`
6. Preserves original payee in notes

**Sources:**
- [src/import_export/qif_import_gui.cpp:633-661]()
- [src/import_export/qif_import_gui.cpp:1027-1141]()

---

## QIF and Multi-Format Export

### Export Dialog

The `mmQIFExportDialog` supports exporting to three formats:

```mermaid
graph TB
    subgraph "Export Formats"
        CSV["CSV<br/>Comma-separated"]
        JSON["JSON<br/>Complete data dump"]
        QIF["QIF<br/>Quicken format"]
    end
    
    subgraph "Export Options"
        CATEGS["Export Categories<br/>cCategs_"]
        ACCTS["Account Selection<br/>accountsCheckBox_"]
        DATERANGE["Date Range<br/>fromDateCtrl_/toDateCtrl_"]
        DATEMASK["Date Format<br/>m_choiceDateFormat"]
    end
    
    subgraph "Output Options"
        TOFILE["Write to File<br/>toFileCheckBox_"]
        CLIPBOARD["(Future: Clipboard)"]
    end
    
    CSV --> TOFILE
    JSON --> TOFILE
    QIF --> TOFILE
    
    CATEGS --> CSV
    CATEGS --> JSON
    CATEGS --> QIF
    
    ACCTS --> CSV
    ACCTS --> JSON
    ACCTS --> QIF
    
    DATERANGE --> CSV
    DATERANGE --> QIF
    
    DATEMASK --> CSV
    DATEMASK --> QIF
    
    style CSV fill:#e1f5ff
    style JSON fill:#e1f5ff
    style QIF fill:#e1f5ff
```

**Sources:**
- [src/import_export/qif_export.h:28-86]()
- [src/import_export/qif_export.cpp:106-248]()

### Export Utilities - Transaction Formatting

The `mmExportTransaction` class provides static methods for formatting transactions in different formats:

#### QIF Format

```cpp
// QIF transaction structure (from getTransactionQIF)
D12/31/2023          // Date
CR                   // Cleared status (R = reconciled)
T-100.00            // Total amount
PGrocery Store      // Payee
N1234               // Check number
LFood:Groceries/tag1:tag2  // Category/tags
MWeekly shopping    // Memo
SFood:Produce       // Split category
$-30.00            // Split amount
EFresh vegetables   // Split memo
^                   // End of transaction
```

**Sources:**
- [src/import_export/export.cpp:127-219]()

#### CSV Format

CSV export includes these columns with configurable delimiters:

| Column | Content | Notes |
|--------|---------|-------|
| ID | `TRANSID` | Unique identifier |
| Date | `TRANSDATE` | Formatted per date mask |
| Status | `STATUS` | R/C/V/F/D |
| Type | `TRANSCODE` | Withdrawal/Deposit/Transfer |
| Account | `ACCOUNTNAME` | Source account |
| Payee | `PAYEENAME` or account name | For transfers, uses target account |
| Category | `CATEGNAME` | Full path with `:` separator |
| Amount | `TRANSAMOUNT` | Decimal with 2 places |
| Currency | `CURRENCY_SYMBOL` | Currency symbol |
| Number | `TRANSACTIONNUMBER` | Check/reference |
| Notes | `NOTES` | Memo field |

Split transactions generate multiple CSV rows with the same ID but different categories and amounts.

**Sources:**
- [src/import_export/export.cpp:40-125]()

#### JSON Format

JSON export produces a complete data structure including:

```javascript
{
  "CATEGORIES": [...],           // All categories
  "transactions": [...],         // Transaction array with Full_Data
  "ACCOUNTS": [...],            // Referenced accounts
  "PAYEES": [...],              // Referenced payees
  "TAGS": [...],                // Referenced tags
  "ATTACHMENTS": {              // Attachment metadata
    "FOLDER": "...",
    "FULL_PATH": "...",
    "ATTACHMENTS_DATA": [...]
  },
  "CUSTOM_FIELDS": {            // Custom field definitions
    "CUSTOM_FIELDS_DEFINITION": [...],
    "CUSTOM_FIELDS_DATA": [...]
  }
}
```

JSON export includes complete referential data, making it suitable for full database exports and migrations.

**Sources:**
- [src/import_export/export.cpp:306-541]()
- [src/import_export/qif_export.cpp:428-645]()

### Account Header Generation

QIF exports require account headers before transaction sections:

```qif
!Account
NChecking Account         // Account name
TBank                     // Account type (Bank/Cash/CCard/Invst)
D[USD]                    // Currency code
$1000.00                  // Initial balance (optional)
^
!Type:Cash
// Transactions follow...
```

Account type mapping between MMEX and QIF:

| MMEX Type | QIF Type |
|-----------|----------|
| `Checking` | `Bank` |
| `Cash` | `Cash` |
| `Credit Card` | `CCard` |
| `Investment` | `Invst` |
| `Asset` | `Oth A` |
| `Liability` | `Oth L` |

**Sources:**
- [src/import_export/export.cpp:221-248]()
- [src/import_export/export.cpp:268-304]()

---

## Data Validation and Matching

### Payee Pattern Matching

Both CSV and QIF import support regex-based payee pattern matching. When enabled, the system:

1. Compiles regex patterns from `Model_Payee.PATTERN` field
2. Matches imported payee names against patterns
3. Replaces matched names with database payee
4. Optionally adds match details to transaction notes

```mermaid
graph LR
    subgraph "Pattern Matching Process"
        COMPILE["Compile Patterns<br/>compilePayeeRegEx()"]
        STORE["Store in Map<br/>payeeMatchPatterns_"]
        MATCH["Match Import Name<br/>wxRegEx::Matches()"]
        REPLACE["Replace Payee ID"]
    end
    
    subgraph "Pattern Storage"
        KEY["Key: <accountId, payeeName>"]
        VALUE["Value: <priority, pattern, regex>"]
    end
    
    COMPILE --> STORE
    STORE --> KEY
    STORE --> VALUE
    MATCH --> REPLACE
    
    style COMPILE fill:#fff4e1
    style MATCH fill:#fff4e1
```

Patterns are account-specific and support multiple patterns per payee with priority ordering.

**Sources:**
- [src/import_export/univcsvdialog.cpp:2777-2826]()
- [src/import_export/qif_import_gui.cpp:1387-1433]()

### Category Validation

Categories are validated against the hierarchical structure in `Model_Category`:

```mermaid
graph TB
    subgraph "Category Resolution"
        PARSE["Parse Category String<br/>Split by delimiter"]
        LOOKUP["Lookup in Model_Category<br/>Case-insensitive"]
        CREATE["Create if Missing<br/>or Mark for Review"]
    end
    
    subgraph "Hierarchy Handling"
        PARENT["Find Parent Category"]
        CHILD["Find or Create Child"]
    end
    
    PARSE --> LOOKUP
    LOOKUP --> PARENT
    PARENT --> CHILD
    LOOKUP --> CREATE
    
    style LOOKUP fill:#fff4e1
```

The category delimiter (default `:`) is configurable via `Model_Infotable.CATEG_DELIMITER`.

**Sources:**
- [src/import_export/univcsvdialog.cpp:2827-2874]()
- [src/import_export/qif_import_gui.cpp:1435-1493]()

### Custom Field Validation

Custom fields defined in `Model_CustomField` are validated based on their type:

| Field Type | Validation |
|------------|------------|
| `String` | No validation |
| `Integer` | Parse as integer |
| `Decimal` | Parse as double |
| `Boolean` | Convert to TRUE/FALSE |
| `Date` | Parse as ISO date |
| `Time` | Parse as ISO time |
| `SingleChoice` | Match against PROPERTIES list |
| `MultiChoice` | Match all against PROPERTIES list |

Invalid custom field data generates a log message but doesn't block import.

**Sources:**
- [src/import_export/univcsvdialog.cpp:2876-2944]()

---

## Encoding Support

Both CSV/XML and QIF import support multiple text encodings via `g_encoding` map:

| Encoding | wxConvAuto Type | Typical Use |
|----------|----------------|-------------|
| UTF-8 | `wxConvUTF8` | Default, international |
| UTF-16 | `wxConvUTF16` | Windows Unicode |
| ISO-8859-1 | `wxConvISO8859_1` | Western European |
| Windows-1252 | `wxCSConv("windows-1252")` | Windows Western |
| System Default | `wxConvAuto()` | Auto-detection |

The encoding selector populates from this map, and the selected encoding is used when opening the file for reading.

**Sources:**
- [src/import_export/univcsvdialog.cpp:394-399]()
- [src/import_export/qif_import_gui.cpp:149-159]()
- [src/import_export/qif_import_gui.cpp:440-442]()

---

## Configuration Storage

Import/export settings are persisted in two locations:

### Preset Settings

Stored in `Model_Setting` with JSON format:

```cpp
// Key format: CSV_SETTINGS_%d or XML_SETTINGS_%d
// Example: CSV_SETTINGS_1, CSV_SETTINGS_2, ...

// Preset links to accounts stored in Model_Infotable
// Key: CSV_ACCOUNT_PRESETS or XML_ACCOUNT_PRESETS
// Value: {"123": "CSV_SETTINGS_1", "456": "CSV_SETTINGS_2"}
```

**Sources:**
- [src/import_export/univcsvdialog.cpp:223-246]()

### Recent Files

Recent QIF import files are stored as an array string in `Model_Setting`:

```cpp
// Key: RECENT_QIF_FILES
// Value: wxArrayString serialized
```

**Sources:**
- [src/import_export/qif_import_gui.cpp:131-132]()

### Global Settings

| Setting | Location | Key | Purpose |
|---------|----------|-----|---------|
| CSV Delimiter | `Model_Infotable` | `DELIMITER` | Default delimiter character |
| Category Delimiter | `Model_Infotable` | `CATEG_DELIMITER` | Separator for subcategories |

**Sources:**
- [src/import_export/univcsvdialog.cpp:614-616]()
- [src/import_export/qif_import_gui.cpp:438]()

---

## Transaction Creation Pipeline

The final step of import is creating database records:

```mermaid
sequenceDiagram
    participant Import as Import Dialog
    participant Holder as tran_holder/QIF map
    participant Validator
    participant Cache as Model_Checking::Cache
    participant DB as Model_Checking::save()
    participant Split as Model_Splittransaction
    participant Tag as Model_Taglink
    
    Import->>Holder: Parse and populate
    Import->>Validator: validateData()
    Validator->>Cache: Create Cache object
    Cache->>DB: save()
    DB-->>Cache: Return TRANSID
    
    alt Has Split Transactions
        Cache->>Split: Create split entries
        Split->>Tag: Link split tags
    end
    
    alt Has Tags
        Cache->>Tag: Create tag links
    end
    
    DB-->>Import: Success/Failure
```

**Sources:**
- [src/import_export/univcsvdialog.cpp:2181-2443]()
- [src/import_export/qif_import_gui.cpp:861-1221]()

---

