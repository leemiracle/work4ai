<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Inventory and Spot Prices · fetched 2026-11-12 -->

# Inventory and Spot Prices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/futures/futures_foreign.py](akshare/futures/futures_foreign.py)
- [akshare/futures/futures_index_ccidx.py](akshare/futures/futures_index_ccidx.py)
- [akshare/futures/futures_inventory_99.py](akshare/futures/futures_inventory_99.py)
- [akshare/option/option_comm_qihuo.py](akshare/option/option_comm_qihuo.py)
- [akshare/research/research_risk_rv.py](akshare/research/research_risk_rv.py)
- [akshare/spot/spot_sge.py](akshare/spot/spot_sge.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)
- [docs/data/spot/spot.md](docs/data/spot/spot.md)

</details>



## Purpose and Scope

This document covers AKShare's interfaces for retrieving commodity futures **inventory levels**, **spot-futures basis data**, **commodity price indices**, **precious metal spot quotations**, and **foreign futures market data**. These modules provide foundational metrics for analyzing physical supply-demand tightness, cross-market arbitrage opportunities, and macro commodity trends.

- **Inventory Levels**: Historical storage quantities from sources like 99 Futures Network (`akshare/futures/futures_inventory_99.py`) [akshare/futures/futures_inventory_99.py:5-7]().
- **Spot Prices and Basis**: Price differentials between physical spot markets (such as Business Agency / 生意社 and Shanghai Gold Exchange) and futures contracts (`akshare/futures/futures_basis.py`, `akshare/spot/spot_sge.py`) [akshare/futures/futures_basis.py:5-6](), [akshare/spot/spot_sge.py:5-9]().
- **Commodity Indices**: Broad benchmark indices like the China Commodity Index (`akshare/futures/futures_index_ccidx.py`) [akshare/futures/futures_index_ccidx.py:5-6]().
- **Foreign Futures Quotes**: Global commodities daily historical bars and contract specifications (`akshare/futures/futures_foreign.py`) [akshare/futures/futures_foreign.py:5-6]().

## System Architecture

### Data Retrieval and Processing Flow

```mermaid
graph TD
    subgraph ExternalDataSources["External Data Sources"]
        S1["99qh.com & fx168api.com"]
        S2["100ppi.com Business Agency"]
        S3["ccidx.com CCIDX"]
        S4["sge.com.cn SGE"]
        S5["finance.sina.com.cn Sina Futures"]
    end
    
    subgraph CodeEntitySpace["AKShare Implementation Space"]
        direction TB
        L1["futures_inventory_99()<br/>akshare/futures/futures_inventory_99.py"]
        L2["futures_spot_price()<br/>akshare/futures/futures_basis.py"]
        L3["futures_index_ccidx()<br/>akshare/futures/futures_index_ccidx.py"]
        L4["spot_hist_sge()<br/>akshare/spot/spot_sge.py"]
        L5["futures_foreign_hist()<br/>akshare/futures/futures_foreign.py"]
    end

    S1 --> L1
    S2 --> L2
    S3 --> L3
    S4 --> L4
    S5 --> L5
    
    subgraph StandardizedOutputs["Standardized Pandas DataFrames"]
        O1["Inventory DataFrame<br/>日期, 收盘价, 库存"]
        O2["Basis DataFrame<br/>sp, near_basis, dom_basis"]
        O3["Index DataFrame<br/>日期, 收盘点位, 涨跌幅"]
        O4["Spot/Foreign DataFrame<br/>OHLCV & Fixing Prices"]
    end
    
    L1 --> O1
    L2 --> O2
    L3 --> O3
    L4 --> O4
    L5 --> O4
```

Sources: [akshare/futures/futures_inventory_99.py:25-123](), [akshare/futures/futures_basis.py:31-142](), [akshare/futures/futures_index_ccidx.py:14-50](), [akshare/spot/spot_sge.py:50-160](), [akshare/futures/futures_foreign.py:20-58]()

### Entity Mapping: Interface to Source

```mermaid
graph LR
    subgraph AKShareInterface["AKShare Public API"]
        IF1["ak.futures_inventory_99"]
        IF2["ak.futures_spot_price"]
        IF3["ak.futures_index_ccidx"]
        IF4["ak.spot_hist_sge"]
        IF5["ak.futures_foreign_hist"]
    end

    subgraph ImplementationFile["Code Module"]
        FL1["futures_inventory_99.py"]
        FL2["futures_basis.py"]
        FL3["futures_index_ccidx.py"]
        FL4["spot_sge.py"]
        FL5["futures_foreign_foreign.py"]
    end

    subgraph DataTarget["Upstream Target"]
        DT1["99qh Commodity Inventory"]
        DT2["100ppi Basis & Spot"]
        DT3["CCIDX Commodity Index"]
        DT4["Shanghai Gold Exchange"]
        DT5["Sina Global Futures"]
    end

    IF1 --- FL1 --> DT1
    IF2 --- FL2 --> DT2
    IF3 --- FL3 --> DT3
    IF4 --- FL4 --> DT4
    IF5 --- FL5 --> DT5
```

Sources: [akshare/futures/futures_inventory_99.py:76](), [akshare/futures/futures_basis.py:79](), [akshare/futures/futures_index_ccidx.py:14](), [akshare/spot/spot_sge.py:109](), [akshare/futures/futures_foreign.py:20]()

## Inventory Data

### 99 Futures Network Inventory

The `futures_inventory_99` function retrieves historical commodity inventory quantities along with matching futures closing prices from the 99 Futures Network backend [akshare/futures/futures_inventory_99.py:76-84]().

- **Token Handshake (`_get_99_pcc`)**: Prior to data fetching, the module requests `https://centerapi.fx168api.com/app/common/v.js` to extract the dynamic `_pcc` token from response headers. Omitting this token results in a `412` HTTP status [akshare/futures/futures_inventory_99.py:25-47]().
- **Symbol Mapping (`__get_99_symbol_map`)**: Caches product metadata retrieved from `https://www.99qh.com/data/stockIn` via `__NEXT_DATA__` JSON parsing [akshare/futures/futures_inventory_99.py:50-73]().
- **API Request**: Calls `https://centerapi.fx168api.com/app/qh/api/stock/trend` passing the resolved `productId` and headers [akshare/futures/futures_inventory_99.py:95-113]().
- **Output Schema**: Returns a `pandas.DataFrame` containing columns `日期` (Date), `收盘价` (Close Price), and `库存` (Inventory) [akshare/futures/futures_inventory_99.py:117-122]().

Sources: [akshare/futures/futures_inventory_99.py:25-123]()

## Spot Prices and Basis

### Business Agency (生意社) Basis Data

AKShare collects physical spot prices and computes the basis (现期差), defined as `Spot Price - Futures Settlement Price`, via `akshare/futures/futures_basis.py` [akshare/futures/futures_basis.py:5-6]().

- **Single Day Spot & Basis (`futures_spot_price`)**: Scrapes daily tables from `https://www.100ppi.com/sf/` [akshare/futures/futures_basis.py:79-110](). It verifies trade date validity against the trading calendar [akshare/futures/futures_basis.py:106]().
- **Historical Period Basis (`futures_spot_price_daily`)**: Iterates through a date range, sequentially calling `futures_spot_price` and concatenating daily records [akshare/futures/futures_basis.py:31-76]().

**Output Parameters (`futures_spot_price`)**:
| Column | Type | Description |
| :--- | :--- | :--- |
| `var` | `string` | Commodity code/name |
| `sp` | `float` | Physical spot price |
| `near_symbol` | `string` | Near-month contract code |
| `near_price` | `float` | Near-month settlement price |
| `dom_symbol` | `string` | Dominant contract code |
| `dom_price` | `float` | Dominant contract settlement price |
| `near_basis` | `float` | Spot price minus near-month price |
| `dom_basis` | `float` | Spot price minus dominant price |
| `near_basis_rate` | `float` | Near-month basis percentage rate |
| `dom_basis_rate` | `float` | Dominant basis percentage rate |
| `date` | `string` | Date (`YYYYMMDD`) |

Sources: [akshare/futures/futures_basis.py:31-170]()

### Shanghai Gold Exchange (SGE) Spot Prices

Precious metals physical spot data is retrieved from SGE endpoints in `akshare/spot/spot_sge.py` [akshare/spot/spot_sge.py:5-9]().

- **Historical OHLC (`spot_hist_sge`)**: Posts to `https://www.sge.com.cn/graph/Dailyhq` with `instid` payload to fetch spot historical bars [akshare/spot/spot_sge.py:109-160]().
- **Real-time Quotations (`spot_quotations_sge`)**: Queries `https://www.sge.com.cn/graph/quotations` [akshare/spot/spot_sge.py:50-86]().
- **Gold & Silver Benchmarks (`spot_golden_benchmark_sge`, `spot_silver_benchmark_sge`)**: Retrieves morning (`zp`) and evening (`wp`) fixing benchmarks [akshare/spot/spot_sge.py:163-200]().

Sources: [akshare/spot/spot_sge.py:50-200]()

## Commodity Price Indices

### China Commodity Index (CCIDX)

The China Commodity Index module (`akshare/futures/futures_index_ccidx.py`) tracks macro commodity performance [akshare/futures/futures_index_ccidx.py:5-6]().

- **Function**: `futures_index_ccidx(symbol: str = "中证商品期货指数")` [akshare/futures/futures_index_ccidx.py:14]()
- **Supported Symbols**: `"中证商品期货指数"` (`100001.CCI`) and `"中证商品期货价格指数"` (`000001.CCI`) [akshare/futures/futures_index_ccidx.py:23-26]().
- **Data Source**: Fetches JSON data from `http://www.ccidx.com/CCI-ZZZS/index/getDateLine` [akshare/futures/futures_index_ccidx.py:27-30]().
- **Output Columns**: `日期`, `指数代码`, `收盘点位`, `结算点位`, `涨跌`, `涨跌幅` [akshare/futures/futures_index_ccidx.py:32-41]().

Sources: [akshare/futures/futures_index_ccidx.py:14-50]()

## Foreign Futures Quotes

Global commodity futures data is accessed via `akshare/futures/futures_foreign.py` [akshare/futures/futures_foreign.py:5-6]().

- **Daily Historical Bars (`futures_foreign_hist`)**: Queries Sina's global futures JSONP endpoint `https://stock2.finance.sina.com.cn/futures/api/jsonp.php` [akshare/futures/futures_foreign.py:20-42]().
- **Contract Specifications (`futures_foreign_detail`)**: Parses contract detail HTML tables from `https://finance.sina.com.cn/futures/quotes/{symbol}.shtml` using `pd.read_html` with GBK encoding [akshare/futures/futures_foreign.py:45-58]().

Sources: [akshare/futures/futures_foreign.py:20-58]()

---

