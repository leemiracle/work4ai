<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Contract Specifications and Trading Rules · fetched 2026-11-12 -->

# Contract Specifications and Trading Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_fortune_forbes_500.py](akshare/alternative/alternative_fortune_forbes_500.py)
- [akshare/alternative/alternative_sunrise_tad.py](akshare/alternative/alternative_sunrise_tad.py)
- [akshare/energy/energy_carbon.py](akshare/energy/energy_carbon.py)
- [akshare/fund/fund_amac.py](akshare/fund/fund_amac.py)
- [akshare/futures/futures_comm_ctp.py](akshare/futures/futures_comm_ctp.py)
- [akshare/futures/futures_comm_js.py](akshare/futures/futures_comm_js.py)
- [akshare/futures/futures_contract_detail.py](akshare/futures/futures_contract_detail.py)
- [akshare/futures/futures_roll_yield.py](akshare/futures/futures_roll_yield.py)
- [akshare/futures/futures_rule.py](akshare/futures/futures_rule.py)
- [akshare/option/option_contract_info_ctp.py](akshare/option/option_contract_info_ctp.py)
- [akshare/stock/board/stock_pankou_em.py](akshare/stock/board/stock_pankou_em.py)
- [akshare/stock/finance/stock_finance_us_em.py](akshare/stock/finance/stock_finance_us_em.py)
- [akshare/stock/quote/stock_us_famous.py](akshare/stock/quote/stock_us_famous.py)
- [akshare/stock/valuation/stock_a_pe_and_pb.py](akshare/stock/valuation/stock_a_pe_and_pb.py)
- [tests/test_iteration_order.py](tests/test_iteration_order.py)

</details>



## Purpose and Scope

This page documents the retrieval and interpretation of futures and options contract specifications, trading rules, and commission structures across China's major exchanges (SHFE, DCE, CZCE, CFFEX, INE, GFEX). These specifications define standardized parameters such as trading units, tick sizes, delivery dates, margin requirements, and commission rates.

For historical price data retrieval, see [Daily Bar Data](4.2.1). For warehouse receipt tracking, see [Warehouse Receipts](4.2.2). For member position analysis, see [Position Rankings and Member Data](4.2.3).

Sources: [akshare/futures/futures_contract_detail.py:1-7](), [akshare/futures/futures_rule.py:1-7]()

## Contract Information Retrieval Architecture

AKShare integrates multiple data sources to provide comprehensive contract details. The architecture bridges web-based exchange portals and specialized financial data providers into a standardized DataFrame format.

### Data Flow for Contract Specifications

```mermaid
graph TD
    subgraph "External Sources"
        SINA["Sina Finance<br/>finance.sina.com.cn"]
        EM["Eastmoney<br/>quote.eastmoney.com"]
        OCTP["OpenCTP<br/>dict.openctp.cn"]
        GTJA["Guotai Junan Futures<br/>www.gtjaqh.com"]
    end

    subgraph "AKShare Logic Space"
        F_DET["futures_contract_detail()"]
        F_DET_EM["futures_contract_detail_em()"]
        O_CTP["option_contract_info_ctp()"]
        F_RULE["futures_rule()"]
    end

    SINA --> F_DET
    EM --> F_DET_EM
    OCTP --> O_CTP
    GTJA --> F_RULE

    F_DET --> DF_SPEC["Standardized<br/>Contract Specs DataFrame"]
    F_DET_EM --> DF_SPEC
    O_CTP --> DF_SPEC
    F_RULE --> DF_SPEC
```

Sources: [akshare/futures/futures_contract_detail.py:16-41](), [akshare/option/option_contract_info_ctp.py:13-23](), [akshare/futures/futures_rule.py:16-39]()

## Detailed Contract Specifications

### Single Contract Lookup (Sina & Eastmoney)

For specific contracts (e.g., "AP2101", "v2602F"), AKShare provides detailed snapshots including trading units and delivery months.

*   **Sina Source:** `futures_contract_detail` parses HTML tables from Sina Finance. [akshare/futures/futures_contract_detail.py:16-38]()
*   **Eastmoney Source:** `futures_contract_detail_em` fetches data from the Eastmoney Redis-backed API, providing fields like "Minimum Price Change" and "Delivery Method". [akshare/futures/futures_contract_detail.py:41-82]()

| Item | Eastmoney Mapping | Description |
| :--- | :--- | :--- |
| 交易单位 | `jydw` | Units per contract (e.g., 10 tons) |
| 最小变动价格 | `zxbddw` | Minimum price tick |
| 最后交易日 | `zhjyr` | Final day for trading the contract |
| 最初交易保证金 | `zcjybzj` | Initial margin requirements |

Sources: [akshare/futures/futures_contract_detail.py:63-79]()

### Exchange-Wide Parameters and Rules

AKShare provides specialized functions like `futures_rule()` to retrieve calendar and parameter rules (margin ratios, price limits, multiplier, tick size, and order caps) published by institutional portals such as Guotai Junan Futures.

```mermaid
classDiagram
    class FuturesRuleTable {
        +date: str
        +futures_rule() DataFrame
    }
    class ColumnsMapped {
        +交易保证金比例: float
        +涨跌停板幅度: float
        +合约乘数: float
        +最小变动价位: float
        +限价单每笔最大下单手数: float
    }
    FuturesRuleTable --> ColumnsMapped : "parses and cleans"
```

Sources: [akshare/futures/futures_rule.py:16-39]()

## Trading Rules and Commission Rates

### CTP-Based Contract Information
The `option_contract_info_ctp()` function provides a bridge to the OpenCTP platform, offering detailed fee structures and margin ratios.

```mermaid
classDiagram
    class CTP_Contract_Info {
        +ExchangeID: str
        +InstrumentID: str
        +VolumeMultiple: int
        +PriceTick: float
        +LongMarginRatioByMoney: float
        +OpenRatioByMoney: float
        +CloseRatioByMoney: float
        +StrikePrice: float
    }
    note for CTP_Contract_Info "Fields mapped to Chinese:<br/>VolumeMultiple -> 合约乘数<br/>LongMarginRatioByMoney -> 做多保证金率<br/>OpenRatioByMoney -> 开仓手续费率"
```

Sources: [akshare/option/option_contract_info_ctp.py:26-56]()

### Fee and Margin Calculation
The data returned by `option_contract_info_ctp` includes both money-based ratios (percentage) and volume-based fees (fixed amount per hand).

| Code Field | Chinese Name | Unit |
| :--- | :--- | :--- |
| `OpenRatioByMoney` | 开仓手续费率 | % of Notional Value |
| `OpenRatioByVolume` | 开仓手续费/手 | Fixed RMB per Lot |
| `LongMarginRatioByMoney` | 做多保证金率 | % of Notional Value |
| `UnderlyingInstrID` | 标的合约ID | Symbol of underlying asset |

Sources: [akshare/option/option_contract_info_ctp.py:34-51]()

## Continuous Contract and Roll Yield Definitions

AKShare calculates roll yields for futures contracts across different delivery months via `get_roll_yield` and `get_roll_yield_bar`. The roll yield measures the annualized return obtained from rolling over from a near-by contract (`symbol1`) to a deferred contract (`symbol2`).

```mermaid
graph TD
    SUB["get_roll_yield_bar()"] -->|type_method='var'| MRK["Iterate Exchanges<br/>(dce, cffex, shfe, czce, gfex)"]
    MRK --> VLIST["Extract Variety List"]
    VLIST --> GRY["get_roll_yield(date, var, df)"]
    GRY --> CALC["Compute log(close2 / close1) / c * 12"]
    CALC --> DF_RY["Return Cross-Section / Time Series DataFrame"]
```

Sources: [akshare/futures/futures_roll_yield.py:23-160]()

## Summary of Key Functions

| Function Name | Source | Best For |
| :--- | :--- | :--- |
| `futures_contract_detail` | Sina | Quick lookup of single contract specs |
| `futures_contract_detail_em` | Eastmoney | Detailed internal dictionary info for contracts |
| `futures_rule` | Guotai Junan | Trading margin ratios and price limits |
| `option_contract_info_ctp` | OpenCTP | Detailed commission and margin rates for options |
| `get_roll_yield_bar` | AKShare Internal | Cross-sectional and time-series roll yields |

Sources: [akshare/futures/futures_contract_detail.py:16](), [akshare/futures/futures_contract_detail.py:42](), [akshare/futures/futures_rule.py:16](), [akshare/option/option_contract_info_ctp.py:14](), [akshare/futures/futures_roll_yield.py:74]()

---

