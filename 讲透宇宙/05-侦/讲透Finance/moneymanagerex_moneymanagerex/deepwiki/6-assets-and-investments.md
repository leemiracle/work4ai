<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 6 Assets and Investments · fetched 2026-11-12 -->

# Assets and Investments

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



## Purpose and Scope

This page documents the Assets and Investments subsystem in MoneyManagerEx, which provides functionality for tracking fixed assets and stock portfolios. The system includes two primary components:

1. **Stock Portfolio Management** - Tracking stock holdings, share transactions, price history, and gain/loss calculations
2. **Asset Management** - Tracking fixed assets such as property, vehicles, and other valuables with appreciation/depreciation

For information about regular transaction management, see [Transaction Management](#4). For scheduled transactions and bills, see [Scheduled Transactions](#4.3).

---

## Architecture Overview

The Assets and Investments subsystem consists of two parallel UI hierarchies with shared transaction linking mechanisms.

```mermaid
graph TB
    subgraph "UI Layer - Stock Portfolio"
        SPANEL["mmStocksPanel<br/>(stockspanel.cpp)"]
        SLIST["StocksListCtrl<br/>(stocks_list.cpp)"]
        SDIALOG["mmStockDialog<br/>(stockdialog.cpp)"]
        STRANS["ShareTransactionDialog<br/>(sharetransactiondialog.cpp)"]
    end
    
    subgraph "UI Layer - Assets"
        APANEL["mmAssetsPanel<br/>(assetspanel.cpp)"]
        ALIST["mmAssetsListCtrl<br/>(assetspanel.cpp)"]
        ADIALOG["mmAssetDialog<br/>(assetdialog.cpp)"]
    end
    
    subgraph "Data Model Layer"
        MSTOCK["Model_Stock<br/>Stock positions"]
        MHIST["Model_StockHistory<br/>Price history"]
        MASSET["Model_Asset<br/>Fixed assets"]
        MLINK["Model_Translink<br/>Transaction links"]
        MSHARE["Model_Shareinfo<br/>Share transaction details"]
        MCHECK["Model_Checking<br/>Transaction records"]
    end
    
    subgraph "Database Tables"
        DBSTOCK[("STOCK_V1")]
        DBHIST[("STOCKHISTORY_V1")]
        DBASSET[("ASSETS_V1")]
        DBLINK[("TRANSLINK_V1")]
        DBSHARE[("SHAREINFO_V1")]
        DBCHECK[("CHECKINGACCOUNT_V1")]
    end
    
    SPANEL --> SLIST
    SLIST --> SDIALOG
    SLIST --> STRANS
    
    APANEL --> ALIST
    ALIST --> ADIALOG
    
    SLIST --> MSTOCK
    STRANS --> MSHARE
    STRANS --> MLINK
    
    ALIST --> MASSET
    ADIALOG --> MLINK
    
    MSTOCK --> DBSTOCK
    MHIST --> DBHIST
    MASSET --> DBASSET
    MLINK --> DBLINK
    MSHARE --> DBSHARE
    MLINK --> MCHECK
    
    MSTOCK -.price updates.-> MHIST
    MLINK -.links.-> MSTOCK
    MLINK -.links.-> MASSET
```

**Sources:** [src/stockspanel.h:1-110](), [src/assetspanel.h:1-174](), [src/model/Model_Stock.h:1-106](), [src/model/Model_Translink.h:1-109]()

---

## Stock Portfolio Management

### mmStocksPanel - Stock Portfolio UI

`mmStocksPanel` is the main panel for displaying and managing stock investments within an investment account.

**Key Responsibilities:**
- Display list of stock positions for a specific investment account
- Show portfolio summary (total value, cash balance, market value, invested value, gain/loss)
- Provide filtering options (All stocks vs Non-Zero Shares)
- Handle stock price refresh from online sources
- Manage stock transactions and view transaction history

**Class Definition:**

| Component | Type | Purpose |
|-----------|------|---------|
| `m_account_id` | `int64` | Current investment account ID (-1 for overview) |
| `m_currency` | `Model_Currency::Data*` | Currency for the account |
| `m_lc` | `StocksListCtrl*` | Virtual list control displaying stocks |
| `header_text_` | `wxStaticText*` | Panel title with account name |
| `header_total_` | `wxStaticText*` | Summary statistics display |
| `refresh_button_` | `wxBitmapButton*` | Online quote refresh button |
| `m_choiceFilter` | `wxChoice*` | Filter dropdown (All/Non-Zero) |

```mermaid
graph LR
    subgraph "mmStocksPanel Lifecycle"
        INIT["Create(parent)<br/>stockspanel.cpp:58-82"]
        CONTROLS["CreateControls()<br/>stockspanel.cpp:88-199"]
        DISPLAY["DisplayAccountDetails(accountID)<br/>stockspanel.cpp:679-692"]
        REFRESH["RefreshList()<br/>stockspanel.cpp:694-700"]
    end
    
    INIT --> CONTROLS
    CONTROLS --> DISPLAY
    DISPLAY --> REFRESH
    
    REFRESH -.updates.-> LC["StocksListCtrl<br/>initVirtualListControl()"]
    REFRESH -.updates.-> HEADER["updateHeader()<br/>Calculate balances"]
```

**Header Display Calculation:**

The panel displays comprehensive portfolio statistics:

```
Total: [Market Value + Cash Balance]
Cash Balance: [Account cash balance]
Market Value: [Sum of current value of all positions]
Invested: [Sum of purchase value of all positions]
Gain: [Market Value - Invested Value] (Gain % or Loss %)
```

**Sources:** [src/stockspanel.cpp:47-706](), [src/stockspanel.h:33-109]()

### StocksListCtrl - Virtual List Display

`StocksListCtrl` implements a virtual list control for efficient display of stock positions.

**Column Layout:**

| Column ID | Header | Format | Content |
|-----------|--------|--------|---------|
| `LIST_ID_ICON` | Icon | Left | Gain/Loss indicator |
| `LIST_ID_ID` | ID | Left | Stock ID |
| `LIST_ID_DATE` | *Date | Left | Purchase date |
| `LIST_ID_NAME` | Company Name | Left | Stock name |
| `LIST_ID_SYMBOL` | Symbol | Left | Stock symbol |
| `LIST_ID_NUMBER` | Share Total | Right | Number of shares (0-4 decimals) |
| `LIST_ID_PRICE` | Avg Share Price | Right | Average purchase price |
| `LIST_ID_VALUE` | Total Cost | Right | Total investment value |
| `LIST_ID_REAL_GAIN_LOSS` | Realized Gain/Loss | Right | From sold shares |
| `LIST_ID_GAIN_LOSS` | Unrealized Gain/Loss | Right | Current position gain/loss |
| `LIST_ID_CURRENT` | Curr. Share Price | Right | Current share price |
| `LIST_ID_CURRVALUE` | Curr. Total Value | Right | Current total value |
| `LIST_ID_PRICEDATE` | Price Date | Left | Last price update date |
| `LIST_ID_COMMISSION` | Commission | Right | Total commission paid |
| `LIST_ID_NOTES` | Notes | Left | Stock notes |

**Icon Display Logic:**

```mermaid
graph TD
    ITEM["OnGetItemImage(item)"]
    CALC["GetGainLoss(item)"]
    CHECK{Value?}
    
    ITEM --> CALC
    CALC --> CHECK
    CHECK -->|"> 0"| GAIN["ICON_GAIN<br/>(green profit icon)"]
    CHECK -->|"< 0"| LOSS["ICON_LOSS<br/>(red loss icon)"]
    CHECK -->|"= 0"| NONE["No icon"]
```

**Sources:** [src/stocks_list.cpp:83-521](), [src/stocks_list.h:32-117]()

### Stock Dialog - Position Management

The stock dialog (`mmStockDialog`) manages individual stock positions, including:

- Stock symbol and company name
- Initial purchase date, number of shares, and purchase price
- Commission paid
- Current share price
- Account assignment (investment account)
- Notes and attachments

**Sources:** Referenced in [src/stocks_list.cpp:290-296]()

### Share Transaction Dialog - Trade Management

`ShareTransactionDialog` handles individual stock trades (buy, sell, dividend, etc.). Each share transaction creates:

1. A transaction in `Model_Checking` (the checking account system)
2. A link record in `Model_Translink` connecting the transaction to the stock
3. Share details in `Model_Shareinfo` (share number, price, commission, lot)

```mermaid
graph TB
    DIALOG["ShareTransactionDialog<br/>User enters trade details"]
    
    subgraph "Transaction Creation"
        CHECKING["Model_Checking::Data<br/>Transaction record"]
        SHAREINFO["Model_Shareinfo::Data<br/>Share details"]
        TRANSLINK["Model_Translink::Data<br/>Link record"]
    end
    
    STOCK["Model_Stock::Data<br/>Stock position<br/>Updated totals"]
    
    DIALOG --> CHECKING
    DIALOG --> SHAREINFO
    DIALOG --> TRANSLINK
    
    TRANSLINK --> CHECKING
    TRANSLINK --> STOCK
    SHAREINFO --> CHECKING
    
    STOCK -.recalculates.-> AVG["Average purchase price"]
    STOCK -.recalculates.-> SHARES["Total shares owned"]
    STOCK -.recalculates.-> VALUE["Total investment value"]
```

**Share Transaction Fields:**

| Field | Model | Purpose |
|-------|-------|---------|
| `TRANSDATE` | `Model_Checking` | Transaction date |
| `TRANSCODE` | `Model_Checking` | Trade type (Buy/Sell/Dividend) |
| `TRANSAMOUNT` | `Model_Checking` | Total transaction amount |
| `SHARENUMBER` | `Model_Shareinfo` | Number of shares (positive=buy, negative=sell) |
| `SHAREPRICE` | `Model_Shareinfo` | Price per share |
| `SHARECOMMISSION` | `Model_Shareinfo` | Commission paid |
| `SHARELOT` | `Model_Shareinfo` | Lot identifier |
| `CHECKINGACCOUNTID` | `Model_Translink` | Transaction ID |
| `LINKRECORDID` | `Model_Translink` | Stock ID |
| `LINKTYPE` | `Model_Translink` | "Stock" |

**Sources:** [src/stockspanel.cpp:201-212](), [src/stockspanel.cpp:221-257]()

### View Stock Transactions

The panel provides transaction viewing functionality that displays all trades for a selected stock:

**Transaction Display Components:**

```mermaid
graph LR
    PANEL["mmStocksPanel::ViewStockTransactions()"]
    DIALOG["wxDialog<br/>Transaction list window"]
    LISTCTRL["wxListCtrl<br/>Transaction display"]
    
    PANEL --> INIT["InitStockTxnListCtrl()<br/>stockspanel.cpp:260-274"]
    PANEL --> LOAD["LoadStockTransactions()<br/>stockspanel.cpp:277-307"]
    PANEL --> BIND["BindListEvents()<br/>stockspanel.cpp:325-358"]
    
    INIT --> LISTCTRL
    LOAD --> LISTCTRL
    BIND --> LISTCTRL
    
    LISTCTRL --> DIALOG
```

**Transaction List Columns:**
- Date, Lot, Shares, Trade Type, Price, Commission, Total

**Sources:** [src/stockspanel.cpp:221-382]()

### Online Quote Refresh

The system supports automatic price updates from Yahoo Finance.

**Refresh Process:**

```mermaid
graph TB
    BTN["Refresh Button Click"]
    START["onlineQuoteRefresh()<br/>stockspanel.cpp:498-572"]
    
    COLLECT["Collect all stock symbols<br/>with current prices"]
    YAHOO["get_yahoo_prices()<br/>Yahoo Finance API"]
    
    UPDATE["Update each stock:<br/>- CURRENTPRICE<br/>- Model_StockHistory record"]
    
    REFRESH["RefreshList()<br/>Update UI display"]
    
    BTN --> START
    START --> COLLECT
    COLLECT --> YAHOO
    YAHOO --> UPDATE
    UPDATE --> REFRESH
    
    UPDATE --> HIST["Model_StockHistory::addUpdate()<br/>Save price history"]
    UPDATE --> STOCK["Model_Stock::save()<br/>Update current price"]
```

**LED Status Indicators:**
- Yellow: Connecting...
- Green: Success
- Red: Error

**Sources:** [src/stockspanel.cpp:475-572]()

---

## Asset Management

### mmAssetsPanel - Asset UI

`mmAssetsPanel` manages fixed assets like property, vehicles, household objects, art, jewelry, and other valuables.

**Key Features:**
- Display all assets or filter by asset type
- Track initial value and current value
- Support for appreciation/depreciation rates
- Link assets to dedicated checking accounts
- Add asset transactions (value changes)

**Asset Type Icons:**

| Type | Icon | Enum Value |
|------|------|------------|
| Property | ICON_PROPERTY | 0 |
| Car | ICON_CAR | 1 |
| Household Object | ICON_HOUSEHOLD_OBJ | 2 |
| Art | ICON_ART | 3 |
| Jewellery | ICON_JEWELLERY | 4 |
| Cash | ICON_CASH | 5 |
| Other | ICON_OTHER | 6 |

**Panel Structure:**

```mermaid
graph TB
    PANEL["mmAssetsPanel"]
    FILTER["Type Filter Button<br/>All/Property/Car/etc."]
    HEADER["Header Display<br/>Total & Initial Value"]
    LIST["mmAssetsListCtrl<br/>Virtual list"]
    BUTTONS["Action Buttons<br/>New/Edit/Delete/Add Trans/View Trans"]
    SEARCH["Search Control<br/>Wildcard search"]
    
    PANEL --> FILTER
    PANEL --> HEADER
    PANEL --> LIST
    PANEL --> BUTTONS
    PANEL --> SEARCH
```

**Sources:** [src/assetspanel.cpp:358-706](), [src/assetspanel.h:96-174]()

### mmAssetsListCtrl - Asset Display

The asset list control displays assets with the following columns:

| Column | Content |
|--------|---------|
| Icon | Asset type icon |
| ID | Asset ID |
| Name | Asset name (editable inline) |
| Date | Start date |
| Type | Asset type (translated) |
| Initial Value | Original value |
| Current Value | Current value (with appreciation/depreciation) |
| Notes | Asset notes |

**Inline Editing:**

The Name column supports inline editing via `OnEndLabelEdit()`:

```mermaid
graph LR
    USER["User edits name<br/>in list"]
    EVENT["OnEndLabelEdit()<br/>assetspanel.cpp:337-344"]
    UPDATE["Update Model_Asset::ASSETNAME"]
    SAVE["Model_Asset::save()"]
    REFRESH["RefreshItems()"]
    
    USER --> EVENT
    EVENT --> UPDATE
    UPDATE --> SAVE
    SAVE --> REFRESH
```

**Sources:** [src/assetspanel.cpp:31-344](), [src/assetspanel.h:28-94]()

### Asset Dialog - Asset Management

The asset dialog manages individual asset properties:

**Core Fields:**
- Asset name
- Start date
- Asset type (dropdown)
- Initial value
- Value change type (None, Appreciate, Depreciate)
- Value change rate (percentage per year)
- Current value (calculated or manual)
- Notes

**Value Change Calculation:**

Assets can have three value change modes:
1. **None** - Value remains constant
2. **Appreciate** - Value increases by rate per year
3. **Depreciate** - Value decreases by rate per year

**Sources:** Referenced in [src/assetspanel.cpp:172-178](), [src/assetspanel.cpp:648-669]()

### Asset Transactions

Assets can have associated transactions that modify their value:

```mermaid
graph TB
    ASSET["Model_Asset::Data<br/>Asset record"]
    TRANS["Asset Transaction<br/>Value change event"]
    CHECKING["Model_Checking::Data<br/>Transaction record"]
    LINK["Model_Translink::Data<br/>Links asset to transaction"]
    
    ASSET --> TRANS
    TRANS --> CHECKING
    TRANS --> LINK
    LINK --> ASSET
    LINK --> CHECKING
```

**Transaction Operations:**

| Operation | Handler | File Location |
|-----------|---------|---------------|
| Add Transaction | `OnAddAssetTrans()` | [src/assetspanel.cpp:247-252]() |
| View Transactions | `OnViewAssetTrans()` | [src/assetspanel.cpp:254-259]() |
| Go to Asset Account | `OnGotoAssetAccount()` | [src/assetspanel.cpp:261-266]() |

**Sources:** [src/assetspanel.cpp:247-266]()

### Asset Filtering

The panel supports filtering by asset type:

```mermaid
graph TB
    BUTTON["Filter Button Click<br/>OnMouseLeftDown()"]
    MENU["wxMenu with options:<br/>All, Property, Car, etc."]
    SELECT["OnViewPopupSelected()<br/>assetspanel.cpp:708-734"]
    UPDATE["Set m_filter_type"]
    REFRESH["initVirtualListControl()<br/>Filter assets"]
    DISPLAY["Display filtered list"]
    
    BUTTON --> MENU
    MENU --> SELECT
    SELECT --> UPDATE
    UPDATE --> REFRESH
    REFRESH --> DISPLAY
```

**Filter Logic:**

```cpp
if (m_filter_type == Model_Asset::TYPE_ID(-1))  // ALL
    m_assets = Model_Asset::instance().all();
else
    m_assets = Model_Asset::instance().find(
        Model_Asset::ASSETTYPE(m_filter_type)
    );
```

**Sources:** [src/assetspanel.cpp:557-586](), [src/assetspanel.cpp:693-734]()

---

## Data Models

### Model_Stock - Stock Position

`Model_Stock` represents individual stock positions within investment accounts.

**Database Table:** `STOCK_V1`

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `STOCKID` | int64 | Primary key |
| `HELDAT` | int64 | Investment account ID |
| `STOCKNAME` | wxString | Company name |
| `SYMBOL` | wxString | Stock symbol |
| `NUMSHARES` | double | Total shares owned |
| `PURCHASEPRICE` | double | Average purchase price per share |
| `VALUE` | double | Total investment value (cost basis) |
| `CURRENTPRICE` | double | Current share price |
| `COMMISSION` | double | Total commission paid |
| `PURCHASEDATE` | wxString | Initial purchase date (ISO format) |
| `NOTES` | wxString | Notes |

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `InvestmentValue()` | Original cost basis | `VALUE` field |
| `CurrentValue()` | Current market value | `NUMSHARES * CURRENTPRICE` |
| `RealGainLoss()` | Realized gain/loss from sales | Calculated from share transactions |
| `UnrealGainLoss()` | Unrealized gain/loss | `CurrentValue() - InvestmentValue()` |
| `UpdatePosition()` | Recalculate position from transactions | Updates `NUMSHARES`, `PURCHASEPRICE`, `VALUE` |

**Sources:** [src/model/Model_Stock.cpp:1-332](), [src/model/Model_Stock.h:27-106]()

### Model_StockHistory - Price History

`Model_StockHistory` maintains historical price data for stocks.

**Database Table:** `STOCKHISTORY_V1`

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `HISTID` | int64 | Primary key |
| `SYMBOL` | wxString | Stock symbol |
| `DATE` | wxString | Price date (ISO format) |
| `VALUE` | double | Share price |
| `UPDTYPE` | int | Update type (ONLINE=1, MANUAL=2) |

**Update Types:**

```cpp
enum UPDTYPE {
    ONLINE = 1,  // From online quote refresh
    MANUAL = 2   // Manually entered
};
```

**Key Method - addUpdate():**

```mermaid
graph TB
    CALL["addUpdate(symbol, date, price, type)"]
    GET["Get existing history record"]
    CHECK{Exists?}
    CREATE["Create new record"]
    UPDATE["Update existing record"]
    
    SAVE["Save to database"]
    FUTURE["Check if date is latest"]
    STOCK["Update Model_Stock::CURRENTPRICE"]
    
    CALL --> GET
    GET --> CHECK
    CHECK -->|No| CREATE
    CHECK -->|Yes| UPDATE
    CREATE --> SAVE
    UPDATE --> SAVE
    SAVE --> FUTURE
    FUTURE -->|Latest date| STOCK
```

**Sources:** [src/model/Model_StockHistory.cpp:1-89](), [src/model/Model_StockHistory.h:25-62]()

### Model_Asset - Fixed Asset

`Model_Asset` represents fixed assets with appreciation/depreciation tracking.

**Database Table:** `ASSETS_V1`

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `ASSETID` | int64 | Primary key |
| `ASSETNAME` | wxString | Asset name (also used for ACCOUNTNAME link) |
| `ASSETTYPE` | wxString | Asset type (Property, Car, etc.) |
| `STARTDATE` | wxString | Start date (ISO format) |
| `VALUE` | double | Initial value |
| `VALUECHANGE` | wxString | Change type (None, Appreciate, Depreciate) |
| `VALUECHANGERATE` | double | Rate of change (% per year) |
| `NOTES` | wxString | Notes |

**Value Change Types:**

```cpp
enum CHANGE_ID {
    CHANGE_ID_NONE = 0,
    CHANGE_ID_APPRECIATE = 1,
    CHANGE_ID_DEPRECIATE = 2
};
```

**Value Calculation:**

The `Model_Asset::value()` method returns a pair:
- `.first` = Initial value
- `.second` = Current value (calculated based on change rate)

**Sources:** Referenced in [src/assetspanel.cpp:556-586](), [src/assetspanel.h:19-20]()

### Model_Translink - Transaction Linking

`Model_Translink` links checking account transactions to stocks or assets.

**Database Table:** `TRANSLINK_V1`

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `TRANSLINKID` | int64 | Primary key |
| `CHECKINGACCOUNTID` | int64 | Transaction ID in CHECKINGACCOUNT_V1 |
| `LINKTYPE` | wxString | "Stock" or "Asset" |
| `LINKRECORDID` | int64 | Stock ID or Asset ID |
| `LINKTYPE2` | int64 | Transaction type (AS_INCOME_EXPENSE, AS_TRANSFER) |

**Checking Types:**

```cpp
enum CHECKING_TYPE {
    AS_INCOME_EXPENSE = 32701,  // Affects accounting
    AS_TRANSFER = 32702         // Transfer (ignores accounting)
};
```

**Key Methods:**

```mermaid
graph TB
    subgraph "Create Links"
        STOCK["SetStockTranslink(stock_id, checking_id)"]
        ASSET["SetAssetTranslink(asset_id, checking_id)"]
    end
    
    subgraph "Query Links"
        LIST["TranslinkList&lt;T&gt;(link_id)<br/>Get all transactions"]
        RECORD["TranslinkRecord(checking_id)<br/>Get single link"]
        SYMBOL["TranslinkListBySymbol(symbol)<br/>For stock symbol"]
    end
    
    subgraph "Remove Links"
        REMOVE["RemoveTransLinkRecords&lt;T&gt;(entry_id)"]
        ENTRY["RemoveTranslinkEntry(checking_id)"]
    end
```

**Template Methods:**

The model uses template methods for type-safe stock vs. asset operations:

```cpp
template <typename T>
static Model_Translink::Data_Set TranslinkList(const int64 link_id);

// Specialized for:
// - TranslinkList<Model_Stock>(stock_id)
// - TranslinkList<Model_Asset>(asset_id)
```

**Sources:** [src/model/Model_Translink.h:29-109]()

### Model_Shareinfo - Share Details

`Model_Shareinfo` stores detailed information about individual share transactions.

**Database Table:** `SHAREINFO_V1`

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `SHAREINFOID` | int64 | Primary key |
| `CHECKINGACCOUNTID` | int64 | Links to transaction |
| `SHARENUMBER` | double | Number of shares (positive=buy, negative=sell) |
| `SHAREPRICE` | double | Price per share |
| `SHARECOMMISSION` | double | Commission paid |
| `SHARELOT` | wxString | Lot identifier for tax tracking |

**Key Method - ShareEntry():**

```cpp
static Model_Shareinfo::Data* ShareEntry(int64 transid);
// Returns share details for a transaction
```

**Sources:** Referenced in [src/stockspanel.cpp:299-322]()

---

## Gain/Loss Calculations

The system calculates two types of gain/loss for stocks:

### Realized Gain/Loss

**Definition:** Gain or loss from shares that have been sold.

**Calculation Process:**

```mermaid
graph TB
    START["RealGainLoss(stock, to_base_curr)"]
    
    TRANS["Get all share transactions<br/>via Model_Translink"]
    SORT["Sort by TRANSDATE<br/>(chronological)"]
    
    LOOP["For each transaction"]
    CHECK{Share number}
    
    BUY[">0: Buy<br/>Add to total shares<br/>Add to cost basis"]
    SELL["<0: Sell<br/>Calculate gain/loss<br/>Reduce shares & cost"]
    
    AVG["Update average<br/>share price"]
    
    RESULT["Return total<br/>realized gain/loss"]
    
    START --> TRANS
    TRANS --> SORT
    SORT --> LOOP
    LOOP --> CHECK
    CHECK --> BUY
    CHECK --> SELL
    BUY --> AVG
    SELL --> AVG
    AVG --> LOOP
    LOOP --> RESULT
```

**Formula for Sell Transaction:**
```
realized_gain_loss += -share_number * (sell_price - avg_purchase_price) - commission
```

**Sources:** [src/model/Model_Stock.cpp:213-257]()

### Unrealized Gain/Loss

**Definition:** Gain or loss on shares currently held (not yet sold).

**Simple Calculation (no transactions):**
```
unrealized_gain_loss = (current_price * num_shares) - total_cost_basis
```

**With Transactions:**

The calculation accounts for the actual average purchase price from all buy transactions, excluding sold shares.

**Currency Conversion:**

Both calculations support optional conversion to base currency using historical exchange rates from transaction dates via `Model_CurrencyHistory::getDayRate()`.

**Sources:** [src/model/Model_Stock.cpp:269-330](), [src/stocks_list.cpp:218-236]()

---

## Daily Balance Calculation

The system calculates stock portfolio value at any historical date.

```mermaid
graph TB
    START["getDailyBalanceAt(account, date)"]
    
    STOCKS["Get all stocks<br/>for account"]
    
    LOOP["For each stock"]
    
    PRICE["Get price at date:<br/>1. Exact match in history<br/>2. Previous date<br/>3. Next date<br/>4. Purchase price"]
    
    SHARES["Calculate shares owned:<br/>Sum transactions up to date"]
    
    VALUE["value = shares * price"]
    
    SUM["Sum all stock values"]
    
    START --> STOCKS
    STOCKS --> LOOP
    LOOP --> PRICE
    PRICE --> SHARES
    SHARES --> VALUE
    VALUE --> LOOP
    LOOP --> SUM
```

**Price Selection Logic:**

1. Look for exact date match in stock history
2. If not found, use most recent price before the date
3. If no previous price, use purchase price (if date >= purchase date)
4. Interpolate between previous and next dates

**Sources:** [src/model/Model_Stock.cpp:128-211]()

---

## Position Update Algorithm

When share transactions are added/modified, the system recalculates the stock position.

**Model_Stock::UpdatePosition() Flow:**

```mermaid
graph TB
    START["UpdatePosition(stock_entry)"]
    
    TRANS["Get all share transactions<br/>Model_Translink::TranslinkList()"]
    SORT["Sort by TRANSDATE"]
    
    INIT["Initialize:<br/>total_shares = 0<br/>total_value = 0<br/>total_commission = 0"]
    
    LOOP["For each transaction"]
    SHARE["Get Model_Shareinfo::Data"]
    
    ADD["total_shares += SHARENUMBER<br/>total_value += (shares * price)<br/>total_commission += commission"]
    
    UPDATE["stock_entry.NUMSHARES = total_shares<br/>stock_entry.VALUE = total_value<br/>stock_entry.COMMISSION = total_commission"]
    
    AVGPRICE["stock_entry.PURCHASEPRICE =<br/>total_value / total_shares"]
    
    SAVE["Save stock_entry"]
    
    START --> TRANS
    TRANS --> SORT
    SORT --> INIT
    INIT --> LOOP
    LOOP --> SHARE
    SHARE --> ADD
    ADD --> LOOP
    LOOP --> UPDATE
    UPDATE --> AVGPRICE
    AVGPRICE --> SAVE
```

**Sources:** Referenced in [src/model/Model_Stock.h:99]()

---

## Transaction Display in Lists

### Stock Transaction List View

The stock panel provides a modal dialog displaying all transactions for a stock:

**Display Columns:**
- Date
- Lot (lot identifier)
- Shares (formatted with 0-4 decimal precision)
- Trade Type (Buy/Sell/Dividend)
- Price (share price)
- Commission
- Total (shares * price + commission)

**Row Selection and Editing:**

```mermaid
graph LR
    USER["User double-clicks row"]
    EVENT["wxEVT_LIST_ITEM_ACTIVATED"]
    GET["Get Model_Checking record"]
    LINK["Get Model_Translink record"]
    DIALOG["ShareTransactionDialog(link, txn)"]
    EDIT["User edits transaction"]
    UPDATE["FillListRow()<br/>Update display"]
    SORT["SortItems()<br/>Re-sort by date"]
    
    USER --> EVENT
    EVENT --> GET
    GET --> LINK
    LINK --> DIALOG
    DIALOG --> EDIT
    EDIT --> UPDATE
    UPDATE --> SORT
```

**Keyboard Shortcuts:**
- `Ctrl+C`: Copy selected rows to clipboard
- `Ctrl+A`: Select all rows

**Sources:** [src/stockspanel.cpp:221-382]()

### Asset Transaction List View

Similar to stocks, assets can display their transaction history:

**Implementation:**
- `InitAssetTxnListCtrl()` - Create list control
- `LoadAssetTransactions()` - Load transactions via Model_Translink
- `FillAssetListRow()` - Populate row data
- `BindAssetListEvents()` - Handle user interactions

**Sources:** Referenced in [src/assetspanel.h:127-132]()

---

## Integration with Navigation System

Both panels integrate with the main application frame's navigation tree:

**Stock Portfolio Navigation:**
```
Navigation Tree
└─ Stock Portfolios Overview (account_id = -1)
   ├─ Investment Account 1
   ├─ Investment Account 2
   └─ ...
```

**Asset Navigation:**
```
Navigation Tree
└─ Assets (single node, all assets)
```

**Panel Selection:**

When a user clicks on a stock portfolio node:
1. `mmGUIFrame` creates or displays `mmStocksPanel`
2. Calls `DisplayAccountDetails(accountID)`
3. Panel loads stocks for that account
4. Updates header with account-specific totals

**Sources:** [src/stockspanel.cpp:679-692](), [src/stockspanel.cpp:384-393]()

---

## Common UI Patterns

### Panel Base Class Integration

Both `mmStocksPanel` and `mmAssetsPanel` inherit from `mmPanelBase`:

**Common Features:**
- `BuildPage()` - Generate HTML representation for printing/export
- `windowsFreezeThaw()` - Optimize UI updates
- `Model_Usage::pageview()` - Track usage statistics

**Virtual List Control Pattern:**

All list controls inherit from `mmListCtrl` ([src/mmpanelbase.h:52-161]()):

**Common Methods:**
- `OnGetItemText()` - Virtual method for text content
- `OnGetItemImage()` - Virtual method for row icons
- `OnGetItemAttr()` - Virtual method for row styling (alternating colors)
- `createColumns()` - Initialize column layout from `LIST_INFO`
- `savePreferences()` / `loadPreferences()` - Persist column widths and sort order

**Sources:** [src/mmpanelbase.cpp:1-1153](), [src/mmpanelbase.h:52-282]()

### Button State Management

Both panels disable/enable buttons based on selection:

```cpp
void enableEditDeleteButtons(bool enable) {
    wxButton* bE = FindWindow(wxID_EDIT);
    wxButton* bD = FindWindow(wxID_DELETE);
    wxButton* bA = FindWindow(wxID_ADD);  // Add transaction
    
    if (bE) bE->Enable(enable);
    if (bD) bD->Enable(enable);
    if (bA) bA->Enable(enable);
}
```

**Enable Logic:**
- Enabled when item selected and account view (not overview)
- Disabled when no selection or in overview mode

**Sources:** [src/stockspanel.cpp:647-669](), [src/assetspanel.cpp:672-691]()

---

## Summary

The Assets and Investments subsystem provides comprehensive tracking of:

1. **Stock Portfolios** - Multiple investment accounts with detailed position tracking, transaction history, online price updates, and realized/unrealized gain/loss calculations
2. **Fixed Assets** - Property, vehicles, and valuables with appreciation/depreciation modeling and transaction linking

**Key Architectural Elements:**
- Parallel UI hierarchies (Stock/Asset panels and list controls)
- Shared transaction linking mechanism via `Model_Translink`
- Virtual list controls for efficient large dataset display
- Comprehensive historical tracking (price history, transaction history, daily balances)
- Support for multiple currencies with historical rate conversion

**Database Integration:**
- `STOCK_V1`, `STOCKHISTORY_V1` for stock data
- `ASSETS_V1` for asset data  
- `TRANSLINK_V1` for transaction-to-investment links
- `SHAREINFO_V1` for share transaction details
- `CHECKINGACCOUNT_V1` for transaction records

---

