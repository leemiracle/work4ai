<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 2 Usage Guide · fetched 2026-11-25 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/js/README.md](packages/js/README.md)
- [packages/js/src/cli.ts](packages/js/src/cli.ts)
- [packages/js/src/index.ts](packages/js/src/index.ts)
- [packages/js/vite.config.ts](packages/js/vite.config.ts)
- [packages/python/README.md](packages/python/README.md)
- [packages/python/genai_prices/_cli.py](packages/python/genai_prices/_cli.py)
- [packages/python/genai_prices/_cli_impl.py](packages/python/genai_prices/_cli_impl.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This guide covers the different ways to consume pricing data from the `genai-prices` system. The system provides three primary interfaces for accessing LLM pricing information: a Python package, a JavaScript/TypeScript package, and direct JSON data access.

For detailed information about the underlying data structure, see [Pricing Data Format](#3.1). For understanding the internal system architecture, see [System Architecture](#4).

## Overview of Consumption Methods

The `genai-prices` system provides multiple interfaces for consuming pricing data, each optimized for different development environments.

### Primary Consumption Interfaces

```mermaid
graph TD
    subgraph "Data Sources"
        DS["prices/data.json"]
        DSL["prices/data_slim.json"]
    end

    subgraph "Python Ecosystem"
        PP["genai-prices (Python Package)"]
        PCLI["genai_prices._cli:cli"]
        PAPI["genai_prices:calc_price"]
        PEXT["genai_prices:extract_usage"]
    end

    subgraph "JavaScript Ecosystem"
        JP["@pydantic/genai-prices (JS Package)"]
        JCLI["packages/js/src/cli.ts"]
        JAPI["packages/js/src/index.ts:calcPrice"]
    end

    DS --> PP
    DS --> JP
    DS --> DIRECT["Direct JSON Access"]
    DSL --> DIRECT

    PP --> PCLI
    PP --> PAPI
    PP --> PEXT

    JP --> JCLI
    JP --> JAPI
```

Sources: [README.md:68-85](), [packages/python/genai_prices/_cli.py:31-37](), [packages/js/src/index.ts:1-4]()

### Data Format Options

The system provides two data format variants to optimize for different consumption patterns:

| File | Purpose | Size/Optimization |
|------|---------|-------------------|
| `data.json` | Complete dataset | Includes all models, full descriptions, and free models. [README.md:82]() |
| `data_slim.json` | Optimized variant | Long fields (descriptions) and free models removed for smaller footprint. [README.md:84]() |

Both formats include corresponding JSON Schema files (`data.schema.json` and `data_slim.schema.json`) for validation. [README.md:83-85]()

## Package-Based Access

### Python Integration

The Python package `genai-prices` provides a high-level API for calculating costs and extracting usage from provider responses.

**Key Components:**
- `calc_price`: Main function for calculating costs based on token counts. [packages/python/README.md:41-52]()
- `extract_usage`: Utility to parse standard provider response objects (e.g., Anthropic, OpenAI chat) into `Usage` objects. [packages/python/README.md:54-88]()
- `UpdatePrices`: A background manager that periodically syncs the latest pricing data from GitHub. [packages/python/README.md:90-125]()
- **CLI**: A rich command-line interface for listing models and testing calculations. [packages/python/README.md:140-168]()

For details, see [Python Package](#2.1).

### JavaScript/TypeScript Integration

The `@pydantic/genai-prices` package offers equivalent functionality for web and Node.js environments, distributed in both ESM and CJS formats. [packages/js/vite.config.ts:8-11]()

**Key Components:**
- `calcPrice`: Synchronous price calculation using bundled or updated data. [packages/js/README.md:7-27]()
- `updatePrices`: Logic for fetching the latest pricing data from remote sources. [packages/js/README.md:29-53]()
- **Provider Overrides**: Ability to pass custom `Provider` objects for models not yet in the catalog. [packages/js/README.md:68-93]()

For details, see [JavaScript Package](#2.2).

## Direct Data Access

For applications that need to avoid language-specific dependencies, the raw JSON files are the recommended integration point.

### Data Access Flow

```mermaid
graph LR
    URL["raw.githubusercontent.com/.../prices/data.json"]
    
    subgraph "Consumption Logic"
        FETCH["HTTP GET / Fetch"]
        VAL["JSON Schema Validation"]
        MATCH["Model Matching Logic"]
        CALC["Price Calculation"]
    end

    URL --> FETCH
    FETCH --> VAL
    VAL --> MATCH
    MATCH --> CALC
```

The system is designed so that the logic for matching model strings to pricing entries (using `equals`, `starts_with`, `regex`, etc.) is encoded in the data itself. [packages/js/README.md:54-61]()

For details, see [Direct Data Access](#2.3).

## Provider Coverage

The system currently supports over 30 providers and hundreds of models, including:
- **Major Providers**: OpenAI (68 models), Anthropic (18 models), Google (32 models). [README.md:35-64]()
- **Aggregators**: OpenRouter (583 models). [README.md:60]()
- **Cloud Providers**: AWS Bedrock (55 models), Azure (21 models). [README.md:37-38]()

### Advanced Pricing Features
The engine supports complex pricing scenarios that go beyond simple per-token rates:
- **Tiered Pricing**: Different rates based on context length (e.g., Gemini). [README.md:23]()
- **Temporal Pricing**: Historic prices and scheduled changes (e.g., o3 price updates). [README.md:21]()
- **Dynamic Pricing**: Off-peak rates (e.g., DeepSeek). [README.md:22]()

Sources: [README.md:18-65]()

## Accuracy and Limitations

Pricing data is provided as a best-effort estimate. Users should be aware of the following:
1. **Indicative Only**: Prices are not 100% accurate as providers do not offer machine-readable "source of truth" APIs. [README.md:94-102]()
2. **License**: The project is distributed under the MIT license; users are responsible for their own billing outcomes. [README.md:104]()
3. **Discrepancies**: The system includes tools for identifying discrepancies between different data sources. [README.md:24]()

Sources: [README.md:94-107]()

---

