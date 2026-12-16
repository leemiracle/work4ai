<!-- source: DeepWiki mcp.deepwiki.com · repo openbq-org/OpenBB · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/odp-dark.svg](images/odp-dark.svg)
- [images/odp-light.svg](images/odp-light.svg)
- [openbb_platform/core/openbb_core/app/model/obbject.py](openbb_platform/core/openbb_core/app/model/obbject.py)
- [openbb_platform/core/openbb_core/app/service/user_service.py](openbb_platform/core/openbb_core/app/service/user_service.py)
- [openbb_platform/core/openbb_core/provider/abstract/annotated_result.py](openbb_platform/core/openbb_core/provider/abstract/annotated_result.py)
- [openbb_platform/core/openbb_core/provider/abstract/fetcher.py](openbb_platform/core/openbb_core/provider/abstract/fetcher.py)
- [openbb_platform/core/tests/app/model/test_obbject.py](openbb_platform/core/tests/app/model/test_obbject.py)
- [openbb_platform/core/tests/app/service/test_system_service.py](openbb_platform/core/tests/app/service/test_system_service.py)
- [openbb_platform/core/tests/app/service/test_user_service.py](openbb_platform/core/tests/app/service/test_user_service.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py)

</details>





This page provides precise definitions and technical details for key terms and concepts used within the OpenBB Open Data Platform (ODP) codebase. Each term is explained in depth with references to relevant code artifacts, implementation details, data flow, and key classes or functions. This glossary aims to clarify OpenBB-specific terminology to enable developers and contributors to navigate and understand the system effectively.

---

## ODP (Open Data Platform)

**Definition:**  
ODP is OpenBB's open-source infrastructure layer that consolidates diverse data sources — proprietary, licensed, public — into a unified platform. It provides "connect once, consume everywhere" capabilities, making data accessible across Python environments (for quants), OpenBB Workspace and Excel (for analysts), AI agents via MCP servers, and REST APIs.

**Code Context:**  
- ODP is the central platform that packages core modules such as `openbb_core`, CLI, desktop, cookiecutter templates, and examples in the repository [README.md:18-80]()  
- The package exposes interfaces like the `obb` static Python package to users, e.g., calling `obb.equity.price.historical("AAPL")` to fetch historical price data [README.md:30-34]().

---

## OBBject

**Definition:**  
An `OBBject` is the fundamental data container used by OpenBB to encapsulate fetched data along with associated charts, metadata, warnings, and extra information.

**Implementation Details:**  
- Defined as a generic Pydantic model class `OBBject[T]` that holds typed results (`results`), provider identifier (`provider`), optional `chart` object, warnings, and additional data (`extra`) [openbb_platform/core/openbb_core/app/model/obbject.py:34-69]()  
- Supports conversion of results to Pandas DataFrames through `.to_dataframe()` or `.to_df()` methods, handling various data formats such as lists of BaseModels, dicts, lists of primitives, and serializable data formats, with appropriate sorting and index setting [openbb_platform/core/openbb_core/app/model/obbject.py:79-197]()  
- Contains private attributes `_route`, `_standard_params`, and `_extra_params` to keep routing and parameter details internal [openbb_platform/core/openbb_core/app/model/obbject.py:61-69]()  
- The class also maintains a class-level set of `accessors` for dynamic property registration and holds references to user and system settings.

**Data Flow:**  
Fetched raw or structured data from Providers is wrapped into `OBBject` instances, which then support uniform data handling in CLI, API responses, or chart generation.

```mermaid
flowchart TD
    Query["User Query or Command"]
    Fetcher["Fetcher.fetch_data()"]
    Provider["Provider (external datasource)"]
    RawData["Raw Data"]
    Transform["Transformation & Validation"]
    OBBject["OBBject Container"]
    DataFrame["Pandas DataFrame (via to_dataframe)"]
    Chart["Chart Object"]
    
    Query --> Fetcher --> Provider
    Provider --> RawData --> Transform --> OBBject
    OBBject --> DataFrame
    OBBject --> Chart
```

**Sources:**  
openbb_platform/core/openbb_core/app/model/obbject.py:34-197  
README.md:18-34

---

## Fetcher

**Definition:**  
A Fetcher is an abstract generic base class defining the data retrieval interface from an external provider. It encapsulates steps for query parameter mapping, synchronous/asynchronous data extraction, and data transformation into typed results.

**Implementation Details:**  
- Declared as `Fetcher[Q, R]` where `Q` is a typed `QueryParams` subclass and `R` is the return type, typically a list or async iterator of `Data` models [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-167]()  
- Core methods to be implemented by subclasses:  
  - `transform_query(params: dict[str, Any]) -> Q`: Converts generic dict input to typed provider query params.  
  - `extract_data(query: Q, credentials: Optional[dict])`: Synchronously retrieve raw data from provider. Subclasses may implement async version `aextract_data`.  
  - `transform_data(query: Q, data: Any) -> R | AnnotatedResult[R]`: Converts raw data to typed domain models.  
  - `stream_data(query: Q, data: Any) -> R`: For streaming asynchronous fetchers.  
- Class properties:  
  - `is_streaming`: Indicates whether streaming fetcher methods are implemented.  
  - `query_params_type` and `return_type`: Reflect respective generic type arguments.  
- `fetch_data()` coroutine orchestrates transform → extract → transform steps, supporting streaming when available [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:94-107]()  
- Validation logic ensures at least one extraction method is implemented by subclasses [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:80-92]().

**Data Flow:**  
Input parameters → transform_query → extract_data → transform_data → typed data (possibly wrapped in `AnnotatedResult`)

```mermaid
flowchart TD
    InputParams["Input dict[str, Any]"]
    TransformQuery["transform_query(params)"]
    QueryParams["Typed QueryParams (Q)"]
    ExtractData["extract_data(query, credentials)"]
    RawData["Raw Provider Data"]
    StreamingCheck{"is_streaming?"}
    StreamData["stream_data(query, data) async iterator"]
    TransformData["transform_data(query, data)"]
    Result["Typed Data (R or AnnotatedResult[R])"]

    InputParams --> TransformQuery --> QueryParams --> ExtractData --> RawData --> StreamingCheck
    StreamingCheck -->|Yes| StreamData --> Result
    StreamingCheck -->|No| TransformData --> Result
```

**Sources:**  
openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-167

---

## Provider

**Definition:**  
A Provider encapsulates a particular external data source or API and exposes fetchers to translate internal typed queries into provider-specific requests and parse returned data.

**Details:**  
- Providers define specific fetchers which implement `transform_query`, `extract_data`, and `transform_data` tailored to the provider's API.  
- Credentials usage is flagged via `require_credentials` on fetchers to manage authentication requirements.

Providers are not defined in a single file snippet here but are integral to the data acquisition layer, responsible for source-specific logic behind Fetchers.

**Sources:**  
openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-50  
README.md:18-33

---

## Router

**Definition:**  
Routers are layered API or CLI command router components that define domain-specific endpoints or commands, routing calls to fetchers/providers.

**Details:**  
- Routers map command strings or REST paths to handler functions that invoke the underlying fetchers, managing parameter parsing and command execution context.  
- The `OBBject`'s private `_route` attribute references the router route used.  
- Router implementations include FastAPI routers and CLI command trees (as indicated throughout docs).

**Sources:**  
openbb_platform/core/openbb_core/app/model/obbject.py:61-63  
README.md:18-33

---

## QueryParams, StandardParams, ExtraParams

**Definitions:**  
- **QueryParams:** Typed Pydantic models representing validated input parameters for fetcher queries. These ensure consistent and typed requests to providers.  
- **StandardParams:** A common subset of parameters used across many commands and data domains, e.g., symbols, date ranges, intervals.  
- **ExtraParams:** Additional parameters supporting provider or command-specific functionality outside the standard param set.

**Implementation:**  
QueryParams are represented as generic types in `Fetcher` and implemented per provider/domain [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:18-19](). The distinction between standard and extra params is maintained internally in classes such as `OBBject`.

---

## `widgets.json`

**Definition:**  
A static JSON configuration file listing defined workspace widgets that consume OpenBB platform data via the API.

**Details:**  
- Enables OpenBB Workspace and related UIs to discover available widgets, input parameters, and metadata descriptors.  
- Generated by the static package builder during build-time.  
- Used in the Platform API and Workspace integration layer.

---

## SSRM (Standardized Structured Request Model)

**Definition:**  
A specification defining a standardized, structured schema for requests, parameters, and metadata used across domains and widgets in the platform API.

---

## MCP (Modular Chatbot Platform)

**Definition:**  
An AI-agent consumption-oriented server that exposes OpenBB's capabilities as skills via service application discovery, tool settings, and command imports.

---

## CommandMap

**Definition:**  
A data structure or mapping that links CLI or API input command strings to executable command handler functions or classes.

---

## ExecutionContext

**Definition:**  
The runtime state context holding current execution parameters, environment settings, user session data, and flags throughout command processing.

---

## `obbject_registry`

**Definition:**  
A centralized registry cataloging all instantiated or available `OBBject` subclasses for lookup, dispatching, and management in CLI or API contexts.

---

## Accessor

**Definition:**  
Properties or methods registered on `OBBject` instances that provide direct, convenient access to particular result fields or computed properties.

---

## Package Builder

**Definition:**  
A build utility that statically generates the `obb` Python package, compiles metadata like `reference.json`, injects widgets config, and packs the package for distribution.  
- Coordinated via `build.py` and includes linters, extension loaders, and static packaging steps.

---

## `reference.json`

**Definition:**  
A static JSON artifact created by the package builder describing all commands, parameters, fetchers, and API endpoints metadata for introspection and consumption by external tools.

---

## `.spec` File

**Definition:**  
A specification file describing the command structure, endpoints, and CLI API, used for dispatchers, code generation, and interface bindings.

---

## Dispatcher

**Definition:**  
A component responsible for executing commands, dispatching inputs to command handlers, and managing communication between CLI or API and the underlying fetchers and routers.

---

## Cassette

**Definition:**  
Pre-recorded HTTP interaction logs (request and response recordings) used during provider fetcher testing to replay and simulate external API interactions, enabling deterministic testing.

---

## CIK (Central Index Key)

**Definition:**  
Unique identifier assigned by the SEC (U.S. Securities and Exchange Commission) for entities, essential for filing identification and retrieval in the SEC provider integration.

---

## XBRL (eXtensible Business Reporting Language)

**Definition:**  
An XML-based standardized language used for the electronic communication of business and financial data, heavily used in parsing SEC filings.

---

## Svensson Curve

**Definition:**  
A parametric model representing the zero-coupon yield curve widely used in fixed income analysis to fit observed bond yields and interest rate term structures.

---

## TTM (Trailing Twelve Months)

**Definition:**  
A financial metric denoting data aggregated over the most recent 12 months, commonly used to analyze recurring financial performance over a rolling period.

---

# Bridging Natural Language to Code Entities

### 1. System Architecture: From User Query to `OBBject`

This diagram maps the typical user action and system internals from input to final data structure:

```mermaid
flowchart TD
    UserInput["User Query (CLI, API, or UI)"]
    CLI["CLI Controller (openbb-cli)"]
    API["FastAPI Router Layer"]
    Router["Domain Router (e.g., equity_router)"]
    CommandMap["CommandMap (mapping commands to handlers)"]
    ExecutionContext["ExecutionContext (runtime context)"]
    Fetcher["Fetcher (provider-specific)"]
    Provider["Provider (external API)"]
    RawData["Raw Data from Provider"]
    DataTransform["Data Transformation (Fetcher.transform_data)"]
    OBBject["OBBject (data container)"]
    DataFrame["Pandas DataFrame (via OBBject.to_dataframe())"]
    Chart["Chart Object (OBBject.chart)"]
    Widgets["widgets.json & Workspace Widgets"]

    UserInput --> CLI
    UserInput --> API
    CLI --> CommandMap
    API --> Router
    Router --> CommandMap
    CommandMap --> ExecutionContext
    ExecutionContext --> Fetcher
    Fetcher --> Provider
    Provider --> RawData
    RawData --> DataTransform
    DataTransform --> OBBject
    OBBject --> DataFrame
    OBBject --> Chart
    DataFrame --> Widgets
    Chart --> Widgets
```

**Explanation:**  
- User queries arrive via CLI or API interface.  
- Routers and command maps resolve to fetcher calls inside an execution context.  
- Fetchers use providers to fetch raw data.  
- Data is transformed and wrapped in `OBBject`s.  
- Resulting data and charts feed workspace widgets for presentation.

---

### 2. Fetcher Process: Query Transformation to Typed Results

Illustrates the fetcher lifecycle processing parameters into fully typed results:

```mermaid
flowchart TD
    InputParams["Input Parameters (dict)"]
    TransformQuery["Fetcher.transform_query(params)"]
    TypedQuery["Typed QueryParams"]
    ExtractData["Fetcher.extract_data(query, credentials)"]
    RawData["Raw Data"]
    StreamCheck{"Fetcher.is_streaming?"}
    StreamData["Fetcher.stream_data(query, data) (async iterator)"]
    TransformData["Fetcher.transform_data(query, data)"]
    FinalResult["Typed Data or AnnotatedResult"]

    InputParams --> TransformQuery --> TypedQuery --> ExtractData --> RawData --> StreamCheck
    StreamCheck -->|Yes| StreamData --> FinalResult
    StreamCheck -->|No| TransformData --> FinalResult
```

---

# Summary Table of Key Terms and Code References

| Term               | Description                                                                              | Key Classes/Files                                      |
|--------------------|------------------------------------------------------------------------------------------|-------------------------------------------------------|
| ODP                | Open Data Platform; core open-source data integration platform                           | `README.md`                                           |
| OBBject            | Core data container with results, charts, metadata                                      | `openbb_platform/core/openbb_core/app/model/obbject.py`                               |
| Fetcher            | Abstract data fetcher class handling query transform, extraction, transformation        | `openbb_platform/core/openbb_core/provider/abstract/fetcher.py`                        |
| Provider           | External data source abstraction interfacing with Fetchers                              | Via fetcher implementations                            |
| Router             | API or CLI domain routers exposing commands                                            | Implicit in system; referenced via `_route` in OBBject                                |
| QueryParams        | Typed input parameter classes for fetcher queries                                      | Generic typing in Fetcher                              |
| StandardParams     | Common parameter subsets across commands                                               | Conceptual, managed in parameter models               |
| ExtraParams        | Additional provider or command specific parameters                                     | Stored privately in OBBject                            |
| widgets.json       | Static configuration JSON listing workspace widgets                                   | Generated during package build                         |
| SSRM               | Standardized structured request model across domains and widgets                       | Conceptual in platform API                             |
| MCP                | Modular Chatbot Platform for AI-agent consumption                                     | Documented in consumption surfaces                     |
| CommandMap         | Command string to executable handler mapping                                           | CLI/API routing internally                             |
| ExecutionContext   | Execution state and parameter context                                                  | Command execution subsystem                            |
| obbject_registry   | Registry of OBBject classes for instantiation and retrieval                            | Conceptual across CLI/API                              |
| accessor           | Dynamic property accessors on OBBject                                                 | Registered in OBBject class                            |
| package builder    | Static build utilities generating the `obb` Python package                            | `build.py` and related                                |
| reference.json     | Static metadata file with command and parameter info                                  | Generated artifact                                    |
| .spec file         | Specification file defining CLI commands and endpoints                               | Used by dispatchers and codegen                        |
| dispatcher         | Command executor managing input dispatch to handlers                                 | CLI dispatch infrastructure                            |
| cassette           | HTTP interaction recordings for deterministic provider fetcher testing                | Testing strategy; used in cassette tests               |
| CIK                | Central Index Key from SEC filings                                                    | SEC provider domain                                   |
| XBRL               | XML business reporting language                                                      | SEC filings decoding                                  |
| Svensson curve     | Parametric yield curve model                                                          | Fixed income domain                                   |
| TTM                | Trailing twelve months financial metric                                              | Financial data modeling and calculations              |

---

**Sources:**  
README.md:18-34,  
openbb_platform/core/openbb_core/app/model/obbject.py:34-197,  
openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-167,  
openbb_platform/core/tests/app/model/test_obbject.py:17-206,  
openbb_platform/core/openbb_core/app/service/user_service.py:14-79

---

This glossary complements other pages in the developer documentation for deeper insight into system behaviors and facilitates efficient navigation throughout the codebase.