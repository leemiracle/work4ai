<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 4 System Architecture · fetched 2026-11-25 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/js/src/__tests__/extractUsage.test.ts](packages/js/src/__tests__/extractUsage.test.ts)
- [packages/js/src/data.ts](packages/js/src/data.ts)
- [packages/js/src/extractUsage.ts](packages/js/src/extractUsage.ts)
- [packages/python/genai_prices/types.py](packages/python/genai_prices/types.py)
- [tests/test_extract_usage.py](tests/test_extract_usage.py)
- [tests/test_price_calc.py](tests/test_price_calc.py)
- [tests/test_tiered_pricing.py](tests/test_tiered_pricing.py)

</details>



This document provides a technical overview of the `genai-prices` system architecture, explaining how the codebase is organized and how data flows from source files to distributed packages. It covers the monorepo structure, build pipeline, and relationships between core components.

For information about using the distributed packages, see [Usage Guide](#2). For details about the pricing data format and provider configurations, see [Data Structure and Providers](#3).

## Monorepo Structure and Core Components

The `genai-prices` system is organized as a multi-workspace monorepo. It separates the source of truth (YAML provider data) from the implementation logic in Python and JavaScript.

```mermaid
graph TB
    subgraph "Root Workspace"
        root["genai-prices-root<br/>pyproject.toml"]
    end
    
    subgraph "Data Management"
        prices["prices/<br/>Data Processing & Build"]
        providers["prices/providers/*.yml<br/>YAML Source of Truth"]
        data_json["prices/data.json<br/>Compiled Price Data"]
    end
    
    subgraph "Python Package [packages/python/]"
        py_pkg["genai_prices module"]
        py_types["genai_prices.types<br/>Core Type Definitions"]
        py_api["genai_prices.calc_price<br/>Price Calculation API"]
    end
    
    subgraph "JavaScript Package [packages/js/]"
        js_pkg["@pydantic/genai-prices"]
        js_data["packages/js/src/data.ts<br/>Generated Data Asset"]
        js_api["extractUsage() / calcPrice()"]
    end
    
    root --> prices
    root --> py_pkg
    root --> js_pkg
    
    providers --> data_json
    data_json --> py_pkg
    data_json --> js_data
    
    py_types --> py_api
    js_data --> js_api
```

The monorepo structure is managed by `uv`, with the Python package and data pipeline defined as workspace members. The JavaScript package resides in `packages/js/` and maintains parity with the Python implementation.

**Sources:** [README.md:18-26](), [packages/python/genai_prices/types.py:1-39](), [packages/js/src/data.ts:1-6]()

## Data Processing Architecture

The system implements a pipeline that transforms provider-specific YAML configurations into standardized JSON data. This data is then "baked" into the language-specific packages to ensure zero-latency lookups without requiring external API calls at runtime.

```mermaid
flowchart TD
    subgraph "Data Sources"
        yaml_files["Provider YAML Files<br/>prices/providers/*.yml"]
        external_sources["External Feeds<br/>Helicone, OpenRouter, LiteLLM"]
    end
    
    subgraph "Build System [prices/src/prices/]"
        validation["Schema Validation<br/>Pydantic Models"]
        compilation["Data Compilation<br/>build.py"]
    </div>
    
    subgraph "Generated Artifacts"
        full_json["prices/data.json<br/>Complete Dataset"]
        slim_json["prices/data_slim.json<br/>Optimized Dataset"]
    end
    
    subgraph "Package Injection"
        py_inject["genai_prices/data.py"]
        js_inject["packages/js/src/data.ts"]
    end
    
    yaml_files --> validation
    external_sources -.-> yaml_files
    validation --> compilation
    compilation --> full_json
    full_json --> slim_json
    
    full_json --> py_inject
    full_json --> js_inject
```

The core of the system is the data transformation. For example, the Anthropic provider configuration in `prices/providers/anthropic.yml` is compiled into the `Provider` structure seen in the JavaScript data asset [packages/js/src/data.ts:4-15]().

For details, see [Data Pipeline and Build System](#4.2).

**Sources:** [README.md:78-85](), [packages/js/src/data.ts:1-15](), [packages/python/genai_prices/types.py:61-78]()

## Core Pricing Engine Architecture

The pricing engine is designed to handle the complexities of modern LLM billing, including multi-modality (audio/vision), tiered pricing, and provider-specific response formats.

```mermaid
graph LR
    subgraph "Input Processing"
        raw_resp["Raw API Response<br/>(dict / object)"]
        extractor["UsageExtractor<br/>genai_prices.extract_usage"]
    end

    subgraph "Pricing Logic [ModelPrice.calc_price]"
        usage["Usage Object<br/>(input, output, cache)"]
        match["MatchLogic<br/>(starts_with, regex, etc.)"]
        tiered["TieredPrices<br/>(Cliff/Threshold Logic)"]
    end

    subgraph "Output"
        calc["PriceCalculation<br/>(Decimal values)"]
    end

    raw_resp --> extractor
    extractor --> usage
    usage --> match
    match --> tiered
    tiered --> calc
```

The `UsageExtractor` maps provider-specific fields (like Anthropic's `cache_creation_input_tokens`) to a standardized `Usage` internal model [packages/js/src/data.ts:20-45](). The engine then applies `MatchLogic` to find the correct `ModelPrice` and calculates the final cost using `TieredPrices` if applicable [packages/python/genai_prices/types.py:48-59]().

For details, see [Core Pricing Engine](#4.3).

**Sources:** [packages/python/genai_prices/types.py:97-118](), [packages/js/src/extractUsage.ts:9-46](), [tests/test_tiered_pricing.py:21-33]()

## Architecture Sub-pages

- **[Architecture Overview](#4.1)**: High-level system architecture showing the monorepo structure, data flow, and relationships between components.
- **[Data Pipeline and Build System](#4.2)**: Detailed explanation of how pricing data flows from provider YAML files through validation and compilation to generate packages.
- **[Core Pricing Engine](#4.3)**: Deep dive into the pricing calculation engine, covering `Usage` extraction, `MatchLogic`, and tiered pricing calculations.

---

