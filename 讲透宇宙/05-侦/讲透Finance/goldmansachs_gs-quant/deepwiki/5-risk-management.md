<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 5 Risk Management · fetched 2026-11-12 -->

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/gs/risk_models.py](gs_quant/api/gs/risk_models.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/models/risk_model.py](gs_quant/models/risk_model.py)
- [gs_quant/models/risk_model_utils.py](gs_quant/models/risk_model_utils.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/target/risk_models.py](gs_quant/target/risk_models.py)
- [gs_quant/test/models/test_risk_model.py](gs_quant/test/models/test_risk_model.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page introduces the risk management subsystem of gs-quant: the components responsible for computing risk sensitivities, present values, and other analytic measures for financial instruments. It covers the `PricingContext` execution environment, risk measure types, the `GsRiskApi` calculation pipeline (including result retrieval via WebSocket and polling), result type hierarchy, and result handler dispatch.

For detailed documentation on specific sub-topics, see:
- [Risk Calculation System](#5.1) — `GsRiskApi`, `PricingContext`, `RiskRequest`, result handlers, and WebSocket/poll retrieval
- [Risk Models](#5.2) — `MarqueeRiskModel`, `FactorRiskModel`, factor data retrieval, and covariance matrices
- [Workflow and Quotes](#5.3) — workflow quote data models and chart management

---

## System Overview

The risk management subsystem spans four layers: instrument definition, execution context, API transport, and result handling.

**Subsystem Architecture**

```mermaid
graph TD
    subgraph "User Code"
        I["Instrument\n(gs_quant/instrument/core.py)"]
    end

    subgraph "Execution Layer"
        PC["PricingContext\n(gs_quant/markets/core.py)"]
        HPC["HistoricalPricingContext\n(gs_quant/markets/historical.py)"]
        RK["RiskKey\n(gs_quant/base.py)"]
        Cache["PricingCache\n(gs_quant/markets/core.py)"]
    end

    subgraph "API Layer"
        GRA["GsRiskApi\n(gs_quant/api/gs/risk.py)"]
        RA["RiskApi\n(gs_quant/api/risk.py)"]
        WS["WebSocket result retrieval\n__get_results_ws"]
        POLL["Polling result retrieval\n__get_results_poll"]
    end

    subgraph "Result Layer"
        RH["result_handlers\n(gs_quant/risk/result_handlers.py)"]
        FWI["FloatWithInfo"]
        DFWI["DataFrameWithInfo"]
        SWI["SeriesWithInfo"]
        EV["ErrorValue"]
    end

    I -- "calc(risk_measure)" --> PC
    PC -- "builds" --> RK
    RK -- "cache lookup" --> Cache
    PC -- "dispatches RiskRequest" --> GRA
    GRA --> RA
    GRA --> WS
    GRA --> POLL
    WS --> RH
    POLL --> RH
    RH --> FWI
    RH --> DFWI
    RH --> SWI
    RH --> EV
```

Sources: [gs_quant/instrument/core.py:44-214](), [gs_quant/markets/core.py:54-500](), [gs_quant/api/gs/risk.py:46-340](), [gs_quant/api/risk.py:40-300](), [gs_quant/risk/core.py:36-450](), [gs_quant/risk/result_handlers.py:40-230]()

---

## PricingContext

`PricingContext` (in [gs_quant/markets/core.py:80-500]()) is the central execution environment for all risk calculations. It is a context manager that governs which pricing date, market data source, and execution mode to use when `calc()` is called on instruments.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `pricing_date` | `dt.date` | Date to price as of. Defaults to today. |
| `market_data_location` | `PricingLocation` / `str` | Market data source: `'NYC'`, `'LDN'`, or `'HKG'`. Defaults to LDN. |
| `is_async` | `bool` | If `True`, returns a `PricingFuture` immediately without blocking. |
| `is_batch` | `bool` | Use for long-running calculations (>3 min) to avoid HTTP timeouts. |
| `use_cache` | `bool` | Store results in `PricingCache` for reuse. |
| `csa_term` | `str` | Credit support annex term. Defaults to local currency OIS. |
| `market` | `Market` | Explicit `Market` object (e.g., `CloseMarket`, `OverlayMarket`). |
| `market_behaviour` | `str` | Curve build mode: `'ContraintsBased'` (default) or `'Calibrated'`. |
| `provider` | `Type[GenericRiskApi]` | Override the risk API implementation used for requests. |
| `show_progress` | `bool` | Display a `tqdm` progress bar during batch calculations. |

### Usage Pattern

```python
from gs_quant.markets import PricingContext
from gs_quant.instrument import IRSwap
from gs_quant.risk import IRDelta

swap = IRSwap('Pay', '10y', 'USD')

# Synchronous
with PricingContext(pricing_date=dt.date(2024, 1, 15), market_data_location='NYC'):
    delta = swap.calc(IRDelta)

# Asynchronous with future
with PricingContext(is_async=True):
    delta_f = swap.calc(IRDelta)
delta = delta_f.result()
```

### HistoricalPricingContext

`HistoricalPricingContext` (in [gs_quant/markets/historical.py:30-124]()) extends `PricingContext` to iterate over a date range, producing one `RiskKey` per date and combining results into a `HistoricalPricingFuture`.

### PricingCache

`PricingCache` ([gs_quant/markets/core.py:54-77]()) is a `WeakKeyDictionary` keyed on instruments. Results for historical or overlay markets are stored by `RiskKey`. Live market results are never cached.

Sources: [gs_quant/markets/core.py:54-500](), [gs_quant/markets/historical.py:30-124]()

---

## Risk Measures

Risk measures are typed objects that identify what quantity to compute. They are defined under `gs_quant/target/` and `gs_quant/common/`.

The `RiskMeasure` base class carries a `name` field (e.g., `'IRDelta'`, `'Price'`, `'EqDelta'`).

Common risk measures exposed from `gs_quant.risk`:

| Measure | Asset Class | Result Type |
|---------|-------------|-------------|
| `Price` | All | `FloatWithInfo` |
| `DollarPrice` | All | `FloatWithInfo` |
| `IRDelta` | Rates | `DataFrameWithInfo` |
| `IRVega` | Rates | `DataFrameWithInfo` |
| `EqDelta` | Equity | `FloatWithInfo` |
| `FXDelta` | FX | `DataFrameWithInfo` |
| `Cashflows` | All | `DataFrameWithInfo` |
| `ResolvedInstrumentValues` | All | `InstrumentBase` |

Sources: [gs_quant/risk/result_handlers.py:40-230](), [gs_quant/base.py:127-153](), [gs_quant/instrument/core.py:116-166]()

---

## RiskKey

`RiskKey` ([gs_quant/base.py:127-153]()) is a `namedtuple` that uniquely identifies a single risk calculation unit:

```
RiskKey(provider, date, market, params, scenario, risk_measure)
```

| Field | Type | Role |
|-------|------|------|
| `provider` | `Type[GenericRiskApi]` | API class used for computation |
| `date` | `dt.date` | Pricing date |
| `market` | `Market` | Market snapshot (close, live, overlay) |
| `params` | `RiskRequestParameters` | CSA, raw results flag, etc. |
| `scenario` | `Scenario` | Active scenario |
| `risk_measure` | `RiskMeasure` | Measure being computed |

Sources: [gs_quant/base.py:127-153]()

---

## GsRiskApi: Calculation Pipeline

`GsRiskApi` ([gs_quant/api/gs/risk.py:46-340]()) implements the transport layer for submitting `RiskRequest` objects to the GS Marquee pricing service.

**Calculation Pipeline**

```mermaid
sequenceDiagram
    participant "Instrument.calc()" as IC
    participant "PricingContext" as PC
    participant "RiskApi.run()" as RA
    participant "GsRiskApi.calc_multi()" as CM
    participant "GS Pricing Service" as SVC
    participant "get_results_ws / get_results_poll" as GR
    participant "result_handlers" as RH
    participant "PricingFuture" as PF

    IC->>PC: "calc(instrument, risk_measure)"
    PC->>RA: "dispatch RiskRequest queue"
    RA->>CM: "calc_multi(requests)"
    CM->>SVC: "POST /risk/calculate/bulk"
    SVC-->>CM: "reportId list"
    CM-->>RA: "request->reportId map"
    RA->>GR: "subscribe / poll for reportId"
    GR-->>RH: "raw result dict"
    RH-->>PF: "FloatWithInfo / DataFrameWithInfo"
```

Sources: [gs_quant/api/gs/risk.py:46-340](), [gs_quant/api/risk.py:56-300]()

### calc and calc_multi

| Method | Signature | Description |
|--------|-----------|-------------|
| `calc` | `(request: RiskRequest) -> Iterable` | Submits one request via `POST /risk/calculate` |
| `calc_multi` | `(requests: Iterable[RiskRequest]) -> dict` | Submits a batch via `POST /risk/calculate/bulk` using msgpack encoding |

The `_exec` classmethod ([gs_quant/api/gs/risk.py:67-84]()) handles both cases, choosing msgpack content type for bulk requests [gs_quant/api/gs/risk.py:69]().

### Result Retrieval: WebSocket vs. Polling

`get_results` ([gs_quant/api/gs/risk.py:92-106]()) selects the retrieval mode:

- **WebSocket** (`__get_results_ws`): Default for non-batch requests. Automatically reconnects on close codes `1000`, `1001`, `1006` [gs_quant/api/gs/risk.py:49]().
- **Polling** (`__get_results_poll`): Used when `POLL_FOR_BATCH_RESULTS = True` or when the WebSocket is unavailable [gs_quant/api/gs/risk.py:99-106]().

Sources: [gs_quant/api/gs/risk.py:92-340]()

---

## Result Type Hierarchy

All risk results extend `ResultInfo` ([gs_quant/risk/core.py:36-101]()) which carries `risk_key`, `unit`, `error`, and `request_id`.

**Result Class Hierarchy**

```mermaid
classDiagram
    class ResultInfo {
        +risk_key RiskKey
        +unit dict
        +error str
        +request_id str
        +raw_value()
    }
    class ScalarWithInfo {
        +compose(components)
    }
    class FloatWithInfo {
        +raw_value() float
    }
    class SeriesWithInfo {
        +raw_value() pd.Series
    }
    class DataFrameWithInfo {
        +raw_value() pd.DataFrame
    }
    class ErrorValue {
        +raw_value() None
    }

    ResultInfo <|-- ScalarWithInfo
    ResultInfo <|-- SeriesWithInfo
    ResultInfo <|-- DataFrameWithInfo
    ResultInfo <|-- ErrorValue
    ScalarWithInfo <|-- FloatWithInfo
```

- `FloatWithInfo` subclasses `float` and `ScalarWithInfo` [gs_quant/risk/core.py:189]().
- `DataFrameWithInfo` and `SeriesWithInfo` carry result metadata alongside pandas data structures [gs_quant/risk/core.py:24-30]().
- `ErrorValue` is returned when a calculation fails [gs_quant/risk/core.py:104-121]().

Sources: [gs_quant/risk/core.py:36-450]()

---

## Result Handlers

Result handlers ([gs_quant/risk/result_handlers.py]()) transform raw service responses into typed result objects.

**Handler Dispatch**

```mermaid
flowchart LR
    RAW["raw dict from service"] --> DISPATCH["result_handlers dict\n(result_handlers.py)"]
    DISPATCH -- "type=Error" --> EH["error_handler()\n→ ErrorValue"]
    DISPATCH -- "type=Risk" --> RH["risk_handler()\n→ FloatWithInfo or DataFrameWithInfo"]
    DISPATCH -- "type=Cashflows" --> CH["cashflows_handler()\n→ DataFrameWithInfo"]
    DISPATCH -- "type=NumberAndUnit" --> NUH["number_and_unit_handler()\n→ FloatWithInfo"]
```

| Handler | Output | Notes |
|---------|--------|-------|
| `risk_handler` | `FloatWithInfo` or `DataFrameWithInfo` | Handles scalar values or leg-level children [gs_quant/risk/result_handlers.py:151-166]() |
| `cashflows_handler` | `DataFrameWithInfo` | Maps cashflow fields like `payDate`, `payAmount`, `rate` [gs_quant/risk/result_handlers.py:82-102]() |
| `error_handler` | `ErrorValue` | Processes `errorString` and attaches `request_id` [gs_quant/risk/result_handlers.py:105-113]() |

Sources: [gs_quant/risk/result_handlers.py:40-230]()

---

## Factor Risk Model Integration

Factor risk models provide decomposition via `MarqueeRiskModel` and `FactorRiskModel` [gs_quant/models/risk_model.py:127-310]().

- **CRUD Operations**: Handled via `GsRiskModelApi` [gs_quant/models/risk_model.py:27]().
- **Data Measures**: Includes `Covariance_Matrix`, `Factor_Return`, `Specific_Risk`, etc. [gs_quant/target/risk_models.py:36-92]().
- **Asset Universe**: Managed through `RiskModelUniverseIdentifier` [gs_quant/target/risk_models.py:125-134]().

For full documentation see [Risk Models](#5.2).

Sources: [gs_quant/models/risk_model.py:1-310](), [gs_quant/target/risk_models.py:36-152]()

---

