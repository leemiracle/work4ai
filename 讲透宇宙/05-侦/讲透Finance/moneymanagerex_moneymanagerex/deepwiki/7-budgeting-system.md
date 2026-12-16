<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 7 Budgeting System · fetched 2026-11-12 -->

# Budgeting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/assetspanel.cpp](src/assetspanel.cpp)
- [src/assetspanel.h](src/assetspanel.h)
- [src/billsdepositspanel.cpp](src/billsdepositspanel.cpp)
- [src/billsdepositspanel.h](src/billsdepositspanel.h)
- [src/budgetingpanel.cpp](src/budgetingpanel.cpp)
- [src/budgetingpanel.h](src/budgetingpanel.h)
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



The Budgeting System provides functionality for planning and tracking income and expense budgets across different time periods. Users can create budget entries for categories, set estimated amounts with various repetition frequencies (monthly, yearly, etc.), and compare budgeted amounts against actual transaction data.

For information about viewing budget performance reports, see [Reporting System](#8). For transaction filtering by budget categories, see [Advanced Transaction Filtering](#4.5).

---

## Purpose and Architecture

The budgeting system allows users to:
- Define budget targets for income and expense categories
- Organize budgets by year (calendar or financial year)
- Set different frequencies (monthly, weekly, yearly, etc.) for budget entries
- Track actual spending vs. estimated amounts
- View budget performance summaries and reports

**Sources:** [src/budgetingpanel.cpp:1-50](), [src/budgetingpanel.h:1-50]()

---

## Data Model

```mermaid
graph TB
    BudgetYear["Model_Budgetyear<br/>BUDGETYEAR_V1"]
    Budget["Model_Budget<br/>BUDGET_V1"]
    Category["Model_Category<br/>CATEGORY_V1"]
    Checking["Model_Checking<br/>CHECKINGACCOUNT_V1"]
    Split["Model_Budgetsplittransaction<br/>BUDGETSPLITTRANSACTIONS_V1"]
    
    BudgetYear -->|"BUDGETYEARID"| Budget
    Budget -->|"CATEGID"| Category
    Budget -->|"SUBCATEGID"| Category
    Category -->|"PARENTID"| Category
    
    Checking -->|"CATEGID"| Category
    Checking -->|"Split via"| Split
    Split -->|"CATEGID"| Category
    
    Budget -.->|"Estimated"| Panel["mmBudgetingPanel"]
    Checking -.->|"Actual"| Panel
    Panel -->|"Calculates"| Totals["budgetTotals_<br/>Map: CATEGID -> estimated, actual"]
    Panel -->|"Displays"| ListCtrl["budgetingListCtrl"]
```

**Data Model Components:**

| Model | Table | Key Fields | Purpose |
|-------|-------|------------|---------|
| `Model_Budgetyear` | `BUDGETYEAR_V1` | `BUDGETYEARID`, `BUDGETYEARNAME` | Budget year periods: "2024" (yearly) or "2024-01" (monthly) |
| `Model_Budget` | `BUDGET_V1` | `BUDGETENTRYID`, `BUDGETYEARID`, `CATEGID`, `SUBCATEGID`, `PERIOD`, `AMOUNT`, `NOTES` | Budget entries with frequency and estimated amount |
| `Model_Category` | `CATEGORY_V1` | `CATEGID`, `CATEGNAME`, `PARENTID` | Hierarchical income/expense categories |
| `Model_Checking` | `CHECKINGACCOUNT_V1` | `TRANSID`, `CATEGID`, `TRANSAMOUNT`, `TRANSDATE` | Actual transaction data for comparison |
| `Model_Budgetsplittransaction` | `BUDGETSPLITTRANSACTIONS_V1` | `SPLITTRANSID`, `TRANSID`, `CATEGID`, `SPLITTRANSAMOUNT` | Split transaction category allocations |

**Budget Year Types:**

- **Yearly budgets**: `BUDGETYEARNAME` format = "YYYY" (e.g., "2024")
- **Monthly budgets**: `BUDGETYEARNAME` format = "YYYY-MM" (e.g., "2024-01")
- Determined by `budgetYearStr.length() > 5` check [src/budgetingpanel.cpp:370]()

**Sources:** [src/budgetingpanel.cpp:22-31](), [src/budgetingpanel.cpp:342](), [src/budgetingpanel.cpp:370-376]()

---

## Budget Panel UI Architecture

```mermaid
graph TB
    Frame["mmGUIFrame"]
    
    Frame -->|"createBudgetingPage()"| BudgetPanel["mmBudgetingPanel<br/>Main budget panel"]
    
    BudgetPanel -->|"Contains"| Header["Header Panel<br/>- Year selector<br/>- View filter dropdown<br/>- Summary stats"]
    BudgetPanel -->|"Contains"| ListCtrl["budgetingListCtrl<br/>Virtual list control"]
    BudgetPanel -->|"Contains"| Footer["Footer Panel<br/>- New/Edit/Delete buttons<br/>- Summary totals"]
    
    ListCtrl -->|"Displays"| BudgetData["Budget Entry Data<br/>- Category<br/>- Frequency<br/>- Estimated/Actual amounts"]
    
    Header -->|"Filter changes"| Refresh["refreshList()"]
    Footer -->|"Button actions"| Dialogs["mmBudgetEntryDialog<br/>Entry creation/editing"]
    Dialogs -->|"Save"| Model["Model_Budget::save()"]
    Model -->|"Trigger"| Refresh
```

**UI Components:**

| Component | Class | Purpose |
|-----------|-------|---------|
| Budget Panel | `mmBudgetingPanel` | Main container panel inheriting from `wxPanel` |
| List Control | `budgetingListCtrl` | Displays budget entries in a virtual list |
| Budget Entry Dialog | `mmBudgetEntryDialog` | Modal dialog for creating/editing individual budget entries |

**Sources:** [src/budgetingpanel.cpp:76-235](), [src/budgetingpanel.h:31-80](), [src/mmframe.cpp:34-35]()

---

## Budget Entry Management

### Budget Entry Structure

Budget entries are stored in `Model_Budget` with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `BUDGETENTRYID` | int64 | Primary key |
| `BUDGETYEARID` | int64 | Foreign key to `BUDGETYEAR_V1` |
| `CATEGID` | int64 | Foreign key to `CATEGORY_V1` |
| `SUBCATEGID` | int64 | Foreign key to subcategory (optional) |
| `PERIOD` | enum | Frequency: NONE(0), WEEKLY(1), FORTNIGHTLY(2), MONTHLY(3), BIMONTHLY(4), QUARTERLY(5), HALFYEARLY(6), YEARLY(7), FOURMONTHLY(8), FOURWEEKLY(9), DAILY(10), CONTINUOUS(11), MONTHLYLASTDAY(12), MONTHLYLASTBUSINESSDAY(13) |
| `AMOUNT` | double | Estimated amount for the period |
| `NOTES` | text | Optional description |

**Sources:** [src/model/Model_Budget.h:1-100](), [src/budgetingpanel.h:24]()

### Budget Entry Dialog

Budget entries are created and edited through `mmBudgetEntryDialog`:

```mermaid
graph TB
    ListCtrl["budgetingListCtrl"]
    
    ListCtrl -->|"Double-click or<br/>Activate item"| OnActivated["OnListItemActivated()"]
    
    OnActivated --> GetCategory["Extract CATEGID from<br/>budget_[item].first or<br/>budget_[item].second"]
    
    GetCategory --> CreateDialog["mmBudgetEntryDialog<br/>- Pass budgetYearID_<br/>- Pass CATEGID<br/>- Pass monthlyBudget_ flag"]
    
    CreateDialog --> ShowDialog["ShowModal()"]
    
    ShowDialog --> UserInput["User enters:<br/>- Category selection<br/>- Amount<br/>- Period/Frequency<br/>- Notes"]
    
    UserInput --> Validate{Validation}
    
    Validate -->|"Invalid"| Error["Show error message"]
    Validate -->|"Valid"| Save["Model_Budget::save()"]
    
    Save --> Refresh["initVirtualListControl()"]
    Refresh --> UpdateUI["Refresh list display<br/>Recalculate totals"]
```

**Key Implementation Details:**

- Dialog accepts `budgetYearID`, category ID, and edit flag as parameters
- For new entries, category must be selected from tree
- For editing, existing budget entry is loaded from `Model_Budget`
- Period selection dropdown populated from `Model_Budget::PERIOD_ID` enum
- Amount field validated to ensure numeric input
- Monthly budgets show different period options than yearly budgets

**Sources:** [src/budgetingpanel.cpp:62-64](), [src/budgetentrydialog.cpp:1-100]()

---

## Budget Views and Filtering

The budget panel supports multiple view modes to filter displayed entries:

| View Mode | Constant | Description |
|-----------|----------|-------------|
| View All | `VIEW_ALL` | Shows all budget entries |
| View Planned | `VIEW_PLANNED` | Shows entries with estimated amounts > 0 |
| View Non-Zero | `VIEW_NON_ZERO` | Shows entries with estimated or actual amounts ≠ 0 |
| View Income | `VIEW_INCOME` | Shows only income category budgets |
| View Expense | `VIEW_EXPENSE` | Shows only expense category budgets |
| View Summary | `VIEW_SUMM` | Shows category summary view |

```mermaid
graph TB
    Dropdown["View Filter Dropdown<br/>wxChoice control"]
    
    Dropdown -->|"Selection change"| Handler["OnViewPopupSelected()"]
    
    Handler -->|"Set current_view_"| ViewType{View Type}
    
    ViewType -->|"VIEW_ALL"| FilterAll["Include all entries"]
    ViewType -->|"VIEW_PLANNED"| FilterPlanned["Filter: estimated > 0"]
    ViewType -->|"VIEW_NON_ZERO"| FilterNonZero["Filter: estimated ≠ 0<br/>OR actual ≠ 0"]
    ViewType -->|"VIEW_INCOME"| FilterIncome["Filter: category type = Income"]
    ViewType -->|"VIEW_EXPENSE"| FilterExpense["Filter: category type = Expense"]
    ViewType -->|"VIEW_SUMM"| FilterSummary["Group by category"]
    
    FilterAll --> Refresh["refreshList()"]
    FilterPlanned --> Refresh
    FilterNonZero --> Refresh
    FilterIncome --> Refresh
    FilterExpense --> Refresh
    FilterSummary --> Refresh
    
    Refresh --> Display["Update list display"]
```

**Sources:** [src/budgetingpanel.cpp:49-55](), [src/budgetingpanel.cpp:333-370]()

---

## Budget Calculation Logic

### Estimated Amount Calculation

Budget estimated amounts are calculated by `mmBudgetingPanel::getEstimate()` based on the budget period and whether it's a monthly or yearly budget:

```mermaid
graph TB
    Entry["Budget Entry<br/>AMOUNT + PERIOD"]
    
    Entry --> BudgetType{Budget Type?}
    
    BudgetType -->|"Monthly Budget"| Monthly["Return AMOUNT<br/>(no multiplication)"]
    BudgetType -->|"Yearly Budget"| Yearly["Calculate based on PERIOD"]
    
    Yearly --> PeriodCalc{PERIOD enum}
    
    PeriodCalc -->|"NONE"| None["Amount × 1"]
    PeriodCalc -->|"WEEKLY"| Weekly["Amount × 52"]
    PeriodCalc -->|"FORTNIGHTLY"| Fortnight["Amount × 26"]
    PeriodCalc -->|"MONTHLY"| MonthlyP["Amount × 12"]
    PeriodCalc -->|"BIMONTHLY"| BiMonth["Amount × 6"]
    PeriodCalc -->|"QUARTERLY"| Quarter["Amount × 4"]
    PeriodCalc -->|"HALFYEARLY"| Half["Amount × 2"]
    PeriodCalc -->|"YEARLY"| YearlyP["Amount × 1"]
    PeriodCalc -->|"FOURMONTHLY"| FourMonth["Amount × 3"]
    PeriodCalc -->|"FOURWEEKLY"| FourWeek["Amount × 13"]
    PeriodCalc -->|"DAILY"| Daily["Amount × 365"]
    
    None --> EstTotal["Estimated Total"]
    Weekly --> EstTotal
    Fortnight --> EstTotal
    MonthlyP --> EstTotal
    BiMonth --> EstTotal
    Quarter --> EstTotal
    Half --> EstTotal
    YearlyP --> EstTotal
    FourMonth --> EstTotal
    FourWeek --> EstTotal
    Daily --> EstTotal
    Monthly --> EstTotal
```

**Key Implementation Details:**

- The `getEstimate()` function checks `monthlyBudget_` flag to determine calculation method
- For monthly budgets, the amount is used directly without multiplication
- For yearly budgets, `Model_Budget::getEstimate()` performs period-based annualization
- Period types are defined in `Model_Budget::PERIOD_ID` enum

**Sources:** [src/budgetingpanel.cpp:529-543](), [src/reports/budget.h:1-50]()

### Actual Amount Retrieval

Actual amounts are calculated from transaction data within the budget year period:

```mermaid
graph TB
    Init["initVirtualListControl()"]
    
    Init --> DateRange["Determine Date Range<br/>- Start: Jan 1 or Financial Year start<br/>- End: Dec 31 or Financial Year end<br/>- Apply budget offset (Option)"]
    
    DateRange --> GetStats["Model_Category::getCategoryStats()<br/>Query all transactions in range"]
    
    GetStats --> ProcessTrans["Process Transactions<br/>- Group by CATEGID<br/>- Sum TRANSAMOUNT<br/>- Handle split transactions"]
    
    ProcessTrans --> Transfer{Include Transfers?}
    
    Transfer -->|"Yes (Option enabled)"| IncTransfer["Include transfer amounts<br/>in category totals"]
    Transfer -->|"No (Default)"| SkipTransfer["Exclude transfers<br/>from totals"]
    
    IncTransfer --> StoreStats["Store in categoryStats_<br/>Map: CATEGID -> amounts"]
    SkipTransfer --> StoreStats
    
    StoreStats --> BuildTree["Build Category Tree<br/>- Root categories<br/>- Subcategories<br/>- Calculate parent totals"]
```

**Transaction Query Details:**

1. **Date Range Calculation** [src/budgetingpanel.cpp:360-384]():
   - Yearly budgets: Full year (Jan 1 - Dec 31 or FY start/end)
   - Monthly budgets: Single month via `SetBudgetMonth()`
   - Budget offset applied via `Option::instance().addBudgetDateOffset()`

2. **Category Statistics** [src/budgetingpanel.cpp:387-391]():
   - Calls `Model_Category::instance().getCategoryStats()`
   - Passes date range, ignore future transactions flag
   - Optionally includes transfer transactions based on settings
   - Returns map of category ID to transaction amounts

3. **Split Transaction Handling** [src/budgetingpanel.cpp:342]():
   - `Model_Budgetsplittransaction` entries are retrieved
   - Split amounts are included when matching categories
   - Passed to filter dialog via `transFilterDlg_->mmIsRecordMatches()`

**Sources:** [src/budgetingpanel.cpp:337-527](), [src/budgetingpanel.cpp:360-391]()

---

## Budget Year Management

### Budget Year Navigation

```mermaid
graph TB
    Frame["mmGUIFrame"]
    
    Frame -->|"DoUpdateBudgetNavigation()"| NavUpdate["Update Navigation Tree"]
    
    NavUpdate -->|"Query"| Years["Model_Budgetyear::all()"]
    Years -->|"For each year"| Create["Create tree item"]
    
    Create -->|"Store metadata"| ItemData["mmTreeItemData<br/>- Type: HELP_BUDGET<br/>- ID: BUDGETYEARID<br/>- Name: Year name"]
    
    ItemData -->|"User clicks"| Select["OnSelChanged()"]
    Select -->|"Extract ID"| Load["createBudgetingPage(budgetYearID)"]
    
    Load -->|"Load budget data"| Display["Display budget panel"]
```

**Budget Year Creation:**

Users can create new budget years through the Budget Setup Dialog, accessed via:
- Menu: `Tools > Budget Setup Manager`
- Menu ID: `MENU_BUDGETSETUPDIALOG`

**Sources:** [src/mmframe.cpp:874-912](), [src/mmframe.cpp:2733-2738]()

---

## Budget Display Columns

The `budgetingListCtrl` displays the following columns:

| Column ID | Header | Format | Description |
|-----------|--------|--------|-------------|
| `LIST_ID_ICON` | Icon | Center | Budget status icon (RECONCILED, VOID, FOLLOWUP) |
| `LIST_ID_CATEGORY` | Category | Left | Full category path with indentation for subcategories |
| `LIST_ID_FREQUENCY` | Frequency | Left | Repetition period (Monthly, Yearly, Weekly, etc.) |
| `LIST_ID_AMOUNT` | Amount | Right | Per-period budgeted amount |
| `LIST_ID_ESTIMATED` | Estimated | Right | Calculated estimated total for budget period |
| `LIST_ID_ACTUAL` | Actual | Right | Actual transaction total for period |
| `LIST_ID_NOTES` | Notes | Left | Optional notes/description |

**Virtual List Implementation:**

```mermaid
graph LR
    ListCtrl["budgetingListCtrl<br/>wxLC_VIRTUAL | wxLC_REPORT"]
    
    ListCtrl -->|"SetItemCount()"| Count["budget_.size()"]
    
    ListCtrl -->|"Render row"| GetText["OnGetItemText(item, col)"]
    GetText --> Panel["mmBudgetingPanel::getItem(item, col_id)"]
    
    ListCtrl -->|"Get attributes"| GetAttr["OnGetItemAttr(item)"]
    GetAttr --> CheckTotal{Is total row?}
    CheckTotal -->|"Yes (CATEGID < 0)"| TotalAttr["attr3_<br/>Total row style"]
    CheckTotal -->|"No"| RegularAttr["attr1_/attr2_<br/>Alternating row colors"]
    
    ListCtrl -->|"Get icon"| GetImage["OnGetItemImage(item)"]
    GetImage --> CheckStatus{Budget status}
    CheckStatus -->|"Estimated = Actual"| IconRec["ICON_RECONCILLED"]
    CheckStatus -->|"No budget"| IconVoid["ICON_VOID"]
    CheckStatus -->|"Needs attention"| IconFollow["ICON_FOLLOWUP"]
```

**Display Logic Details:**

- **Category indentation**: Categories are indented based on `displayDetails_[categid].first` level [src/budgetingpanel.cpp:569]()
- **Total rows**: Indicated by `budget_[item].first < 0`, display category totals with special formatting [src/budgetingpanel.cpp:559-674]()
- **Estimated amounts**: Retrieved via `getEstimate(categoryID)` [src/budgetingpanel.cpp:529-543]()
- **Actual amounts**: Looked up from `budgetTotals_[categoryID].second` [src/budgetingpanel.cpp:609-632]()

**Sources:** [src/budgetingpanel.cpp:66-74](), [src/budgetingpanel.cpp:277-291](), [src/budgetingpanel.cpp:558-674]()

---

## Budget Options and Settings

The application provides several budget-related settings accessible through the View menu:

| Option | Menu Constant | Setting | Description |
|--------|--------------|---------|-------------|
| Budget Financial Years | `MENU_VIEW_BUDGET_FINANCIAL_YEARS` | N/A | Toggle between calendar year and financial year display |
| Budget Transfer Total | `MENU_VIEW_BUDGET_TRANSFER_TOTAL` | N/A | Include/exclude transfer transactions in totals |
| Budget Category Summary | `MENU_VIEW_BUDGET_CATEGORY_SUMMARY` | N/A | Toggle summary vs. detailed category view |

**Sources:** [src/mmframe.cpp:153-155](), [src/mmframe.cpp:721-724]()

---

## Integration with Navigation Tree

The budgeting system integrates into the main application navigation tree:

```mermaid
graph TB
    Root["Navigation Root"]
    
    Root -->|"Budget Section"| BudgetNode["'Budget Planner'<br/>Icon: CALENDAR_PNG"]
    
    BudgetNode -->|"Data"| BudgetData["mmTreeItemData<br/>Type: HELP_BUDGET<br/>Text: 'Budget Setup'"]
    
    BudgetNode -->|"Children"| Year1["Budget Year 1"]
    BudgetNode -->|"Children"| Year2["Budget Year 2"]
    BudgetNode -->|"Children"| YearN["Budget Year N"]
    
    Year1 -->|"Click"| LoadPanel1["createBudgetingPage(yearID_1)"]
    Year2 -->|"Click"| LoadPanel2["createBudgetingPage(yearID_2)"]
    YearN -->|"Click"| LoadPanelN["createBudgetingPage(yearID_N)"]
```

**Navigation Tree Creation:**

Located in `mmGUIFrame::DoRecreateNavTreeControl()`:
1. Create "Budget Planner" parent node [src/mmframe.cpp:875-885]()
2. Call `DoUpdateBudgetNavigation()` to populate child years [src/mmframe.cpp:886]()
3. Each year becomes a clickable child item

**Sources:** [src/mmframe.cpp:875-912](), [src/mmframe.cpp:2733-2738]()

---

## Summary Display

The budget panel displays comprehensive summary statistics in the header panel:

```mermaid
graph TB
    Panel["mmBudgetingPanel"]
    
    Panel --> Header["Header Panel<br/>ID_PANEL_REPORTS_HEADER_PANEL"]
    
    Header --> Title["budgetReportHeading_<br/>Budget year title"]
    Header --> Filter["m_bitmapTransFilter<br/>View filter button"]
    Header --> Summary["wxFlexGridSizer<br/>Income/Expense grid"]
    
    Summary --> Income["Income Row<br/>- income_estimated_<br/>- income_actual_<br/>- income_diff_"]
    Summary --> Expense["Expense Row<br/>- expenses_estimated_<br/>- expenses_actual_<br/>- expenses_diff_"]
    
    Panel -->|"Calculate"| Loop["Iterate budget_<br/>For each category"]
    Loop -->|"Sum income"| IncomeCalc["estIncome += estimated<br/>actIncome += actual"]
    Loop -->|"Sum expenses"| ExpenseCalc["estExpenses += estimated<br/>actExpenses += actual"]
    
    IncomeCalc --> UpdateIncome["Update income_* labels"]
    ExpenseCalc --> UpdateExpense["Update expenses_* labels"]
```

**Summary Calculation Process:**

1. **Initialize totals** [src/budgetingpanel.cpp:345-348]():
   ```
   estIncome = 0.0
   estExpenses = 0.0
   actIncome = 0.0
   actExpenses = 0.0
   ```

2. **Iterate categories** [src/budgetingpanel.cpp:394-448]():
   - For each root category and subcategory
   - Calculate estimated amount via `getEstimate(categoryID)`
   - Retrieve actual amount from `categoryStats_[categoryID][0]`
   - Add to income total if positive, expense total if negative

3. **Display format** [src/budgetingpanel.cpp:508-526]():
   - Income: `Model_Currency::toCurrency(estIncome)`, `actIncome`, `actIncome - estIncome`
   - Expenses: Displayed as positive values with `estExpenses < 0.0 ? -estExpenses : estExpenses`
   - Difference: `estExpenses - actExpenses` (shows over/under budget)

**Header Title Format:**

- **Yearly budget**: `"Budget Planner for Year: 2024"` or `"Budget Planner for Financial Year: 2024 - 2025"`
- **Monthly budget**: `"Budget Planner for Month: 2024-01 (January)"`
- **With offset**: `"... Start Date of: YYYY-MM-DD"` if `Option::instance().getBudgetDaysOffset() != 0`

**Sources:** [src/budgetingpanel.cpp:163-198](), [src/budgetingpanel.cpp:200-262](), [src/budgetingpanel.cpp:337-527]()

---

## Related Subsystems

The budgeting system interacts with:

- **[Category System](#5.1)** - Budget entries reference income/expense categories
- **[Transaction Management](#4)** - Actual amounts come from transaction data
- **[Reporting System](#8)** - Budget performance reports compare estimated vs. actual
- **[Date Range System](#4.5)** - Budget years define date ranges for calculations

**Sources:** [src/budgetingpanel.cpp:22-31]()

---

