<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/__init__.py](akshare/__init__.py)
- [akshare/data/interfaces.json](akshare/data/interfaces.json)
- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)
- [docs/changelog.md](docs/changelog.md)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)

</details>



This page provides a comprehensive reference for codebase-specific terminology, financial jargon, abbreviations, and domain concepts used within the AKShare library.

Purpose and Scope: Definitions of codebase-specific terms, jargon, abbreviations, and domain concepts with code pointers: exchange abbreviations (SHFE, DCE, CZCE, CFFEX, INE, GFEX), adjustment methods (QFQ, HFQ), instruments (LHB, HSGT, CB, REITs, QDII, FOF), basis/roll yield, Greeks, and key structures (`interfaces.json` registry, `cons.py` pattern, `akshare.utils.http`, `jsonish`, MCP, AKTools).

---

## 1. Exchange Abbreviations
AKShare interfaces with the major Chinese commodity and financial exchanges. These abbreviations are used extensively in function names and `cons.py` configuration files.

| Abbreviation | Full Name | Code Reference |
| :--- | :--- | :--- |
| **SHFE** | Shanghai Futures Exchange (上海期货交易所) | [akshare/futures/receipt.py:82-84]() |
| **DCE** | Dalian Commodity Exchange (大连商品交易所) | [akshare/futures/receipt.py:37-40]() |
| **CZCE** | Zhengzhou Commodity Exchange (郑州商品交易所) | [akshare/futures/futures_daily_bar.py:24-29]() |
| **CFFEX** | China Financial Futures Exchange (中国金融期货交易所) | [akshare/futures/futures_daily_bar.py:108-111]() |
| **INE** | Shanghai International Energy Exchange (上海国际能源交易中心) | [akshare/__init__.py:80-81]() |
| **GFEX** | Guangzhou Futures Exchange (广州期货交易所) | [akshare/futures/futures_daily_bar.py:199-203]() |

**Sources:** [akshare/futures/receipt.py:37-158](), [akshare/futures/futures_daily_bar.py:24-203](), [akshare/__init__.py:80-81]()

---

## 2. Data Adjustment Methods (复权)
When retrieving historical stock prices, data must often be adjusted to account for corporate actions like stock splits and dividends.

*   **QFQ (前复权 - Forward Adjustment):** Adjusts historical prices backward from the current price. It maintains the current price level while scaling down historical data. Used in [akshare/stock/cons.py:37]().
*   **HFQ (后复权 - Backward Adjustment):** Adjusts prices forward from the initial listing price. It maintains the historical price level and scales up subsequent data. Used in [akshare/stock/cons.py:36]().

**Sources:** [akshare/stock/cons.py:36-37](), [akshare/stock/cons.py:61-62](), [akshare/stock/cons.py:66-67]()

---

## 3. Financial Instruments & Market Concepts
Commonly used domain terms within the API naming conventions and data processing logic.

*   **LHB (龙虎榜 - Dragon-Tiger List):** Daily ranking of stocks with the highest price volatility or trading volume, showing institutional and retail brokerage activity.
*   **HSGT (沪深港通 - Stock Connect):** The mechanism allowing mutual market access between Mainland China and Hong Kong.
*   **CB (可转债 - Convertible Bonds):** Bonds that can be converted into a predetermined amount of the company's equity. Referred to as `bond_cb` in the code.
*   **REITs (不动产投资信托基金):** Real Estate Investment Trusts.
*   **QDII (合格境内机构投资者):** Qualified Domestic Institutional Investor funds.
*   **FOF (基金中的基金):** Fund of Funds.
*   **Margin Trading (融资融券):** Borrowing money to buy stocks (融资) or borrowing stocks to sell (融券). Implementation details often involve "SSE" (Shanghai) or "SZSE" (Shenzhen) specific logic.
*   **Basis and Roll Yield (基差与展期收益率):** Defined as spot price minus futures price (`spot_price - futures_price`), tracked across commodity and futures modules [akshare/futures/futures_basis.py:6]().
*   **Greeks (希腊字母):** Risk sensitivities for options contracts (Delta, Gamma, Theta, Vega, Rho) computed or fetched across exchange options interfaces [docs/data/option/option.md:1]().

**Sources:** [docs/changelog.md:56-60](), [docs/changelog.md:67-68](), [akshare/stock_feature/stock_margin_sse.py:13-16](), [akshare/futures/futures_basis.py:6-9]()

---

## 4. Key Data Structures & Patterns

### 4.1. The `cons.py` Pattern
AKShare uses a decentralized constant management pattern. Instead of one global file, each module (e.g., `stock`, `futures`) has its own `cons.py` containing:
*   **URLs:** Target data source endpoints.
*   **Headers:** HTTP headers (`User-Agent`, `Referer`) required to bypass anti-crawling.
*   **Payloads:** Default parameters for POST/GET requests.
*   **Mappings:** Dictionaries translating Chinese variety names to English symbols.
*   **JS Decode Blobs:** Embedded JavaScript snippets used for token generation or payload decryption [akshare/stock/cons.py:84-140]().

**Sources:** [akshare/stock/cons.py:11-140](), [akshare/futures/cons.py:15-96]()

### 4.2. `interfaces.json` Registry and Discovery
The offline interface registry (`akshare/registry.py`, `akshare/data/interfaces.json`) records metadata for every available function in AKShare, powering discovery tools like `ak.search`, `ak.interface_info`, and `ak.list_categories`.

**Sources:** [akshare/data/interfaces.json:1]()

### 4.3. Centralized HTTP Layer (`akshare/utils/http.py`)
`akshare/utils/http.py` and `request.py` implement centralized wrappers providing retry/backoff mechanisms, rate-limit handling, TLS verification control, and global timeout/proxy settings via `set_timeout`, `set_proxies`, and `ProxyContext`.

**Sources:** [docs/changelog.md:83-87](), [docs/changelog.md:97-101]()

### 4.4. Data Standardization, `jsonish` and JS Engines
Data processing pipelines parse messy JSON-like strings via `jsonish`, execute JavaScript decryption functions via engines like `mini_racer`, and clean columns to return standardized `pandas.DataFrame` structures.

**Sources:** [docs/changelog.md:11-18]()

### 4.5. MCP and AKTools Integrations
*   **AKTools:** An HTTP API wrapper service exposing AKShare functions over web endpoints.
*   **MCP (Model Context Protocol):** A server implementation allowing AI assistants (Claude, Cursor) to interactively call discovery tools (`search_interfaces`, `describe_interface`, `get_data`).

**Sources:** [docs/changelog.md:35-43]()

### 4.6. Data Flow Diagram: From Source to DataFrame
This diagram illustrates how raw data from an exchange (Natural Language/External Space) is transformed into standardized DataFrames (Code Entity Space).

Title: AKShare Data Transformation Pipeline
```mermaid
graph TD
    subgraph "External Data Space"
        A["Exchange API / Web Page"]
        B["ZIP/CSV Files"]
    end

    subgraph "akshare.futures.futures_daily_bar"
        C["requests.get() / requests.post()"]
        D["zipfile.ZipFile / BytesIO"]
        E["pd.read_table / pd.read_csv"]
        F["Standardization Logic"]
    end

    subgraph "Code Entity Space (Output)"
        G["pd.DataFrame"]
    end

    A --> C
    B --> D
    D --> E
    C --> E
    E --> F
    F --> G
    
    style G stroke-width:2px
```
**Sources:** [akshare/futures/futures_daily_bar.py:37-64](), [akshare/futures/futures_daily_bar.py:121-131]()

---

## 5. API Naming Conventions
AKShare follows a strict naming convention to ensure predictability for the end user.

### Mapping Natural Concepts to Code Entities
The following diagram maps financial market concepts to the specific Python function structures used in the library.

Title: Market Concept to Code Entity Mapping
```mermaid
graph LR
    subgraph "Market Concepts"
        M1["Stock Spot Quotes"]
        M2["Futures Daily Bar"]
        M3["Margin Trading"]
    end

    subgraph "AKShare Code Entities"
        E1["stock_individual_spot_xq"]
        E2["get_cffex_daily"]
        E3["stock_margin_sse"]
        E4["stock_margin_detail_sse"]
    end

    M1 --- E1
    M2 --- E2
    M3 --- E3
    M3 --- E4
```

*   **Prefixes:** `stock_`, `futures_`, `bond_`, `fund_`, `macro_`.
*   **Suffixes:** Usually denote the data source (e.g., `_em` for EastMoney, `_sina` for Sina Finance, `_xq` for Xueqiu).
*   **Standard Parameters:** 
    *   `symbol`: The ticker or contract code.
    *   `date` / `start_date` / `end_date`: Format `YYYYMMDD`.

**Sources:** [akshare/stock/stock_xq.py:29-33](), [akshare/futures/futures_daily_bar.py:108](), [akshare/stock_feature/stock_margin_sse.py:68-70](), [akshare/__init__.py:76]()

---

## 6. Internal Utilities
*   **`symbol_varieties`**: A utility to extract the variety (e.g., "RB") from a specific contract code (e.g., "rb1801"). [akshare/futures/symbol_var.py:13-22]()
*   **`chinese_to_english`**: Maps Chinese variety names to their exchange-standard English symbols. [akshare/futures/symbol_var.py:48-53]()
*   **`convert_date`**: Internal helper in `cons.py` modules to normalize various date string formats. [akshare/futures/futures_daily_bar.py:117]()

**Sources:** [akshare/futures/symbol_var.py:13-345](), [akshare/futures/futures_daily_bar.py:117-118]()