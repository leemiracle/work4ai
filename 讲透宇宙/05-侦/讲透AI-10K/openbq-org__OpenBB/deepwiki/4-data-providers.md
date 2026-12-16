<!-- source: DeepWiki mcp.deepwiki.com · repo openbq-org/OpenBB · page 4 Data Providers · fetched 2026-11-19 -->

# Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/extensions/provider.json](assets/extensions/provider.json)
- [assets/scripts/generate_extension_data.py](assets/scripts/generate_extension_data.py)
- [openbb_platform/core/openbb_core/app/model/credentials.py](openbb_platform/core/openbb_core/app/model/credentials.py)
- [openbb_platform/core/openbb_core/app/service/auth_service.py](openbb_platform/core/openbb_core/app/service/auth_service.py)
- [openbb_platform/core/openbb_core/provider/abstract/provider.py](openbb_platform/core/openbb_core/provider/abstract/provider.py)
- [openbb_platform/core/openbb_core/provider/registry.py](openbb_platform/core/openbb_core/provider/registry.py)
- [openbb_platform/core/openbb_core/provider/standard_models/fred_series.py](openbb_platform/core/openbb_core/provider/standard_models/fred_series.py)
- [openbb_platform/core/tests/app/model/test_credentials.py](openbb_platform/core/tests/app/model/test_credentials.py)
- [openbb_platform/core/tests/app/test_extension_loader.py](openbb_platform/core/tests/app/test_extension_loader.py)
- [openbb_platform/core/tests/provider/test_registry.py](openbb_platform/core/tests/provider/test_registry.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/assets/apps.json](openbb_platform/providers/federal_reserve/openbb_federal_reserve/assets/apps.json)
- [openbb_platform/providers/federal_reserve/pyproject.toml](openbb_platform/providers/federal_reserve/pyproject.toml)
- [openbb_platform/providers/imf/openbb_imf/utils/constants.py](openbb_platform/providers/imf/openbb_imf/utils/constants.py)
- [openbb_platform/providers/imf/pyproject.toml](openbb_platform/providers/imf/pyproject.toml)
- [openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_port_volume_fetcher_urllib3_v2.yaml](openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_port_volume_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/nasdaq/pyproject.toml](openbb_platform/providers/nasdaq/pyproject.toml)

</details>



This section offers a high-level overview of the data provider architecture within the OpenBB Open Data Platform (ODP), specifically focusing on the `openbb_platform/providers` layer. Data providers serve as the bridge between external data sources and the OpenBB ecosystem by registering provider extensions, managing credentials, implementing data fetchers, and supporting robust cassette-based HTTP testing.

This page introduces core concepts such as the provider registration pattern, the credentials model that securely manages API keys, the definition and behavior of fetchers that retrieve and transform data, and the usage of HTTP cassette tests to ensure reliable integration and development. For deep technical details about individual data providers or domains, readers should follow the specific linked child pages which explore each provider family and their implementation.

---

## 4.1 Provider Registration Pattern

Providers in OpenBB are implemented as Python extensions following a consistent registration pattern. Each provider is encapsulated within a `Provider` class instance containing metadata, the list of supported fetchers, credentials requirements, and descriptive information.

The registry of providers is maintained via a **Registry** class that holds provider instances indexed by name. Providers are loaded dynamically from entry points discovered by the `ExtensionLoader` singleton. During loading, exceptions in a provider extension are caught and surfaced as warnings unless debug mode is active, ensuring errant providers do not break the overall system.

### Key Components:
- `Provider` class: Represents a single data provider with its metadata and fetchers.
- `Registry` & `RegistryLoader`: Maintains and loads the active set of providers.
- `ExtensionLoader`: Discovers installed provider extensions via Python entry points and plugins.

Providers are included in the registry as the `ExtensionLoader` iterates over `provider_objects` and calls `include_provider()`. This dynamic extension mechanism enables modular addition of new providers without modifying core platform code.

```mermaid
flowchart TD
    EP[Python Entry Points] --> EL[ExtensionLoader]
    EL --> PO[provider_objects: dict[str, Provider]]
    PO --> REG[Registry]
    REG --> Providers(["Provider Instances"])
```

- `ExtensionLoader` loads provider extensions from entry points.
- Providers are registered inside `Registry` by `RegistryLoader.from_extensions()`.
- The core platform queries the registry for available providers.

Sources: `openbb_platform/core/openbb_core/provider/registry.py:13-56`()

---

## 4.2 Credentials Management

Provider credentials (such as API keys) are managed globally via the `Credentials` Pydantic model, dynamically constructed from declared credential requirements in providers and extension objects.

### Credential Loading Flow:
- The `CredentialsLoader` class gathers required credentials from:
  - Registered providers (via `ProviderInterface().credentials`)
  - Extension objects (custom OBBject credentials)
- It merges credentials from:
  - The user settings file (`USER_SETTINGS_PATH`), if present
  - Environment variables with priority overrides (e.g., `FRED_API_KEY` environment variable overrides)
- The loader normalizes and de-duplicates credential keys and builds a Pydantic `Credentials` model enabling type-safe access.
- Unset credentials are overridden at runtime by environment variable values to facilitate secure and flexible configuration.

This secure credential framework uses Pydantic's `SecretStr` to handle sensitive API keys, serialization serializers for output safety, and enforces field aliases in uppercase based on environment variables.

The credential model is extensible and allows additional credentials beyond providers as needed.

```mermaid
flowchart TD
    Providers -->|declare credentials| CredentialsLoader[CredentialsLoader]
    OBBjects -->|declare credentials| CredentialsLoader
    CredentialsLoader --> UserSettings[User Settings File (credentials)]
    CredentialsLoader --> EnvVars[Environment Variables]
    CredentialsLoader --> CredentialsModel[Dynamic Credentials Model]
```

Sources: `openbb_platform/core/openbb_core/app/model/credentials.py:30-180`(),  
`openbb_platform/core/tests/app/model/test_credentials.py`()

---

## 4.3 Fetchers and Data Models

Fetchers are the functional units within each provider responsible for querying external APIs, transforming raw data, and returning typed domain models.

### Fetcher Abstractions:
- Each fetcher inherits from a generic `Fetcher` base class that:
  - Defines query parameter types combining validation and defaults.
  - Implements an asynchronous extraction method (`aextract_data`) to retrieve raw data.
  - Transforms this raw data into typed Pydantic data models for consumption.
- Standard data and query model classes (e.g., `FRED Series` model or `IMF Direction Of Trade`) provide strict typing and validation of API results.
- Providers bundle multiple fetchers keyed by functional purpose or API endpoint.

For example, the IMF provider implements many fetchers for different economic datasets, each with specific query parameters and well-defined data schemas. They validate parameters strictly, provide normalized country codes mapping, and may include helper utilities for constructing requests.

```mermaid
classDiagram
    class Provider {
        +name: str
        +fetcher_dict: dict[str, Fetcher]
    }
    class Fetcher {
        +transform_query(params: dict)
        +aextract_data(query, credentials)
        +transform_data(query, data)
    }
    class QueryParams
    class DataModel

    Provider --> Fetcher
    Fetcher --> QueryParams
    Fetcher --> DataModel
```

Sources:  
- `openbb_platform/providers/imf/openbb_imf/__init__.py:30-65`(),  
- `openbb_platform/providers/imf/openbb_imf/models/direction_of_trade.py:1-199`(),  
- `openbb_platform/core/openbb_core/provider/standard_models/fred_series.py`()

---

## 4.4 HTTP Cassette Testing for Fetchers

To ensure reliability and prevent excessive API hits during development and CI, fetchers are tested using recorded HTTP cassette playback.

- Tests use `pytest` markers such as `@pytest.mark.record_http` to record HTTP interactions into YAML cassette files on first run.
- Subsequent test runs replay these requests, enabling deterministic and offline testing.
- Cassette fixtures redact sensitive headers (like `User-Agent`) and support compressed response bodies.
- This strategy improves test robustness for providers with external dependencies and varying network conditions.

These HTTP cassette tests exist for various providers, especially complex ones such as IMF data fetchers, verifying that fetchers correctly transform real API responses into expected results.

Sources: `openbb_platform/providers/imf/tests/test_imf_fetchers.py`(),  
example cassette files in `openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/`

---

## Links to Child Pages

For detailed technical insights on specific data domain providers, please visit their dedicated pages:

- **4.1 SEC Provider** — Covers SEC filings ingestion, HTML parsing, company facts, and XBRL financial data extraction.
- **4.2 Macro Providers: FRED, Federal Reserve, OECD, IMF, ECB, BLS** — Describes macroeconomic providers, their complex fetcher models (series, search, release tables, FOMC documents), and metadata handling.
- **4.3 Market Providers: Nasdaq, CBOE, TMX, FINRA, CFTC, Deribit** — Details market data sources including quotes, screeners, options chains, OTC aggregates, COT reports, and bond prices.

These child pages delve into their respective fetchers, data models, authentication instructions, and integration nuances.

---

# Summary Diagram: Provider System Overview

```mermaid
flowchart TD
    subgraph NLS[Natural Language Space]
        PROVIDERS["Providers (e.g. IMF, FRED, SEC)"]
        CREDENTIALS["Credential Requirements (API keys, tokens)"]
        FETCHERS["Fetchers (APIs and data extraction)"]
        HTTP_TESTS["HTTP Cassette Tests (offline API replay)"]
    end

    subgraph CES[Code Entity Space]
        EP["EntryPoints (ExtensionLoader)"]
        PROV_OBJ["Provider Objects (Provider class instances)"]
        CRED_LOADER["CredentialsLoader (dynamic Credentials model)"]
        FETCHER_BASE["Fetcher Base Class"]
        FETCHER_IMPLS["Concrete Fetchers (e.g. ImfDirectionOfTradeFetcher)"]
        TESTS["pytest suite with cassettes"]
    end

    PROVIDERS -->|registered via| EP
    EP --> PROV_OBJ
    PROV_OBJ --> FETCHER_IMPLS
    CREDENTIALS --> CRED_LOADER
    FETCHERS --> FETCHER_BASE
    FETCHER_BASE --> FETCHER_IMPLS
    HTTP_TESTS --> TESTS
    CRED_LOADER --> CRED_LOADER
    FETCHER_IMPLS --> TESTS
```

---

# Summary

The OpenBB platform's data provider architecture revolves around a dynamic registration system, a robust and extensible credential management layer, modular and typed fetchers for each data source, and a disciplined approach to testing using recorded HTTP interactions. This architecture enables seamless integration of diverse financial and economic data providers while maintaining secure credentials handling and dependable API interaction.

For further provider implementation specifics, credential setup details, and domain-specific fetcher behavior, please consult the respective child pages listed above.

---

**Sources:**  
- `openbb_platform/core/openbb_core/provider/registry.py:13-56`  
- `openbb_platform/core/openbb_core/app/model/credentials.py:30-180`  
- `openbb_platform/core/tests/app/model/test_credentials.py`  
- `openbb_platform/providers/imf/openbb_imf/__init__.py:30-65`  
- `openbb_platform/providers/imf/openbb_imf/models/direction_of_trade.py:1-199`  
- `openbb_platform/core/openbb_core/provider/standard_models/fred_series.py`  
- `openbb_platform/providers/imf/tests/test_imf_fetchers.py`  
- `openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_direction_of_trade_fetcher_urllib3_v2.yaml`

---

