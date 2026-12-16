<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Warehouse Receipts · fetched 2026-11-12 -->

# Warehouse Receipts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_comm_qihuo.py](akshare/futures/futures_comm_qihuo.py)
- [akshare/futures/futures_receipt.py](akshare/futures/futures_receipt.py)
- [akshare/futures/futures_to_spot.py](akshare/futures/futures_to_spot.py)
- [akshare/futures/futures_warehouse_receipt.py](akshare/futures/futures_warehouse_receipt.py)
- [akshare/index/index_yw.py](akshare/index/index_yw.py)
- [akshare/stock/issue/stock_finance_sina.py](akshare/stock/issue/stock_finance_sina.py)
- [akshare/stock/quote/stock_us_sina.py](akshare/stock/quote/stock_us_sina.py)
- [akshare/stock/quote/stock_zh_kcb_sina.py](akshare/stock/quote/stock_zh_kcb_sina.py)

</details>



## Purpose and Scope

This page documents the retrieval and processing of inventory and warehouse receipt data (`仓单日报`) from Chinese futures exchange warehouses. Warehouse receipts represent registered physical commodities stored in approved delivery warehouses, serving as a critical indicator for physical delivery supply, contract expiration pressure, and regional supply-demand balances.

Related sections: [Daily Bar Data](#3.2.1), [Position Rankings and Member Data](#3.2.3), [Contract Specifications and Trading Rules](#3.2.4).

**Sources:** [akshare/futures/futures_warehouse_receipt.py:1-14]()

---

## Warehouse Receipt Fundamentals

Warehouse receipts (`注册仓单`) are legal certificates issued by exchange-approved warehouses representing registered physical commodities. Exchanges publish daily reports containing:

- **Inventory Levels**: Total registered warehouse receipts and daily quantities by commodity variety and warehouse location.
- **Daily Changes (`增减`)**: Net daily inflows or outflows of registered inventory.
- **Regional Distribution**: Breakdown across designated delivery warehouses and locations (仓库/分库).

This data is essential for analyzing physical supply availability, tracking delivery pressures around contract expiration months, and monitoring seasonal accumulation or depletion cycles in industrial and agricultural commodities.

**Sources:** [akshare/futures/futures_receipt.py:1-10]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Exchanges"
        DCE["DCE<br/>get_dce_receipt()<br/>futures_warehouse_receipt_dce()"]
        SHFE["SHFE<br/>__futures_shfe_warehouse_receipt_html()<br/>get_shfe_receipt_1/2()"]
        CZCE["CZCE<br/>futures_warehouse_receipt_czce()"]
        GFEX["GFEX<br/>get_gfex_receipt()"]
    end

    subgraph "HTTP Layer"
        HTTP["akshare.utils.http<br/>http.get() / http.post()"]
    end

    subgraph "Data Parsing Pipeline"
        BS4["BeautifulSoup HTML Parser"]
        PD["pandas.read_excel() / pd.DataFrame"]
        JSON["r.json() Processing"]
    end

    subgraph "Output"
        DF["Standardized pandas.DataFrame"]
    end

    DCE --> HTTP
    SHFE --> HTTP
    CZCE --> HTTP
    GFEX --> HTTP

    HTTP --> BS4
    HTTP --> PD
    HTTP --> JSON

    BS4 --> DF
    PD --> DF
    JSON --> DF
```

**Diagram: Warehouse Receipt Retrieval Flow**

The system coordinates requests across multiple futures exchanges using centralized HTTP utilities and dedicated parsing pipelines based on the underlying response format (HTML, JSON, or Excel).

**Sources:** [akshare/futures/futures_warehouse_receipt.py:16-192](), [akshare/futures/futures_receipt.py:15-215]()

---

## Exchange-Specific Implementations

### Zhengzhou Commodity Exchange (CZCE)

CZCE warehouse receipt data is retrieved via Excel or binary spreadsheet files depending on the transaction date.

- **Function**: `futures_warehouse_receipt_czce(date)`
- **Location**: [akshare/futures/futures_warehouse_receipt.py:26-59]()
- **URL Pattern**: Uses `.xlsx` for dates after `20251101`, and `.xls` for earlier dates:
  `http://www.czce.com.cn/cn/DFSStaticFiles/Future/{date[:4]}/{date}/FutureDataWhsheet.xlsx` [akshare/futures/futures_warehouse_receipt.py:36-39]()
- **Implementation**: Downloads the spreadsheet via `http.get()`, parses it with `pd.read_excel(BytesIO(r.content))`, extracts commodity sections using regex pattern matching on column headers, and returns a dictionary mapping commodity codes to DataFrames [akshare/futures/futures_warehouse_receipt.py:44-59]().

**Sources:** [akshare/futures/futures_warehouse_receipt.py:26-59]()

### Dalian Commodity Exchange (DCE)

DCE provides warehouse receipt data via a JSON POST endpoint.

- **Function**: `futures_warehouse_receipt_dce(date)` [akshare/futures/futures_warehouse_receipt.py:62-109]()
- **URL**: `http://www.dce.com.cn/dcereport/publicweb/dailystat/wbillWeeklyQuotes` [akshare/futures/futures_warehouse_receipt.py:72]()
- **Payload**: `{"tradeDate": date, "varietyId": "all"}` [akshare/futures/futures_warehouse_receipt.py:73-76]()
- **Anti-Scraping & Error Handling**: Checks for status code `412` (Rsu /瑞数 anti-crawler protection challenge page) and raises an `APIError` if triggered [akshare/futures/futures_warehouse_receipt.py:78-83]().
- **Data Standardization**: Renames raw entity keys into standardized columns: `品种代码`, `品种名称`, `仓库/分库`, `可选提货地点/分库-数量`, `昨日仓单量（手）`, `今日仓单量（手）`, `增减（手）` [akshare/futures/futures_warehouse_receipt.py:86-108]().

**Sources:** [akshare/futures/futures_warehouse_receipt.py:62-109]()

### Shanghai Futures Exchange (SHFE)

SHFE warehouse receipt extraction handles HTML-based layout structures and dynamic table schemas.

- **Function**: `__futures_shfe_warehouse_receipt_html(date, headers)` [akshare/futures/futures_warehouse_receipt.py:112-192]()
- **URL Pattern**: `https://www.shfe.com.cn/data/tradedata/future/stockdata/dailystock_{date}/ZH/all.html` [akshare/futures/futures_warehouse_receipt.py:127]()
- **Parsing Logic**: Utilizes `BeautifulSoup` to locate data tables, maps table headers using `column_map`, handles HTML `rowspan` and `colspan` attributes to reconstruct merged cells, and categorizes row status (`ROWSTATUS` as `"0"` for warehouses, `"1"` for subtotals, `"2"` for totals) [akshare/futures/futures_warehouse_receipt.py:131-192]().

**Sources:** [akshare/futures/futures_warehouse_receipt.py:112-192]()

---

## Historical Data Integration

```mermaid
graph TD
    subgraph "Dispatcher"
        GET_RECEIPT["get_receipt() / get_dce_receipt() / get_shfe_receipt_2()"]
    end

    subgraph "Legacy Handlers"
        SHFE_1["get_shfe_receipt_1()<br/>HTML format (2008-2014)"]
        SHFE_2["get_shfe_receipt_2()<br/>JSON format (2014-present)"]
    end

    subgraph "Mappings"
        CHINESE_TO_ENGLISH["chinese_to_english()<br/>symbol_var.py"]
    end

    GET_RECEIPT --> SHFE_1
    GET_RECEIPT --> SHFE_2
    SHFE_1 --> CHINESE_TO_ENGLISH
    SHFE_2 --> CHINESE_TO_ENGLISH
```

**Diagram: Historical Data Dispatch and Mapping Architecture**

Historical warehouse receipt functions (`get_shfe_receipt_1`, `get_shfe_receipt_2`) manage format transitions across exchange updates, integrating `chinese_to_english()` to normalize variety keys into standard ticker symbols.

**Sources:** [akshare/futures/futures_receipt.py:37-215](), [akshare/futures/symbol_var.py:48-345]()

---

