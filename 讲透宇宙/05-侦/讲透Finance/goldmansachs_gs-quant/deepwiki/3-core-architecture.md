<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/target/assets.py](gs_quant/target/assets.py)
- [gs_quant/target/common.py](gs_quant/target/common.py)
- [gs_quant/target/data.py](gs_quant/target/data.py)
- [gs_quant/target/indices.py](gs_quant/target/indices.py)
- [gs_quant/target/instrument.py](gs_quant/target/instrument.py)
- [gs_quant/target/monitor.py](gs_quant/target/monitor.py)
- [gs_quant/target/portfolios.py](gs_quant/target/portfolios.py)
- [gs_quant/target/reports.py](gs_quant/target/reports.py)
- [gs_quant/target/risk.py](gs_quant/target/risk.py)
- [gs_quant/target/trades.py](gs_quant/target/trades.py)
- [setup.py](setup.py)

</details>



This page provides a map of the four foundational infrastructure layers in gs-quant: **session management**, **GS API clients**, **target data models**, and **serialization**. These layers compose to form the backbone on which all higher-level features — instruments, portfolios, risk calculations, backtesting — are built.

For details on individual layers, see the child pages:
- [Session Management](#3.1) — `GsSession` initialization, authentication, HTTP methods
- [Data Access and APIs](#3.2) — `GsDataApi`, `GsAssetApi`, `GsPortfolioApi`, and other API clients
- [Data Models and Enums](#3.3) — `Base`, `EnumBase`, common enumerations, instrument definitions
- [JSON Serialization](#3.4) — `JSONEncoder`, `json_convertors`, `dataclass_json` integration

For financial instruments and markets built on top of these layers, see [Financial Instruments and Markets](#4).

---

## Four-Layer Architecture

The following diagram shows the four layers and their composition, using the actual module paths and class names from the codebase.

**Diagram: Core Infrastructure Layers**

```mermaid
graph TD
    subgraph "Serialization (gs_quant/base.py, gs_quant/json_convertors.py)"
        JSONEncoder["JSONEncoder\n(json_encoder.py)"]
        json_convertors["json_convertors.py\nencode_date_or_str, decode_datetime\ndecode_instrument, dc_decode"]
        dataclasses_json["dataclasses_json\n(LetterCase.CAMEL, dataclass_json)"]
    end

    subgraph "Target Data Models (gs_quant/target/, gs_quant/base.py)"
        Base["Base (base.py)\nABC + dataclass"]
        EnumBase["EnumBase (base.py)\ncase-insensitive lookup"]
        CommonEnums["target/common.py\nAssetClass, AssetType\nCurrency, DayCountFraction\nBusinessDayConvention"]
        InstrumentModels["target/instrument.py\nBond, Cash, IRSwap\nFXOption, CommodSwapData"]
        TargetData["target/data.py\nDataQuery, DataSetEntity\nDataQueryResponse"]
        TargetRisk["target/risk.py\nRiskRequest, RiskPosition\nRiskRequestParameters"]
    end

    subgraph "GS API Clients (gs_quant/api/gs/)"
        GsDataApi["GsDataApi (api/gs/data.py)\nquery_data, get_market_data\nbuild_market_data_query"]
        GsAssetApi["GsAssetApi (api/gs/assets.py)\nget_many_assets\nmap_identifiers"]
        GsRiskApi["GsRiskApi (api/gs/risk.py)\ncalc, calc_multi, get_results"]
        GsPortfolioApi["GsPortfolioApi (api/gs/portfolios.py)\nget_portfolio, update_positions"]
        DataApi["DataApi (api/data.py)\nget_session()"]
    end

    subgraph "Session (gs_quant/session.py)"
        GsSession["GsSession\n_get, _post, _put, _delete\n_authenticate, use(), get()"]
        OAuth2Session["OAuth2Session\nclient_credentials flow"]
        PassThroughSession["PassThroughSession\nBearer token passthrough"]
        ContextBase["ContextBase (context_base.py)\nwith-statement support"]
    end

    ContextBase --> GsSession
    GsSession --> OAuth2Session
    GsSession --> PassThroughSession
    GsSession --> GsDataApi
    GsSession --> GsAssetApi
    GsSession --> GsRiskApi
    GsSession --> GsPortfolioApi
    DataApi --> GsDataApi
    Base --> CommonEnums
    Base --> InstrumentModels
    Base --> TargetData
    Base --> TargetRisk
    EnumBase --> CommonEnums
    json_convertors --> Base
    dataclasses_json --> Base
    GsDataApi --> TargetData
    GsRiskApi --> TargetRisk
    GsAssetApi --> CommonEnums
```

Sources: [gs_quant/session.py:56-186](), [gs_quant/base.py:160-236](), [gs_quant/api/gs/risk.py:46-90](), [gs_quant/target/common.py:26-78](), [gs_quant/target/instrument.py:26-126]()

---

## Layer Summaries

### 1. Session Layer

`GsSession` in [gs_quant/session.py:257-863]() is the single point of contact with the Marquee API. It:

- Reads environment configuration from `config.ini` via `Environment` enum ([gs_quant/session.py:56-61]()).
- Manages a `requests.Session` for synchronous calls and an `httpx.AsyncClient` for async ([gs_quant/session.py:34-40]()).
- Exposes internal `_get`, `_post`, `_put`, `_delete` methods used by the `_SyncSessionAPI` and `_AsyncSessionAPI` interfaces ([gs_quant/session.py:91-236]()).
- Implements the `ContextBase` protocol so it can be used as a Python context manager ([gs_quant/session.py:44]()).
- Stores the active session in `GsSession.current` via `GsSession.use()`.

The session layer also includes custom adapters like `CustomHttpAdapter` to handle specific SSL contexts and pool management ([gs_quant/session.py:63-83]()).

See [Session Management](#3.1) for full details.

---

### 2. GS API Client Layer

All GS API clients live under `gs_quant/api/gs/` and follow the same pattern: they are **class-method-only** classes (no instances) that call `cls.get_session()` — inherited from `ApiWithCustomSession` ([gs_quant/api/api_session.py]()) — to obtain the current `GsSession`, then delegate all HTTP work to `session.sync` or `session.async_`.

| Client Class | Module | Primary Responsibilities |
|---|---|---|
| `GsDataApi` | `api/gs/data.py` | Market data queries, dataset CRUD, coverage. |
| `GsAssetApi` | `api/gs/assets.py` | Asset lookup, identifier mapping. |
| `GsRiskApi` | `api/gs/risk.py` | Risk calc submission ([gs_quant/api/gs/risk.py:52-84]()), WebSocket/poll result retrieval ([gs_quant/api/gs/risk.py:92-183]()). |
| `GsPortfolioApi` | `api/gs/portfolios.py` | Portfolio/position management. |

`GsRiskApi` is notable for its implementation of `calc` and `calc_multi`, which handle the packaging of `RiskRequest` objects for the Marquee backend ([gs_quant/api/gs/risk.py:52-64]()).

See [Data Access and APIs](#3.2) for full details.

---

### 3. Target Data Model Layer

The `gs_quant/target/` directory contains **generated data model classes** that map directly to the Marquee API's JSON schemas. They all inherit from `Base` ([gs_quant/base.py:237-420]()).

**Diagram: Target Model Class Hierarchy**

```mermaid
classDiagram
    direction TB
    class Base {
        +from_dict(d) Base
        +to_dict() dict
        +to_json() str
        __getattr__()
        __setattr__()
    }
    class EnumBase {
        +_missing_(key) member
    }
    class InstrumentBase {
        <<abstract>>
    }
    class Instrument {
        "instrument/core.py"
        +resolve()
        +calc()
    }
    class AssetClass {
        "target/common.py"
        Cash, Equity, FX
    }
    class AssetType {
        "target/common.py"
        Bond, Swap, Cash
    }
    class Currency {
        "target/common.py"
    }
    class DataSetType {
        "target/data.py"
    }
    class RiskRequest {
        "gs_quant/risk/core.py"
    }
    class Bond {
        "target/instrument.py"
    }
    class Cash {
        "target/instrument.py"
    }

    Base <|-- InstrumentBase
    InstrumentBase <|-- Instrument
    Instrument <|-- Bond
    Instrument <|-- Cash
    Base <|-- RiskRequest
    EnumBase <|-- AssetClass
    EnumBase <|-- AssetType
    EnumBase <|-- Currency
```

Key conventions in the target model layer:

- Every class uses `@dataclass_json(letter_case=LetterCase.CAMEL)` for automatic camelCase JSON mapping ([gs_quant/target/common.py:22]()).
- `@handle_camel_case_args` (defined in `base.py`) normalises camelCase constructor kwargs to `snake_case` ([gs_quant/base.py:96-117]()).
- `field_metadata = config(exclude=exclude_none)` ensures `None` fields are omitted from serialization ([gs_quant/base.py:124]()).
- Enum classes mix in `EnumBase` ([gs_quant/base.py:160-179]()) for case-insensitive `_missing_` lookups.

See [Data Models and Enums](#3.3) for full details.

---

### 4. Serialization Layer

Serialization is handled by two cooperating modules:

| Module | Role |
|---|---|
| `gs_quant/json_encoder.py` | `JSONEncoder` subclass and `encode_default` hook ([gs_quant/session.py:46]()). |
| `gs_quant/json_convertors.py` | Individual encode/decode functions (e.g., `decode_instrument`, `encode_datetime`) wired into `dataclasses_json` field metadata ([gs_quant/base.py:37-52]()). |

The `Base` class imports and uses these converters directly to bridge generic JSON with complex financial types like instruments and dates ([gs_quant/base.py:37-52]()). `GsSession` utilizes these during its `_post` and `_get` cycles to ensure that outgoing `Base` objects are correctly encoded and incoming dictionaries are unpacked into typed objects.

See [JSON Serialization](#3.4) for full details.

---

## How the Layers Compose

The following diagram traces a complete request lifecycle from user code through all four layers.

**Diagram: Request Lifecycle**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PC as "PricingContext\n(markets/core.py)"
    participant RiskApi as "GsRiskApi\n(api/gs/risk.py)"
    participant Session as "GsSession\n(session.py)"
    participant MarqueeAPI as "Marquee REST API"
    participant TargetModel as "RiskRequest / Base\n(base.py)"
    participant Encoder as "JSONEncoder\n(json_encoder.py)"

    User->>PC: "with PricingContext(): instrument.calc(measure)"
    PC->>RiskApi: "calc(RiskRequest)"
    RiskApi->>Session: "_post('/risk/calculate', payload=RiskRequest)"
    Session->>Encoder: "json.dumps(payload, cls=JSONEncoder)"
    Session->>MarqueeAPI: "POST /v1/risk/calculate"
    MarqueeAPI-->>Session: "JSON response"
    Session->>TargetModel: "cls.from_dict(response)"
    TargetModel-->>RiskApi: "typed result object"
    RiskApi-->>PC: "ResultInfo (FloatWithInfo/DataFrameWithInfo)"
    PC-->>User: "Final Result"
```

Sources: [gs_quant/session.py:353-401](), [gs_quant/markets/core.py:80-152](), [gs_quant/api/gs/risk.py:67-84](), [gs_quant/risk/core.py:37-72]()

---

## Context Management

Both `GsSession` and `PricingContext` implement the **context protocol** by inheriting from `ContextBase` / `ContextBaseWithDefault`. This allows:

- **Thread-local current instance**: `GsSession.current` and `PricingContext.current` hold the active context per thread.
- **`with` block lifecycle**: `_on_enter` / `_on_exit` hooks manage resource initialization and teardown.
- **Pricing behavior control**: `PricingContext` allows users to toggle `is_async`, `is_batch`, and `use_cache` for risk calculations ([gs_quant/markets/core.py:85-103]()).

`GsSession.use()` is the standard way to set a persistent global session without a `with` block.

---

## Key Base Classes at a Glance

| Class | Module | Role |
|---|---|---|
| `ContextBase` | `gs_quant/context_base.py` | Thread-local current-context protocol. |
| `GsSession` | `gs_quant/session.py` | Auth, HTTP, env config ([gs_quant/session.py:257]()). |
| `Base` | `gs_quant/base.py` | Dataclass + JSON parent for all target models ([gs_quant/base.py:237]()). |
| `EnumBase` | `gs_quant/base.py` | Case-insensitive enum mixin ([gs_quant/base.py:160]()). |
| `RiskKey` | `gs_quant/base.py` | Named tuple identifying a risk calculation ([gs_quant/base.py:128]()). |
| `ResultInfo` | `gs_quant/risk/core.py` | Abstract base for risk calculation results ([gs_quant/risk/core.py:37]()). |
| `Instrument` | `gs_quant/instrument/core.py` | Base class for all priceable financial instruments ([gs_quant/instrument/core.py:44]()). |

Sources: [gs_quant/base.py:128-237](), [gs_quant/session.py:56-186](), [gs_quant/risk/core.py:37-155]()

---

