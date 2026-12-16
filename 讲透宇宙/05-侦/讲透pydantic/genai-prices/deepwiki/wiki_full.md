# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [packages/js/package.json](packages/js/package.json)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [prices/src/prices/inject_providers.py](prices/src/prices/inject_providers.py)
- [uprev.sh](uprev.sh)
- [uv.lock](uv.lock)

</details>



This document provides an introduction to the **genai-prices** project, a comprehensive system for managing and distributing Large Language Model (LLM) pricing information across multiple providers and formats. This overview covers the project's purpose, architecture, key features, and distribution methods.

For detailed usage instructions, see [Usage Guide](#2). For information about the internal data structures and provider configurations, see [Data Structure and Providers](#3). For development and contribution guidelines, see [Development Guide](#5).

## Purpose and Scope

The **genai-prices** project solves the problem of accurately calculating costs for LLM API calls across different providers. Model providers do not provide standardized pricing information in machine-readable formats, making it difficult for developers to estimate costs or compare providers programmatically.

The system addresses this by:

- Maintaining a centralized database of pricing information for 30+ providers covering 1,100+ models [README.md:35-64]().
- Providing advanced matching logic for model and provider identification [README.md:20]().
- Supporting complex pricing scenarios including tiered pricing, historic prices, and variable daily rates [README.md:21-23]().
- Distributing pricing data through multiple channels: Python packages, JavaScript packages, CLI tools, and raw JSON files [README.md:70-85]().

**Warning**: As noted in the project documentation, these prices are best-effort estimates and should not be considered 100% accurate due to the lack of standardized pricing APIs from model providers [README.md:94-103]().

Sources: [README.md:14-27](), [README.md:31-66](), [README.md:94-107]()

## System Architecture Overview

The genai-prices system follows a data pipeline architecture that transforms provider-specific pricing information into standardized, consumable formats.

### High-Level Data Flow

The following diagram illustrates how raw YAML configurations are transformed into distributed packages and JSON files.

**Diagram: Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        YAML["Provider YAML Files<br/>'prices/providers/*.yml'"]
    end

    subgraph "Code Entity Space (Build Pipeline)"
        VALIDATE["'prices/src/prices/'<br/>Validation Logic"]
        INJECT["'inject_providers()'<br/>'prices/src/prices/inject_providers.py'"]
        BUILD["'build.py' / 'make build-prices'"]
    end

    subgraph "Artifact Space"
        DATA_JSON["'prices/data.json'<br/>Full Dataset"]
        SLIM_JSON["'prices/data_slim.json'<br/>Slim Dataset"]
        SCHEMA["'prices/data.schema.json'<br/>JSON Schema"]
    end

    subgraph "Package Space"
        PY_PKG["'packages/python/'<br/>'genai-prices' (PyPI)"]
        JS_PKG["'packages/js/'<br/>'@pydantic/genai-prices' (npm)"]
    end

    YAML --> VALIDATE
    VALIDATE --> BUILD
    BUILD --> DATA_JSON
    BUILD --> SLIM_JSON
    BUILD --> SCHEMA
    INJECT --> YAML
    
    DATA_JSON --> PY_PKG
    DATA_JSON --> JS_PKG
```

Sources: [README.md:80-85](), [CLAUDE.md:14-31](), [prices/src/prices/inject_providers.py:9-25]()

### Monorepo Structure

The project is organized as a monorepo containing the data source, the build tools, and the client libraries for different ecosystems.

**Diagram: Repository Organization**
```mermaid
graph TB
    ROOT["'genai-prices/'<br/>Repository Root"] --> PRICES["'prices/'<br/>Data & Pipeline"]
    ROOT --> PKG_PY["'packages/python/'<br/>Python Package"]
    ROOT --> PKG_JS["'packages/js/'<br/>JavaScript Package"]
    ROOT --> TESTS["'tests/'<br/>Test Suite"]

    subgraph "Data Management"
        PRICES --> PROV["'providers/'<br/>YAML Configs"]
        PRICES --> SRC["'src/prices/'<br/>Python Build Tools"]
    end

    subgraph "Python Package Entities"
        PKG_PY --> PYPROJ["'pyproject.toml'"]
        PKG_PY --> PY_CLI["'genai_prices._cli:cli'"]
    end

    subgraph "JS Package Entities"
        PKG_JS --> PKG_JSON["'package.json'"]
        PKG_JS --> JS_CLI["'dist/cli.js'"]
    end
```

The monorepo uses `uv` for Python workspace management [uv.lock:13-18]() and `npm` workspaces for JavaScript [package-lock.json:11-13]().

Sources: [uv.lock:13-18](), [package-lock.json:6-17](), [packages/python/pyproject.toml:48-49](), [packages/js/package.json:41-43]()

## Key Features and Capabilities

### Advanced Model Matching
The system implements sophisticated logic for matching model and provider identifiers to maximize accuracy when calculating prices for API calls. This addresses the challenge of inconsistent naming conventions across different providers [README.md:20]().

### Complex Pricing Models
The system supports multiple pricing scenarios:
- **Tiered pricing**: Different rates for large context windows, such as Gemini models [README.md:23]().
- **Historic prices**: Tracking price changes over time, such as `o3` model price updates [README.md:21]().
- **Variable daily pricing**: Support for off-peak pricing, such as DeepSeek models [README.md:22]().

### Provider Coverage
Currently supports 30+ providers with detailed coverage, including:
- **OpenRouter**: 583 models [README.md:60]()
- **Together AI**: 72 models [README.md:63]()
- **OpenAI**: 68 models [README.md:59]()
- **AWS Bedrock**: 55 models [README.md:37]()
- **Google**: 32 models [README.md:43]()
- **Anthropic**: 18 models [README.md:35]()

Sources: [README.md:18-24](), [README.md:35-64]()

## Distribution Formats

### Python Package
The `genai-prices` package provides programmatic access to pricing data. It includes a CLI tool for command-line price calculations, defined in `genai_prices._cli:cli` [packages/python/pyproject.toml:49]().

### JavaScript/TypeScript Package  
The `@pydantic/genai-prices` package offers the same functionality for JavaScript and TypeScript projects, with full type definitions and both ESM and CommonJS support [packages/js/package.json:7-9]().

### Direct Data Access
Raw pricing data is available in standardized JSON formats:
- `prices/data.json`: Complete pricing database with all model information [README.md:82]().
- `prices/data_slim.json`: Optimized version with descriptions and free models removed [README.md:84]().
- Corresponding JSON Schema files for validation [README.md:83-85]().

### Command Line Interface
Both Python and JavaScript packages include CLI tools that provide functionality for price calculations and model lookups [README.md:70-77]().

Sources: [README.md:80-85](), [packages/python/pyproject.toml:48-50](), [packages/js/package.json:41-43]()

## Quality Assurance and Data Accuracy

The system implements multiple layers of quality assurance:

### Automated Validation
All pricing data undergoes validation through Pydantic models and JSON Schema validation during the build process [CLAUDE.md:55]().

### Cross-Source Verification  
The system includes price discrepancy detection that compares pricing data against external sources like Helicone, OpenRouter, and LiteLLM to identify potential inaccuracies [README.md:24](), [CLAUDE.md:67-68]().

### Continuous Integration
A comprehensive CI/CD pipeline ensures code quality and data consistency across Python versions 3.9 through 3.13 [packages/python/pyproject.toml:19-23]().

Sources: [README.md:24](), [CLAUDE.md:55-69](), [packages/python/pyproject.toml:19-23]()

---

# Page: Usage Guide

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

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/python/README.md](packages/python/README.md)
- [packages/python/genai_prices/__init__.py](packages/python/genai_prices/__init__.py)
- [packages/python/genai_prices/_cli.py](packages/python/genai_prices/_cli.py)
- [packages/python/genai_prices/_cli_impl.py](packages/python/genai_prices/_cli_impl.py)
- [packages/python/genai_prices/data.py](packages/python/genai_prices/data.py)
- [packages/python/genai_prices/update_prices.py](packages/python/genai_prices/update_prices.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_custom_prices.py](tests/test_custom_prices.py)
- [tests/test_provider_matching.py](tests/test_provider_matching.py)
- [tests/test_update_prices.py](tests/test_update_prices.py)

</details>



This document covers the `genai-prices` Python package, which provides programmatic access to LLM pricing data through a comprehensive API. It includes functions for price calculation, usage extraction from API responses, automatic price updates, and a command-line interface.

For information about the JavaScript/TypeScript package, see [JavaScript Package](2.2). For direct JSON data access, see [Direct Data Access](2.3).

## Installation and Basic Usage

The Python package can be installed using modern Python package managers:

```bash
uv add genai-prices
```

Or with traditional pip:

```bash
pip install genai-prices
```

The package provides two primary functions for price calculation:

```python
from genai_prices import Usage, calc_price, extract_usage

# Direct price calculation
price = calc_price(
    Usage(input_tokens=1000, output_tokens=100),
    model_ref='gpt-4o',
    provider_id='openai'
)

# Usage extraction from API responses
response_data = {
    'model': 'claude-3-5-sonnet-20240620',
    'usage': {
        'input_tokens': 504, 
        'output_tokens': 97
    }
}
extracted = extract_usage(response_data, provider_id='anthropic')
price = extracted.calc_price()
print(f"Total: ${price.total_price}")
```

Sources: [packages/python/README.md:19-33](), [packages/python/README.md:41-74]()

## Core API Components

### Price Calculation Architecture

The `calc_price` function is the primary entry point, delegating to a `DataSnapshot` which contains the registry of providers and models.

```mermaid
graph TB
    subgraph "Core Functions [genai_prices/__init__.py]"
        calc_price["calc_price()"]
        extract_usage["extract_usage()"]
    end
    
    subgraph "Data Snapshot [genai_prices/data_snapshot.py]"
        get_snapshot["get_snapshot()"]
        DataSnapshot["DataSnapshot class"]
    end
    
    subgraph "Data Source [genai_prices/data.py]"
        providers_list["providers: list[Provider]"]
    end
    
    subgraph "Data Types [genai_prices/types.py]"
        Usage["Usage class"]
        ModelPrice["ModelPrice class"]
        Provider["Provider class"]
        ModelInfo["ModelInfo class"]
    end
    
    subgraph "Output [genai_prices/types.py]"
        PriceCalculation["PriceCalculation"]
        ExtractedUsage["ExtractedUsage"]
    end
    
    calc_price --> get_snapshot
    get_snapshot --> DataSnapshot
    DataSnapshot --> providers_list
    
    calc_price -- "uses" --> Usage
    calc_price -- "returns" --> PriceCalculation
    
    extract_usage --> get_snapshot
    extract_usage -- "returns" --> ExtractedUsage
    ExtractedUsage -- "calls" --> calc_price
    
    providers_list --> Provider
    Provider --> ModelInfo
    ModelInfo --> ModelPrice
```

Sources: [packages/python/genai_prices/__init__.py:35-58](), [packages/python/genai_prices/__init__.py:73-94](), [packages/python/genai_prices/data.py:10-11](), [packages/python/genai_prices/update_prices.py:165-165]()

### Usage Data Structure

The `Usage` class (and the `AbstractUsage` protocol) represents token consumption across different modalities and caching states:

| Field | Type | Description |
|-------|------|-------------|
| `input_tokens` | `int \| None` | Text input/prompt tokens |
| `output_tokens` | `int \| None` | Text output/completion tokens |
| `cache_write_tokens` | `int \| None` | Tokens written to cache (e.g., Anthropic cache creation) |
| `cache_read_tokens` | `int \| None` | Tokens read from cache |
| `input_audio_tokens` | `int \| None` | Audio input tokens (modality specific) |
| `output_audio_tokens` | `int \| None` | Audio output tokens |
| `cache_audio_read_tokens` | `int \| None` | Audio tokens read from cache |
| `requests` | `int \| None` | Request count (defaults to 1 for per-request pricing) |

Sources: [packages/python/genai_prices/__init__.py:8-8](), [packages/python/genai_prices/_cli_impl.py:146-180](), [tests/test_custom_prices.py:76-92]()

### Provider and Model Registry

The registry is defined in `genai_prices.data.providers`. It contains a list of `Provider` objects, each with their own model matching logic and usage extractors.

```mermaid
graph LR
    subgraph "Registry [genai_prices/data.py]"
        providers["providers: list[Provider]"]
    end
    
    subgraph "Provider Entity"
        P["Provider"]
        P_id["id: ProviderID"]
        P_match["provider_match: Clause"]
        P_extractors["extractors: list[UsageExtractor]"]
    end
    
    subgraph "Model Entity"
        M["ModelInfo"]
        M_id["id: str"]
        M_match["match: Clause"]
        M_prices["prices: ModelPrice"]
    end
    
    subgraph "Price Entity"
        MP["ModelPrice"]
        MP_in["input_mtok: Decimal"]
        MP_out["output_mtok: Decimal"]
        MP_tiers["tiered: TieredPrices | None"]
    end
    
    providers --> P
    P --> P_id
    P --> P_match
    P --> P_extractors
    P --> M
    M --> M_id
    M --> M_match
    M --> M_prices
    M_prices --> MP
    MP --> MP_in
    MP --> MP_out
```

Sources: [packages/python/genai_prices/data.py:10-44](), [packages/python/genai_prices/data.py:45-109](), [tests/test_provider_matching.py:10-20]()

### Usage Extraction System

The `extract_usage()` function parses raw API response dictionaries. It uses `UsageExtractor` definitions to find the model name and token counts based on the `api_flavor` (e.g., OpenAI's `chat` vs `default`).

```python
# OpenAI Chat API flavor extraction
response_data = {
    'model': 'gpt-4o',
    'usage': {'prompt_tokens': 100, 'completion_tokens': 200}
}
extracted = extract_usage(response_data, provider_id='openai', api_flavor='chat')
# extracted.usage contains Usage(input_tokens=100, output_tokens=200)
# extracted.model_ref contains 'gpt-4o'
```

Sources: [packages/python/genai_prices/__init__.py:73-94](), [packages/python/genai_prices/data.py:34-44](), [packages/python/README.md:79-88]()

## Command-Line Interface

The package includes a CLI tool for listing available models and calculating prices from the terminal.

### CLI Usage Examples

**List all models for a provider:**
```bash
genai-prices list deepseek
```

**Calculate price for specific usage:**
```bash
genai-prices calc --input-tokens 1000 --output-tokens 500 openai:gpt-4o claude-3-5-sonnet
```

**Calculate with historical pricing:**
```bash
genai-prices calc --input-tokens 10000 --timestamp 2025-06-01 o3
```

Sources: [packages/python/README.md:140-167](), [tests/test_cli.py:122-134](), [tests/test_cli.py:181-192]()

### CLI Architecture

The CLI is split into a lightweight entry point (`_cli.py`) and a heavy implementation (`_cli_impl.py`) to avoid loading dependencies like `rich` or `pydantic-settings` unless the CLI is actually invoked.

```mermaid
graph TD
    subgraph "Entry Point [_cli.py]"
        cli["cli()"]
        load_impl["_load_impl()"]
    end
    
    subgraph "Implementation [_cli_impl.py]"
        cli_logic["cli_logic()"]
        CalcCLI["CalcCLI (Settings)"]
        ListCLI["ListCLI (Settings)"]
        render_calc["_render_calc_error()"]
    end
    
    cli --> load_impl
    load_impl --> cli_logic
    cli_logic --> CalcCLI
    cli_logic --> ListCLI
```

Sources: [packages/python/genai_prices/_cli.py:20-37](), [packages/python/genai_prices/_cli_impl.py:114-181](), [packages/python/genai_prices/_cli_impl.py:183-191]()

## Automatic Price Updates

### UpdatePrices Mechanism

LLM prices change frequently. The `UpdatePrices` class allows the package to download the latest `data.json` from the GitHub repository in the background.

```python
from genai_prices import UpdatePrices, calc_price, Usage

# Background update every hour (default)
with UpdatePrices() as updater:
    updater.wait()  # Block until the first update finishes
    p = calc_price(Usage(input_tokens=1000), 'gpt-4o')
```

- **URL**: `https://raw.githubusercontent.com/pydantic/genai-prices/refs/heads/main/prices/data.json`
- **Interval**: Defaults to 3600 seconds (1 hour).
- **Thread**: Uses a daemon thread named `genai_prices:update`.

Sources: [packages/python/genai_prices/update_prices.py:21-22](), [packages/python/genai_prices/update_prices.py:52-67](), [packages/python/genai_prices/update_prices.py:90-91](), [packages/python/README.md:104-113]()

### Waiting for Updates

You can wait for prices to be ready without holding the `UpdatePrices` instance:

```python
from genai_prices import wait_prices_updated_sync, wait_prices_updated_async

# Synchronous wait
wait_prices_updated_sync(timeout=10)

# Asynchronous wait
await wait_prices_updated_async(timeout=10)
```

Sources: [packages/python/genai_prices/update_prices.py:25-48](), [packages/python/README.md:129-138]()

### Custom Price Snapshots

For testing or private deployments, you can provide a custom `DataSnapshot` or subclass `UpdatePrices` to fetch data from a different source.

```python
class MyPrivatePrices(UpdatePrices):
    def fetch(self):
        # Fetch from internal API instead of GitHub
        ...
        return DataSnapshot(providers=my_custom_list)
```

Sources: [packages/python/genai_prices/update_prices.py:159-165](), [tests/test_custom_prices.py:26-54]()

---

# Page: JavaScript Package

# JavaScript Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [packages/js/README.md](packages/js/README.md)
- [packages/js/package.json](packages/js/package.json)
- [packages/js/src/__tests__/calcPrice.test.ts](packages/js/src/__tests__/calcPrice.test.ts)
- [packages/js/src/__tests__/matcher.test.ts](packages/js/src/__tests__/matcher.test.ts)
- [packages/js/src/__tests__/tieredPricing.test.ts](packages/js/src/__tests__/tieredPricing.test.ts)
- [packages/js/src/api.ts](packages/js/src/api.ts)
- [packages/js/src/cli.ts](packages/js/src/cli.ts)
- [packages/js/src/index.ts](packages/js/src/index.ts)
- [packages/js/src/types.ts](packages/js/src/types.ts)
- [packages/js/vite.config.ts](packages/js/vite.config.ts)
- [packages/python/genai_prices/data_snapshot.py](packages/python/genai_prices/data_snapshot.py)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [prices/src/prices/prices_types.py](prices/src/prices/prices_types.py)
- [uprev.sh](uprev.sh)
- [uv.lock](uv.lock)

</details>



This document covers the `@pydantic/genai-prices` JavaScript/TypeScript package, which provides programmatic access to LLM pricing data and calculations for Node.js and browser environments. The package includes API functions for price calculations, support for periodic data updates, and a command-line interface.

## Package Overview

The JavaScript package is distributed as `@pydantic/genai-prices` on npm and provides TypeScript-first interfaces. It supports both CommonJS and ES module formats, ensuring compatibility across modern and legacy JavaScript runtimes.

**Package Structure and Exports**

```mermaid
graph TB
    subgraph "Package Build Output"
        A["dist/index.js"] --> B["ES Module Export"]
        C["dist/index.cjs"] --> D["CommonJS Export"]
        E["dist/index.d.ts"] --> F["TypeScript Definitions (ESM)"]
        G["dist/index.d.cts"] --> H["TypeScript Definitions (CJS)"]
        I["dist/cli.js"] --> J["CLI Binary"]
    end
    
    subgraph "Package Entry Points"
        K["@pydantic/genai-prices"] --> A
        K --> C
        K --> E
        K --> G
        L["genai-prices (CLI)"] --> I
    end
    
    subgraph "Source Entities"
        M["src/index.ts"] --> A
        M --> C
        N["src/cli.ts"] --> I
        O["src/api.ts"] --> M
        P["src/engine.ts"] --> O
        Q["src/data.ts"] --> O
    end
```
Sources: [packages/js/package.json:29-43](), [packages/js/package.json:7-9]()

## Installation and API Usage

The package requires Node.js 20 or higher.

```bash
npm install @pydantic/genai-prices
```

### Core API Functions

The primary entry point for price calculation is the `calcPrice` function.

| Function | Description |
| --- | --- |
| `calcPrice(usage, modelId, options?)` | Synchronously calculates the price based on provided usage and model identifier. |
| `updatePrices(factory)` | Configures a mechanism to update pricing data from a remote source. |
| `waitForUpdate()` | Returns a promise that resolves when the latest pricing data has been fetched. |
| `findProvider(options)` | Searches the registry for a provider matching specific criteria. |

**Usage Example:**
```typescript
import { calcPrice } from '@pydantic/genai-prices';

const usage = { input_tokens: 1000, output_tokens: 500 };
const result = calcPrice(usage, 'gpt-4o', { providerId: 'openai' });

if (result) {
  console.log(`Total cost: $${result.total_price}`);
}
```
Sources: [packages/js/src/api.ts:56-88](), [packages/js/src/api.ts:44-50](), [packages/js/package.json:84-86]()

## Implementation Detail: Price Calculation

The calculation engine maps `Usage` objects to `ModelPrice` definitions, handling multi-modality (audio), prompt caching, and tiered pricing structures.

**Calculation Logic Flow**

```mermaid
flowchart TD
    subgraph "calcPrice(usage, modelId, options)"
        A["Normalize modelId"] --> B["matchProvider()"]
        B --> C["matchModelWithFallback()"]
        C --> D["getActiveModelPrice(timestamp)"]
        D --> E["calcPriceInternal(usage, modelPrice)"]
    end

    subgraph "calcPriceInternal Logic"
        E --> F["Calculate Input Price"]
        E --> G["Calculate Output Price"]
        F --> H["Sum: input, cache_read, cache_write, input_audio"]
        G --> I["Sum: output, output_audio"]
        H --> J["Handle TieredPrices (Threshold/Cliff)"]
        I --> K["Add requests_kcount to Total"]
        J --> L["Final PriceCalculationResult"]
        K --> L
    end
```
Sources: [packages/js/src/api.ts:56-88](), [packages/js/src/engine.ts:5-150](), [packages/js/src/types.ts:115-129]()

### Tiered Pricing
The engine supports "cliff" pricing where the price per unit changes for the entire volume once a threshold is crossed. This is implemented in the `TieredPrices` class which sorts tiers by their `start` threshold.
Sources: [packages/js/src/types.ts:16-25](), [packages/js/src/__tests__/calcPrice.test.ts:99-124]()

## Data Management and Browser Usage

By default, the package uses `embeddedData` bundled at build time. For long-running applications or browser environments, `updatePrices` allows fetching the latest `data.json` from the GitHub repository.

**Data Flow with Auto-Update**

```mermaid
sequenceDiagram
    participant App as Consumer Application
    participant API as api.ts (calcPrice)
    participant Update as updatePrices Factory
    participant Remote as GitHub (data.json)

    App->>API: calcPrice()
    Note over API: Uses bundled data
    App->>Update: updatePrices(myFactory)
    Update->>Remote: Fetch latest JSON
    Remote-->>Update: Provider[]
    Update->>API: setProviderData(data)
    Note over API: Future calcPrice() uses new data
    App->>API: waitForUpdate()
    API-->>App: Promise resolved
```
Sources: [packages/js/src/api.ts:14-37](), [packages/js/src/api.ts:52-54](), [packages/js/src/types.ts:142-146]()

## Command Line Interface (CLI)

The package provides a binary `genai-prices` built via `vite.config-cli.ts`.

**Common Commands:**
- `genai-prices calc <model> [options]`: Calculate price for specific token counts.
- `genai-prices list [provider]`: List all supported models and their pricing.

**Example:**
```bash
npx @pydantic/genai-prices calc gpt-4o --input-tokens 1000 --output-tokens 500 --provider-id openai
```
Sources: [packages/js/package.json:41-43](), [packages/js/README.md:142-174]()

## Build Configuration

The package uses Vite to produce a dual-format build (ESM and CJS) and generates TypeScript declarations.

| File | Role |
| --- | --- |
| `vite.config.ts` | Main library build; configures `rollupOptions` for `index.js` and `index.cjs`. |
| `vite.config-cli.ts` | Specialized config for the CLI tool, targeting Node.js environments. |
| `package.json` | Defines `exports` map for subpath resolution and `bin` for CLI. |

Sources: [packages/js/vite.config.ts:5-42](), [packages/js/package.json:29-43]()

---

# Page: Direct Data Access

# Direct Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prices/data.json](prices/data.json)
- [prices/data.schema.json](prices/data.schema.json)
- [prices/data_slim.json](prices/data_slim.json)
- [prices/data_slim.schema.json](prices/data_slim.schema.json)
- [prices/providers/.schema.json](prices/providers/.schema.json)

</details>



## Purpose and Scope

This document explains how to consume LLM pricing data directly from the compiled JSON files provided by the `genai-prices` project. This approach bypasses the language-specific packages (Python/JS) and provides raw access to the underlying data structures for custom implementations, data analysis, or integration into other languages.

For programmatic usage through language-specific APIs, see [Python Package](2.1) and [JavaScript Package](2.2). For understanding the internal build logic, see [Data Pipeline and Build System](4.2).

## Data File Locations

The `genai-prices` system generates two main JSON data files that are available at stable paths within the repository. These files are the result of the build pipeline which compiles over 30 provider YAML configurations into unified datasets.

```mermaid
graph TB
    subgraph "genai-prices Repository"
        A["prices/data.json<br/>Complete dataset"]
        B["prices/data_slim.json<br/>Optimized variant"]
        C["prices/data.schema.json<br/>Full Schema"]
        D["prices/data_slim.schema.json<br/>Slim Schema"]
    end
    
    subgraph "Access Methods"
        E["Direct File Download<br/>Raw JSON consumption"]
        F["HTTP/HTTPS Access<br/>GitHub/CDN endpoints"]
        G["Local File System<br/>Cloned repository"]
    end
    
    subgraph "Data Consumers"
        H["Custom Applications<br/>Direct JSON parsing"]
        I["Data Analysis Tools<br/>Pandas, R, etc."]
        J["Integration Scripts<br/>CI/CD pipelines"]
    end
    
    A --> E
    B --> E
    A --> F
    B --> F
    A --> G
    B --> G
    
    C -.-> A
    D -.-> B
    
    E --> H
    F --> H
    G --> H
    E --> I
    F --> I
    G --> I
```

**Available Files:**
- **Full Dataset**: `prices/data.json` - Contains all prices, descriptions, and metadata. [prices/data.json:1-258868]()
- **Slim Dataset**: `prices/data_slim.json` - Optimized version with long fields like descriptions and free models removed to reduce payload size. [prices/data_slim.json:1-188029]()
- **Schemas**: JSON Schemas are provided for both files to facilitate validation in custom tools. [prices/data.schema.json:1-16923](), [prices/data_slim.schema.json:1-15334]()

Sources: [README.md:80-85](), [prices/data.json:1](), [prices/data_slim.json:1]()

## JSON Data Structure

The pricing data is an array of provider objects. Each provider contains a list of models, each with its own matching logic and pricing structures.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Provider["Provider Object"]
        ModelInfo["ModelInfo Object"]
        ModelPrice["ModelPrice Object"]
        MatchLogic["Match Logic"]
    end

    subgraph "System Concepts"
        P_ID["provider.id"]
        M_ID["model.id"]
        M_MATCH["match rules"]
        P_RATE["mtok rates"]
    end

    Provider -->|"contains"| ModelInfo
    ModelInfo -->|"contains"| ModelPrice
    ModelInfo -->|"uses"| MatchLogic
    
    Provider -.-> P_ID
    ModelInfo -.-> M_ID
    MatchLogic -.-> M_MATCH
    ModelPrice -.-> P_RATE
```

### Provider Schema
Each provider object includes:
- `id`: Unique identifier (e.g., `openai`, `anthropic`). [prices/data.json:1]()
- `api_pattern`: A regex pattern to match the API endpoint URL. [prices/data.json:1]()
- `extractors`: Configurations for pulling usage data from API responses. [prices/data.json:6-18]()
- `models`: An array of `ModelInfo` objects. [prices/data.json:19]()

### Model Schema
Each model entry includes:
- `id`: Unique identifier for the model. [prices/data.json:20]()
- `match`: Logic for matching this model to API request identifiers (e.g., `gpt-4o`). [prices/data.json:22]()
- `context_window`: Maximum token limit. [prices/data.json:23]()
- `prices`: Either a single `ModelPrice` object or an array of `ConditionalPrice` objects for historical/temporal pricing. [prices/data.json:24](), [prices/data.schema.json:201-225]()

Sources: [prices/data.json:1-24](), [prices/data.schema.json:226-275](), [prices/providers/.schema.json:226-275]()

## Data Formats Comparison

| Feature | `data.json` | `data_slim.json` |
|---------|-------------|------------------|
| **File Size** | Complete dataset (~250KB+) | Reduced (~180KB+) |
| **Model Descriptions** | Included [prices/data.json:21]() | Removed [prices/data_slim.json:15]() |
| **Free Models** | Included | Often filtered out |
| **Usage Extractors** | Included [prices/data.json:6]() | Included [prices/data_slim.json:6]() |
| **Primary Use Case** | Full API integration, UI displays | Client-side/Browser usage, low-bandwidth |

Sources: [README.md:82-85](), [prices/data.json:1](), [prices/data_slim.json:1]()

## Pricing Logic and Units

Prices are standardized to **USD per 1 million tokens (mtok)**. The schema supports several pricing dimensions:

- `input_mtok`: Cost for prompt tokens. [prices/data.json:24]()
- `output_mtok`: Cost for completion tokens. [prices/data.json:24]()
- `cache_read_mtok`: Cost for tokens read from cache (e.g., Anthropic, OpenAI). [prices/data.json:29]()
- `cache_write_mtok`: Cost for tokens written to cache. [prices/data.json:29]()

### Tiered and Conditional Pricing
The schema supports complex pricing scenarios:
1. **Tiered Pricing**: Prices that change based on volume (e.g., Gemini's large context tiers). [prices/data.json:109-122]()
2. **Conditional Pricing**: Prices that change based on a `start_date` or `start_time` (e.g., DeepSeek off-peak pricing). [prices/providers/.schema.json:199-225]()

```mermaid
graph TD
    subgraph "Pricing Evaluation"
        A["Request Date/Time"]
        B["Token Count"]
    end
    
    subgraph "Logic Flow"
        C{"Is Conditional?"}
        D{"Is Tiered?"}
        E["Select Active Price"]
        F["Apply Base + Tier Rate"]
    end
    
    A --> C
    C -- Yes --> E
    E --> D
    C -- No --> D
    D -- Yes --> F
    B --> F
    D -- No --> G["Standard Rate"]
```

Sources: [prices/data.json:109-122](), [prices/providers/.schema.json:199-225](), [prices/data.schema.json:269-275]()

## Model Matching Logic

Direct consumers must implement the matching engine to correctly identify models from API strings. The `match` field uses a recursive boolean logic structure:

- `equals`: Exact string match. [prices/providers/.schema.json:117-130]()
- `starts_with`: Prefix match. [prices/providers/.schema.json:185-198]()
- `contains`: Substring match. [prices/providers/.schema.json:89-102]()
- `regex`: Regular expression match. [prices/providers/.schema.json:170-184]()
- `or` / `and`: Logical groupings. [prices/providers/.schema.json:50-88](), [prices/providers/.schema.json:131-169]()

**Example Match Object:**
```json
"match": {
  "or": [
    {"starts_with": "claude-3-5-sonnet"},
    {"starts_with": "claude-3.5-sonnet"}
  ]
}
```
Sources: [prices/data.json:33](), [prices/providers/.schema.json:3-198]()

## Usage Extractors

To automate price calculation, the data includes `extractors` which map provider-specific API response fields to standard token categories.

| Field | Description |
|-------|-------------|
| `api_flavor` | The style of API (e.g., `chat` for OpenAI-like, `anthropic`). [prices/data.json:13]() |
| `root` | The key in the JSON response containing usage (e.g., `usage`). [prices/data.json:13]() |
| `mappings` | Array of `path` (API field) to `dest` (standard field) links. [prices/data.json:14-17]() |

**Standard Destinations (`dest`):**
- `input_tokens`
- `output_tokens`
- `cache_read_tokens`
- `cache_write_tokens`

Sources: [prices/data.json:6-18](), [prices/data.schema.json:330-360]()

---

# Page: Data Structure and Providers

# Data Structure and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prices/data.json](prices/data.json)
- [prices/data.schema.json](prices/data.schema.json)
- [prices/data_slim.json](prices/data_slim.json)
- [prices/data_slim.schema.json](prices/data_slim.schema.json)
- [prices/providers/.schema.json](prices/providers/.schema.json)

</details>



This document explains the core data structures used to represent LLM pricing information and how provider configurations are organized within the `genai-prices` system. It covers the JSON schema for pricing data, YAML-based provider configurations, model matching logic, and the various pricing structures supported.

For information about consuming this data through APIs, see [Usage Guide](#2). For details about the build pipeline that transforms YAML to JSON, see [Data Pipeline and Build System](#4.2).

## Overview

The `genai-prices` system organizes LLM pricing data using a two-tier architecture: provider configurations stored as YAML files and a compiled JSON data structure for consumption. The system supports complex pricing models including tiered pricing, temporal constraints, caching costs, and multimodal token types (audio, image, etc.).

```mermaid
graph TB
    subgraph "Provider YAML Files"
        A["anthropic.yml"] --> D["providers/*.yml"]
        B["openai.yml"] --> D
        C["google.yml"] --> D
        E["mistral.yml"] --> D
        F["...30+ providers"] --> D
    end
    
    subgraph "Core Data Entities"
        D --> G["ProviderConfig"]
        G --> H["ModelInfo"]
        G --> I["UsageExtractor"]
        H --> J["PriceStructure"]
        J --> K["TieredPricing"]
        J --> L["ConditionalPrice"]
    end
    
    subgraph "Compiled JSON Output"
        K --> M["prices/data.json"]
        L --> M
        I --> M
        H --> M
        G --> M
    end
```

**Sources:** [prices/data.json:1-100](), [prices/providers/.schema.json:226-228](), [prices/providers/.schema.json:199-201]()

## Core Data Structure

The compiled pricing data follows a standardized JSON schema where each provider contains metadata, model matching rules, usage extractors, and model definitions.

### Provider Structure

The top-level array in `data.json` consists of provider objects. Each provider defines how to identify its API calls and how to parse usage from its specific response format.

```mermaid
graph LR
    A["Provider"] --> B["id: string"]
    A --> C["name: string"]
    A --> D["pricing_urls: string[]"]
    A --> E["api_pattern: regex"]
    A --> F["model_match: MatchRule"]
    A --> G["provider_match: MatchRule"]
    A --> H["extractors: UsageExtractor[]"]
    A --> I["models: ModelInfo[]"]
    
    F --> J["contains | starts_with | equals | regex | or | and"]
    G --> J
    H --> K["api_flavor + root + mappings"]
    I --> L["ModelInfo structure"]
```

**Provider Data Example:**
| Field | Purpose | Example |
|-------|---------|---------|
| `id` | Unique provider identifier | `"anthropic"` |
| `api_pattern` | Regex to match API endpoints | `"https://api\\.anthropic\\.com"` |
| `model_match` | Pattern to identify provider models | `{"contains": "claude"}` |
| `extractors` | Usage parsing logic | `[{"api_flavor": "chat", "root": "usage", ...}]` |

**Sources:** [prices/data.json:1-20](), [prices/data.schema.json:1-50]()

### Model Configuration Structure

Each model within a provider defines identification patterns, pricing, and metadata. Pricing can be a simple flat rate or a complex list of conditional prices.

```mermaid
graph TD
    A["ModelInfo"] --> B["id: string"]
    A --> C["name: string"]
    A --> D["match: MatchRule"]
    A --> E["context_window: number"]
    A --> F["prices: PriceStructure | ConditionalPrice[]"]
    
    D --> G["Pattern matching logic"]
    F --> H["ModelPrice (Simple/Tiered)"]
    F --> I["ConditionalPrice (Constrained)"]
    
    H --> J["input_mtok, output_mtok, cache_read_mtok, etc."]
    I --> K["constraint (date/time) + prices"]
```

**Sources:** [prices/data.json:21-40](), [prices/data.schema.json:226-275]()

## Provider Ecosystem

The system currently supports over 30 providers. While major providers like OpenAI and Anthropic are maintained with high detail, the system also includes aggregators and specialized hosted providers.

### Provider Categories

- **Major Cloud Providers:** OpenAI, Google (Gemini), Anthropic (Claude), AWS Bedrock, Azure OpenAI.
- **Specialized/Open Weights:** Mistral, DeepSeek, Cohere, Meta (via various hosts).
- **Aggregators/Hosts:** OpenRouter, Groq, Fireworks, Together AI, Avian.

For a full list and detailed configuration instructions, see [Provider Configurations](#3.2).

**Sources:** [prices/data.json:1-500](), [prices/data_slim.json:1-100]()

## Model Matching Logic

The system uses a recursive matching engine to identify models from API requests. This logic is shared between the provider-level identification and individual model selection.

### Match Rule Types

The `MatchRule` (or `Clause`) can be one of several types defined in the schema:

| Match Type | Purpose | Example |
|------------|---------|---------|
| `equals` | Exact string match | `{"equals": "claude-v1"}` |
| `starts_with` | Prefix matching | `{"starts_with": "claude-3-5"}` |
| `contains` | Substring matching | `{"contains": "llama-3.1"}` |
| `regex` | Pattern matching | `{"regex": "^gpt-4o-(mini-)?\\d{4}-\\d{2}-\\d{2}$"}` |
| `or` | Logical OR (list of rules) | `{"or": [{"starts_with": "claude-2"}, {"contains": "claude-v2"}]}` |
| `and` | Logical AND (list of rules) | Requires all sub-rules to match |

**Sources:** [prices/providers/.schema.json:50-198](), [prices/data.json:2-15]()

## Pricing Structure Variations

The system supports multiple pricing models to accommodate different provider billing strategies. All prices are defined in **USD per million tokens (mtok)**.

### Simple and Tiered Pricing
Pricing can be a flat number or a `TieredPrice` object containing a `base` price and `tiers` that trigger after a certain token threshold (cliff pricing).

```json
"input_mtok": {
  "base": 3,
  "tiers": [{"start": 200000, "price": 6}]
}
```

### Temporal and Conditional Pricing
Models can have an array of `ConditionalPrice` objects. The system evaluates `constraints` (like `start_date` or `start_time`) to determine the active price.

```mermaid
graph TB
    A["Price Options"] --> B["input_mtok"]
    A --> C["output_mtok"]
    A --> D["cache_read_mtok"]
    A --> E["cache_write_mtok"]
    A --> F["input_audio_mtok"]
    A --> G["output_audio_mtok"]
    
    subgraph "Logic Types"
        H["Flat Rate"] --- I["0.15 (USD/mtok)"]
        J["Tiered"] --- K["Base + Thresholds"]
        L["Conditional"] --- M["Date/Time Constraints"]
    end
```

For details on the JSON schema and specific pricing fields, see [Pricing Data Format](#3.1).

**Sources:** [prices/data.json:108-124](), [prices/providers/.schema.json:199-225](), [prices/data.schema.json:199-225]()

## Data Compilation Process

The system transforms individual YAML provider files into two primary JSON outputs:

1.  **`data.json`**: The full dataset including descriptions, names, and pricing URLs. Used by the Python package and for comprehensive data access.
2.  **`data_slim.json`**: An optimized version containing only the essential matching logic and pricing data. Used by the JavaScript package to minimize bundle size.

**Sources:** [prices/data.json:1-10](), [prices/data_slim.json:1-10]()

---

# Page: Pricing Data Format

# Pricing Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prices/data.json](prices/data.json)
- [prices/data.schema.json](prices/data.schema.json)
- [prices/data_slim.json](prices/data_slim.json)
- [prices/data_slim.schema.json](prices/data_slim.schema.json)
- [prices/providers/.schema.json](prices/providers/.schema.json)
- [prices/src/prices/utils.py](prices/src/prices/utils.py)

</details>



This page describes the JSON data format used to store and distribute LLM pricing information in the genai-prices system. The format defines how providers, models, pricing structures, and usage extraction logic are represented in the compiled data files.

For information about how this data is generated from YAML provider configurations, see [Provider Configurations](#3.2). For details on consuming this data through packages, see [Python Package](#2.1) and [JavaScript Package](#2.2).

## Data Structure Overview

The pricing data is stored as a JSON array containing `Provider` objects. Each provider defines models, their pricing, and logic for extracting usage information from API responses.

```mermaid
graph TD
    A["data.json"] --> B["Provider[]"]
    B --> C["Provider"]
    C --> D["ModelInfo[]"]
    C --> E["UsageExtractor[]"]
    C --> F["api_pattern"]
    C --> G["model_match"]
    
    D --> H["ModelPrice | ConditionalPrice[]"]
    H --> I["TieredPrices"]
    H --> J["ModelPrice"]
    
    E --> K["UsageExtractorMapping[]"]
```

**Data Structure Hierarchy**
Sources: [prices/data.schema.json:679-683](), [prices/providers/.schema.json:572-695]()

The system provides two data file variants:
- `data.json` - Complete dataset with all metadata [prices/data.json:1]().
- `data_slim.json` - Optimized variant excluding descriptive fields like `name`, `description`, and `price_comments` [prices/data_slim.json:1]().

## Provider Structure

Each `Provider` object represents an LLM inference provider with the following key components:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | Unique provider identifier |
| `name` | string | Display name (omitted in slim format) |
| `api_pattern` | string | Regex to identify provider from API URL |
| `model_match` | Clause | Logic to match models to this provider |
| `provider_match` | Clause | Logic to match provider identifiers |
| `extractors` | UsageExtractor[] | API response parsing logic |
| `models` | ModelInfo[] | Supported models and their pricing |

Sources: [prices/providers/.schema.json:572-695](), [prices/data.json:1]()

## Model Matching System

The model matching system uses boolean logic clauses to identify which provider and model to use for a given model identifier. The system supports multiple clause types that can be combined with AND/OR logic.

```mermaid
graph LR
    subgraph "Natural Language Space"
    ID["Model Name (e.g. 'gpt-4o')"]
    end

    subgraph "Code Entity Space"
    MatchLogic["MatchLogic Engine"]
    C_Eq["ClauseEquals"]
    C_SW["ClauseStartsWith"]
    C_Cont["ClauseContains"]
    C_Or["ClauseOr"]
    end

    ID --> MatchLogic
    MatchLogic --> C_Eq
    MatchLogic --> C_SW
    MatchLogic --> C_Cont
    MatchLogic --> C_Or
    
    C_Eq --> Result["Matched ModelPrice"]
```

**Model Matching Logic Flow**
Sources: [prices/providers/.schema.json:616-642](), [prices/data.json:1]()

### Clause Types

The matching system supports seven clause types defined in the schema:

- `ClauseEquals`: Exact string match [prices/providers/.schema.json:117-130]().
- `ClauseStartsWith`: Prefix matching [prices/providers/.schema.json:185-198]().
- `ClauseEndsWith`: Suffix matching [prices/providers/.schema.json:103-116]().
- `ClauseContains`: Substring matching [prices/providers/.schema.json:89-102]().
- `ClauseRegex`: Regular expression matching [prices/providers/.schema.json:170-184]().
- `ClauseOr`: Logical OR of multiple clauses [prices/providers/.schema.json:131-169]().
- `ClauseAnd`: Logical AND of multiple clauses [prices/providers/.schema.json:50-88]().

Example from Anthropic provider in `data.json`:
```json
{
  "model_match": {"contains": "claude"},
  "models": [{
    "id": "claude-3-5-sonnet",
    "match": {
      "or": [
        {"starts_with": "claude-3-5-sonnet"},
        {"starts_with": "claude-3.5-sonnet"}
      ]
    }
  }]
}
```
Sources: [prices/data.json:1-20](), [prices/providers/.schema.json:3-150]()

## Pricing Models

The system supports complex pricing structures including tiered and conditional rates. Prices are generally stored in `mtok` (Price per 1 Million Tokens).

### The `mtok` Unit
To avoid floating point precision issues and represent small costs clearly, the system standardizes on `mtok`.
- **Conversion**: `token_price * 1,000,000`.
- **Implementation**: Handled by the `mtok()` utility function [prices/src/prices/utils.py:20-25]().

### Pricing Structures

```mermaid
graph TB
    subgraph "Code Entity Space"
    MP["ModelPrice"]
    CP["ConditionalPrice"]
    TP["TieredPrices"]
    Tier["Tier"]
    end

    MP -->|"input_mtok"| TP
    TP -->|"tiers"| Tier
    CP -->|"prices"| MP
    CP -->|"constraint"| TimeConstraint["StartDate / TimeOfDate"]
```

**Pricing Model Structure**
Sources: [prices/providers/.schema.json:282-377](), [prices/data.schema.json:264-360]()

#### Tiered Pricing
Volume-based pricing where rates change based on token thresholds (cliff pricing).
```json
{
  "input_mtok": {
    "base": 3,
    "tiers": [{"start": 200000, "price": 6}]
  }
}
```
Sources: [prices/data.json:15-18](), [prices/providers/.schema.json:425-449]()

#### Conditional Pricing
Temporal constraints define when specific prices apply, such as off-peak hours.
- `StartDateConstraint`: Price applies after a specific date [prices/providers/.schema.json:396-407]().
- `TimeOfDateConstraint`: Price applies during specific hours (e.g., DeepSeek off-peak) [prices/providers/.schema.json:408-424]().

Sources: [prices/providers/.schema.json:152-178](), [prices/data.json:13-25]()

## Usage Extraction System

The `UsageExtractor` defines how to map raw API response fields to standardized token categories.

| Token Type | Destination (`dest`) | Description |
|------------|------------|-------------|
| Input | `input_tokens` | Prompt tokens |
| Output | `output_tokens` | Completion tokens |
| Cache Read | `cache_read_tokens` | Tokens retrieved from cache |
| Cache Write | `cache_write_tokens` | Tokens stored to cache |
| Audio Input | `input_audio_tokens` | Audio prompt tokens |

Sources: [prices/providers/.schema.json:480-518](), [prices/data.json:1-5]()

### Extractor Configuration
Each `UsageExtractor` includes:
- `api_flavor`: Identifies the API type (e.g., `chat`, `default`) [prices/providers/.schema.json:542-546]().
- `root`: The JSON path to the usage object [prices/providers/.schema.json:558-563]().
- `mappings`: Instructions for individual fields [prices/providers/.schema.json:547-557]().

Example Anthropic Extractor:
```json
{
  "api_flavor": "default",
  "root": "usage",
  "mappings": [
    {"path": "input_tokens", "dest": "input_tokens", "required": true},
    {"path": "cache_read_input_tokens", "dest": "cache_read_tokens", "required": false}
  ]
}
```
Sources: [prices/data.json:1-10](), [prices/providers/.schema.json:524-570]()

## Schema Validation

The system maintains strict validation via JSON Schemas:
- `providers/.schema.json`: Validates the source YAML files before compilation [prices/providers/.schema.json:1]().
- `data.schema.json`: Validates the full distribution file [prices/data.schema.json:1]().
- `data_slim.schema.json`: Validates the optimized distribution file [prices/data_slim.schema.json:1]().

The `simplify_json_schema` utility is used during the build process to clean up nullable unions and internal Pydantic-specific schema artifacts for the final distribution [prices/src/prices/utils.py:48-67]().

## Data Format Variants

### Complete Format (`data.json`)
Includes all metadata:
- `name` and `description` for UI display [prices/data.json:5-10]().
- `pricing_urls` for reference [prices/data.json:1]().
- `price_comments` and `prices_checked` for audit trails [prices/data.schema.json:510-530]().

### Slim Format (`data_slim.json`)
Optimized for production environments where bundle size matters. It strips descriptive strings while maintaining all functional matching and pricing logic [prices/data_slim.json:1]().

Sources: [prices/data.json:1](), [prices/data_slim.json:1](), [prices/data_slim.schema.json:179-245]()

---

# Page: Provider Configurations

# Provider Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prices/providers/anthropic.yml](prices/providers/anthropic.yml)
- [prices/providers/aws.yml](prices/providers/aws.yml)
- [prices/providers/azure.yml](prices/providers/azure.yml)
- [prices/providers/cohere.yml](prices/providers/cohere.yml)
- [prices/providers/deepseek.yml](prices/providers/deepseek.yml)
- [prices/providers/fireworks.yml](prices/providers/fireworks.yml)
- [prices/providers/google.yml](prices/providers/google.yml)
- [prices/providers/groq.yml](prices/providers/groq.yml)
- [prices/providers/huggingface_fireworks-ai.yml](prices/providers/huggingface_fireworks-ai.yml)
- [prices/providers/huggingface_hyperbolic.yml](prices/providers/huggingface_hyperbolic.yml)
- [prices/providers/huggingface_novita.yml](prices/providers/huggingface_novita.yml)
- [prices/providers/huggingface_publicai.yml](prices/providers/huggingface_publicai.yml)
- [prices/providers/huggingface_together.yml](prices/providers/huggingface_together.yml)
- [prices/providers/mistral.yml](prices/providers/mistral.yml)
- [prices/providers/openai.yml](prices/providers/openai.yml)
- [prices/providers/openrouter.yml](prices/providers/openrouter.yml)
- [prices/providers/perplexity.yml](prices/providers/perplexity.yml)
- [prices/providers/together.yml](prices/providers/together.yml)
- [prices/providers/x_ai.yml](prices/providers/x_ai.yml)
- [prices/src/prices/build.py](prices/src/prices/build.py)
- [tests/dataset/usages.json](tests/dataset/usages.json)
- [tests/test_model_matching.py](tests/test_model_matching.py)

</details>



This page describes how LLM providers are configured in the genai-prices system using YAML configuration files. Provider configurations define how to identify models, extract usage information from API responses, and map pricing structures for each provider.

For information about the compiled pricing data format that these configurations generate, see [Pricing Data Format](#3.1). For details about the build system that processes these configurations, see [Data Pipeline and Build System](#4.2).

## Overview

Provider configurations are stored as YAML files in the `prices/providers/` directory. Each provider has a dedicated configuration file that defines:

- Provider metadata and identification patterns.
- Model matching rules for identifying which models belong to the provider.
- Usage extractors for parsing token counts from API responses.
- Individual model definitions with pricing information and constraints.

The system currently supports 30+ providers including OpenAI, Anthropic, Google, AWS, Azure, Mistral, DeepSeek, and HuggingFace-hosted providers, covering over 1,000 models total.

## Provider Configuration Structure

Each provider configuration follows a standardized YAML schema validated during the build process [prices/src/prices/build.py:47-50]().

### Provider Metadata Structure

The top-level fields identify the provider and provide global matching rules.

```mermaid
graph TB
    subgraph "Provider YAML File [prices/prices_types.py:Provider]"
        A["name"] --> A1["Human-readable provider name"]
        B["id"] --> B1["Unique identifier (e.g., 'openai', 'anthropic')"]
        C["pricing_urls"] --> C1["Array of official pricing documentation URLs"]
        D["api_pattern"] --> D1["Regex pattern to match provider API endpoints"]
        E["price_comments"] --> E1["Optional notes about pricing specifics"]
        F["provider_match"] --> F1["Rules for matching provider names in model strings"]
        G["model_match"] --> G1["Global rules for identifying provider models"]
        H["fallback_model_providers"] --> H1["List of providers to check if model not found here"]
    end
```

**Sources:** [prices/providers/google.yml:1-15](), [prices/providers/openai.yml:1-15](), [prices/providers/mistral.yml:1-11](), [prices/providers/azure.yml:1-9](), [prices/providers/aws.yml:1-8]()

### Model Matching Logic

The system uses a recursive matching engine to identify models. Matchers can be nested using `or` and `and` logic [prices/providers/openai.yml:10-13]().

| Matcher | Logic | Example |
|---------|-------|---------|
| `equals` | Exact string match | `equals: gpt-4o` |
| `contains` | Substring match | `contains: gemini` |
| `starts_with` | Prefix match | `starts_with: "ft:gpt-4o"` |
| `regex` | Regular expression | `regex: "^o[134]"` |
| `or` / `and` | Logical grouping | See OpenAI example below |

**Example (OpenAI Global Match):**
```yaml
model_match:
  or:
    - starts_with: "gpt-"
    - regex: "^o[134]"
```

**Sources:** [prices/providers/openai.yml:10-13](), [prices/providers/google.yml:9-15](), [prices/providers/mistral.yml:7-10](), [tests/test_model_matching.py:12-41]()

## Usage Extractors

Usage extractors define how to parse token usage information from different API response formats. This allows the system to normalize data from various "flavors" (e.g., OpenAI-compatible vs. Native SDKs).

### Extractor Configuration Format

```mermaid
graph TB
    subgraph "Usage Extractor Entity"
        A["api_flavor"] --> A1["Optional: Specific API type (chat, responses, embeddings, anthropic)"]
        B["root"] --> B1["Root path in response JSON (e.g., 'usage')"]
        C["model_path"] --> C1["Path to find the actual model ID used"]
        D["mappings"] --> D1["Array of Field Mappings"]
        
        subgraph "Field Mapping"
            E["path"] --> E1["Source field path (supports nested keys or 'array-match')"]
            F["dest"] --> F1["Destination token type (e.g., input_tokens)"]
            G["required"] --> G1["Whether field must be present (default: true)"]
        end
        
        D1 --> E
    end
```

**Specialized Path Logic:**
Some providers like Google return usage as an array of modalities. The extractor supports an `array-match` type to find specific values within these arrays [prices/providers/google.yml:31-37]().

**Sources:** [prices/providers/openai.yml:16-50](), [prices/providers/google.yml:21-66](), [prices/providers/anthropic.yml:13-43](), [prices/providers/x_ai.yml:11-37]()

## Model Definitions

Each model entry provides the specific pricing and constraints for a model ID.

### Basic Model Structure

| Field | Description | Example |
|-------|-------------|---------|
| `id` | Unique internal identifier | `gpt-4o` |
| `name` | Human-readable name | `GPT-4o` |
| `match` | Local pattern matching rules | `equals: gpt-4o-2024-08-06` |
| `context_window` | Maximum context length | `128000` |
| `prices` | Pricing object or array | See Pricing Structures below |
| `deprecated` | Marks model as legacy | `true` |

**Sources:** [prices/providers/openai.yml:299-317](), [prices/providers/google.yml:107-117](), [prices/providers/x_ai.yml:39-55]()

### Pricing Structures

The system supports complex pricing models, including multi-modality (audio/image) and temporal constraints.

#### 1. Simple Flat Pricing
Standard rates per million tokens (`mtok`).
```yaml
prices:
  input_mtok: 2.5
  output_mtok: 10.0
  cache_read_mtok: 1.25
```

#### 2. Tiered Pricing
Pricing that changes based on the total number of tokens in the request (e.g., Claude 3.7 Sonnet thinking or Google Gemini long-context).
```yaml
prices:
  input_mtok:
    base: 3.0
    tiers:
      - start: 128000
        price: 6.0
```

#### 3. Time-Based Pricing (DeepSeek)
DeepSeek uses different rates for off-peak vs. standard hours [prices/providers/deepseek.yml:7-10]().
```yaml
prices:
  - prices: # Default/Off-peak
      input_mtok: 0.135
      output_mtok: 0.550
  - constraint:
      start_time: 00:30:00Z
      end_time: 16:30:00Z
    prices: # Standard
      input_mtok: 0.27
      output_mtok: 1.1
```

**Sources:** [prices/providers/google.yml:192-221](), [prices/providers/deepseek.yml:43-54](), [prices/providers/openai.yml:313-317]()

## Major Provider Examples

### AWS Bedrock & Azure
These providers often host models from other creators (Anthropic, Meta, Mistral). They use `fallback_model_providers` to inherit extractors and model matching logic from the original provider while applying their own pricing [prices/providers/azure.yml:66-68](), [prices/providers/aws.yml:16-35]().

### OpenRouter
OpenRouter contains a massive list of models (hundreds of entries) with minimal metadata, focusing primarily on `id`, `match`, and `input_mtok`/`output_mtok` [prices/providers/openrouter.yml:9-22]().

### HuggingFace-Hosted Providers
Providers like Together, Fireworks, and Novita are often configured as sub-providers or distinct files with `api_pattern` matching their specific endpoints [prices/providers/huggingface_together.yml:1-10]().

## Schema Validation

All provider configuration files use JSON Schema validation referenced at the top of each YAML file:

```yaml
# yaml-language-server: $schema=.schema.json
```

The build script `prices/src/prices/build.py` performs the following validation steps:
1. Loads the YAML using a custom `Decimal` constructor for precision [prices/src/prices/build.py:19-25]().
2. Validates the data against the `Provider` Pydantic model [prices/src/prices/build.py:48]().
3. Sorts providers by ID and excludes models marked as `removed` [prices/src/prices/build.py:54-56]().
4. Generates the final `data.json` and `data_slim.json` files [prices/src/prices/build.py:57-60]().

**Sources:** [prices/src/prices/build.py:1-60](), [prices/providers/openai.yml:1](), [prices/providers/google.yml:1]()

---

# Page: System Architecture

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [packages/js/package.json](packages/js/package.json)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [prices/pyproject.toml](prices/pyproject.toml)
- [prices/src/prices/inject_providers.py](prices/src/prices/inject_providers.py)
- [pyproject.toml](pyproject.toml)
- [uprev.sh](uprev.sh)
- [uv.lock](uv.lock)

</details>



This document provides a technical overview of the `genai-prices` system architecture, explaining how pricing data flows from provider configurations through validation and compilation to generate distributable packages. This covers the high-level system design, monorepo organization, and key architectural components.

## System Architecture

The `genai-prices` system follows a data pipeline architecture that transforms provider-specific pricing configurations into standardized, validated JSON datasets distributed through multiple package formats.

```mermaid
graph TB
    subgraph "Data Sources Layer"
        A["prices/providers/*.yml"]
        B["External Sources<br/>(Helicone, OpenRouter, LiteLLM)"]
    end
    
    subgraph "Core Processing Layer"
        D["Build System<br/>(prices/src/prices/)"]
        C["prices/data.json"]
        E["prices/data_slim.json"]
        F["prices/*.schema.json"]
    end
    
    subgraph "Distribution Layer"
        G["Python Package<br/>(packages/python/)"]
        H["JS Package<br/>(packages/js/)"]
        I["Direct JSON Access"]
    end
    
    subgraph "Infrastructure Layer"
        J[".github/workflows/ci.yml"]
        K["Package Registries<br/>(PyPI, npm)"]
    end
    
    A --> D
    B --> A
    D --> C
    D --> E
    D --> F
    C --> G
    C --> H
    C --> I
    G --> K
    H --> K
    J --> K
```

**System Architecture Overview**

The architecture implements a clear separation of concerns with unidirectional data flow. Provider YAML files in `prices/providers/` serve as the single source of truth [CLAUDE.md:18-18](). These are processed through a validation pipeline in `prices/src/prices/` to generate multiple distribution formats optimized for different consumption patterns [CLAUDE.md:19-20]().

Sources: [README.md:18-28](), [README.md:80-85](), [CLAUDE.md:14-22]()

## Monorepo Organization

The system uses a `uv`-based monorepo with workspace-oriented package management, enabling coordinated development across Python and JavaScript ecosystems.

```mermaid
graph TB
    subgraph "Root Repository"
        ROOT["genai-prices-root"]
        UV["uv.lock"]
        PY_ROOT["pyproject.toml"]
    end

    ROOT --> P["prices/"]
    ROOT --> PP["packages/python/"]
    ROOT --> PJ["packages/js/"]
    
    subgraph "prices/ (Data Management)"
        P1["providers/ (*.yml)"]
        P2["src/prices/ (Pipeline)"]
        P3["data.json (Generated)"]
    end
    
    subgraph "packages/python/ (Python Client)"
        PP1["genai_prices/ (Source)"]
        PP2["pyproject.toml"]
    end
    
    subgraph "packages/js/ (JS/TS Client)"
        PJ1["src/ (TypeScript)"]
        PJ2["package.json"]
        PJ3["vite.config.ts"]
    end

    ROOT --> CI[".github/workflows/"]
```

**Monorepo Structure with Code Entities**

The workspace configuration in the root [pyproject.toml:32-33]() defines the Python members `prices` and `packages/python`. The `uv.lock` file manages dependencies for all Python components [uv.lock:14-18](). JavaScript components are managed via `npm` workspaces as seen in the root [package-lock.json:11-13]().

Sources: [pyproject.toml:1-33](), [uv.lock:1-18](), [package-lock.json:1-13](), [packages/js/package.json:1-13]()

## Data Pipeline Architecture

The data processing pipeline transforms raw provider configurations through validation, compilation, and optimization stages.

```mermaid
flowchart TD
    A["Provider YAML Sources<br/>(prices/providers/*.yml)"]
    
    subgraph "Validation & Compilation (Python)"
        B["build_prices (make target)"]
        C["Pydantic Validation"]
        D["inject_providers.py"]
    end
    
    subgraph "Generated Artifacts"
        E["prices/data.json"]
        F["prices/data_slim.json"]
        G["README.md (Provider List)"]
    end
    
    subgraph "Package Integration"
        H["package-data (make target)"]
        I["Python Package Distribution"]
        J["JS Package Distribution"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> F
    B --> D
    D --> G
    E --> H
    H --> I
    H --> J
```

**Data Pipeline with Build Components**

The pipeline is triggered via `make build-prices` [CLAUDE.md:55-55](). It uses Pydantic for validation and generates the final JSON files. A specific utility, `inject_providers.py`, automatically updates the provider list in the root `README.md` based on the YAML files [prices/src/prices/inject_providers.py:9-17](). The `make package-data` command then prepares this data for inclusion in the language-specific packages [CLAUDE.md:56-56]().

Sources: [CLAUDE.md:52-59](), [prices/src/prices/inject_providers.py:9-36](), [README.md:33-66]()

## Package Distribution Architecture

The system generates multiple distribution formats optimized for different runtimes.

| Package Format | Target Audience | Key Features | CLI Entry Point |
|---|---|---|---|
| `genai-prices` (Python) | Python developers | Pydantic integration, sync/async support | `genai-prices` [packages/python/pyproject.toml:49-49]() |
| `@pydantic/genai-prices` (JS) | JS/TS developers | ESM/CJS support, Vite-bundled | `genai-prices` [packages/js/package.json:42-42]() |
| Direct JSON | Data consumers | Raw schema-validated JSON | N/A |

```mermaid
graph LR
    subgraph "Source Data"
        DATA["prices/data.json"]
    end
    
    subgraph "Python (uv/PyPI)"
        PY_SRC["packages/python/genai_prices/"]
        PY_CLI["genai_prices._cli:cli"]
    end
    
    subgraph "JavaScript (npm)"
        JS_SRC["packages/js/src/"]
        JS_CLI["dist/cli.js"]
    end
    
    DATA --> PY_SRC
    DATA --> JS_SRC
    PY_SRC --> PY_CLI
    JS_SRC --> JS_CLI
```

**Distribution Architecture with Package Names**

The Python package defines its CLI entry point in `pyproject.toml` pointing to `genai_prices._cli:cli` [packages/python/pyproject.toml:49-49](). The JavaScript package uses `vite` to build both a library and a CLI tool [packages/js/package.json:41-46](). Both packages embed the generated `data.json` for offline price calculation.

Sources: [packages/python/pyproject.toml:48-50](), [packages/js/package.json:41-46](), [README.md:70-78]()

## Infrastructure and Automation

The system implements comprehensive automation for quality assurance and distribution through GitHub Actions and a shared `Makefile`.

```mermaid
graph TD
    subgraph "Automation Triggers"
        PR["Pull Request"]
        PUSH["Push to main"]
        TAG["Release (uprev.sh)"]
    end
    
    subgraph "Quality Gates"
        LINT["make lint (ruff)"]
        TEST["make test (pytest/vitest)"]
        TYPE["make typecheck (basedpyright)"]
    end
    
    subgraph "Publishing"
        PYPI["Trusted Publishing (PyPI)"]
        NPM["npm publish"]
    end
    
    PR --> LINT
    PR --> TEST
    TAG --> PYPI
    TAG --> NPM
```

**CI/CD Architecture with Workflow Components**

The `uprev.sh` script coordinates versioning across Python and JS packages before a release [uprev.sh:13-21](). Quality is enforced through `ruff` for linting [pyproject.toml:35-44]() and `basedpyright` for static type checking [pyproject.toml:96-104](). The project uses `uv` to manage the development environment and ensure reproducible builds [CLAUDE.md:82-82]().

Sources: [uprev.sh:1-27](), [pyproject.toml:35-104](), [CLAUDE.md:35-50](), [packages/js/package.json:44-53]()

---

# Page: Data Pipeline and Build System

# Data Pipeline and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/after-ci.yml](.github/workflows/after-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [prices/README.md](prices/README.md)
- [prices/providers/azure.yml](prices/providers/azure.yml)
- [prices/providers/mistral.yml](prices/providers/mistral.yml)
- [prices/src/prices/__main__.py](prices/src/prices/__main__.py)
- [prices/src/prices/build.py](prices/src/prices/build.py)
- [prices/src/prices/collapse.py](prices/src/prices/collapse.py)
- [prices/src/prices/inject_providers.py](prices/src/prices/inject_providers.py)
- [prices/src/prices/package_data.py](prices/src/prices/package_data.py)
- [prices/src/prices/utils.py](prices/src/prices/utils.py)

</details>



This document covers the technical implementation of the data pipeline that transforms provider YAML files into validated JSON data files and language-specific packages. The system handles validation, compilation, and distribution of pricing information for over 30 providers.

For information about the overall system architecture, see [Architecture Overview](#4.1). For details about using the build tools during development, see [Build System and Testing](#5.2).

## Pipeline Overview

The data pipeline follows a multi-stage process from raw provider configurations to distributable packages:

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["prices/providers/*.yml<br/>Provider YAML files"]
    end
    
    subgraph "Validation Layer"
        B["Provider Model<br/>Pydantic validation"]
        C[".schema.json<br/>YAML Language Server Schema"]
    end
    
    subgraph "Build Process"
        D["build()<br/>prices/src/prices/build.py"]
        E["data.json<br/>Full dataset"]
        F["data_slim.json<br/>Optimized variant"]
    end
    
    subgraph "Package Generation"
        G["package_data()<br/>prices/src/prices/package_data.py"]
        H["packages/python/genai_prices/data.py<br/>Python package data"]
        I["packages/js/src/data.ts<br/>TypeScript package data"]
    end
    
    subgraph "Documentation"
        J["inject_providers()<br/>README.md update"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    G --> I
    A --> J
    
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [prices/src/prices/build.py:28-61](), [prices/src/prices/package_data.py:10-14](), [prices/src/prices/inject_providers.py:1-10]()

## Data Validation Layer

The validation layer uses Pydantic models to ensure data consistency and generate schemas. The entry point for this logic is in `prices/src/prices/build.py`.

```mermaid
graph TB
    subgraph "Code Entities"
        A["Provider<br/>prices/prices_types.py"]
        B["providers_schema<br/>TypeAdapter"]
        C["decimal_constructor<br/>ruamel.yaml custom hook"]
    end
    
    subgraph "Validation Logic"
        D["model_validate_json<br/>Strict validation"]
        E["simplify_json_schema<br/>Recursive walker"]
        F["check_unique<br/>Duplicate detection"]
    end
    
    subgraph "Output Schemas"
        G["providers/.schema.json"]
        H["data.schema.json"]
    end
    
    C --> A
    A --> D
    B --> E
    E --> G
    E --> H
    F --> A
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

The system uses `ruamel.yaml` with a custom `decimal_constructor` to ensure that floating-point prices in YAML are loaded as `Decimal` objects to avoid precision issues [prices/src/prices/build.py:19-25]().

Sources: [prices/src/prices/build.py:19-35](), [prices/src/prices/utils.py:31-42](), [prices/src/prices/utils.py:48-67]()

## Build Process Implementation

The `build()` function in `prices/src/prices/build.py` orchestrates the compilation:

1.  **Schema Generation**: It generates a `.schema.json` for the `providers/` directory to enable IDE autocompletion [prices/src/prices/build.py:31-35]().
2.  **YAML Processing**: Iterates through all `.yml` files, loading them and validating them against the `Provider` Pydantic model using `strict=True` [prices/src/prices/build.py:40-52]().
3.  **Data Transformation**:
    *   **Full Data**: Includes all metadata like `description` and `pricing_urls` [prices/src/prices/build.py:57]().
    *   **Slim Data**: Excludes verbose fields and "free" models to reduce package size for web/mobile consumers [prices/src/prices/build.py:58-60]().
4.  **Serialization**: Uses `pydantic_core.to_json` for high-performance serialization and calculates gzipped sizes for logs [prices/src/prices/build.py:95-126]().

Sources: [prices/src/prices/build.py:28-61](), [prices/src/prices/build.py:70-93]()

## Package Generation Pipeline

The `package_data()` function in `prices/src/prices/package_data.py` transforms the compiled `data.json` into native code modules.

### Python Generation (`package_python_data`)
The pipeline generates `packages/python/genai_prices/data.py`. It uses `ruff` to format the generated code twice with different configurations to handle trailing commas and `None` assignments [prices/src/prices/package_data.py:16-60]().

### TypeScript Generation (`package_ts_data`)
The pipeline generates `packages/js/src/data.ts`. A critical step is `fix_ts_constraints()`, which walks the JSON tree to inject `type` discriminators into `ConditionalPrice` objects (e.g., `start_date` or `time_of_date`) so they map correctly to TypeScript discriminated unions [prices/src/prices/package_data.py:65-109]().

Sources: [prices/src/prices/package_data.py:36-60](), [prices/src/prices/package_data.py:92-109]()

## Build System Orchestration

The system is managed via a `Makefile` that connects the various Python modules in `prices/src/prices/`.

| Target | Command | Implementation |
| :--- | :--- | :--- |
| `build-prices` | `uv run -m prices build` | `build.py` [Makefile:30-32]() |
| `package-data` | `uv run -m prices package_data` | `package_data.py` [Makefile:34-36]() |
| `collapse-models` | `uv run -m prices collapse` | `collapse.py` [Makefile:41-43]() |
| `inject-providers` | `uv run -m prices inject_providers` | `inject_providers.py` [Makefile:88-90]() |

The `collapse` module specifically helps maintain the data by finding models with identical prices where one ID is a prefix of another, merging them to keep the provider YAMLs clean [prices/src/prices/collapse.py:23-44]().

Sources: [Makefile:30-43](), [prices/src/prices/__main__.py:17-32](), [prices/src/prices/collapse.py:4-21]()

## Quality Assurance & Pre-commit

The build system is integrated into `.pre-commit-config.yaml` to ensure that any change to a provider YAML automatically triggers a rebuild of the JSON data and package files [ .pre-commit-config.yaml:62-68]().

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PC as Pre-commit Hook
    participant Make as Makefile
    participant Build as build.py
    participant Data as data.json
    
    Dev->>PC: git commit (provider.yml changed)
    PC->>Make: make build
    Make->>Build: python -m prices build
    Build->>Build: Validate YAML
    Build->>Data: Write data.json
    Build-->>Dev: Show Diff of Price Changes
```

If the prices have changed, `build.py` uses `difflib.unified_diff` to print a human-readable summary of price updates to the console during the build process [prices/src/prices/build.py:99-110]().

Sources: [.pre-commit-config.yaml:62-84](), [prices/src/prices/build.py:97-113]()

---

# Page: Core Pricing Engine

# Core Pricing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/js/src/__tests__/calcPrice.test.ts](packages/js/src/__tests__/calcPrice.test.ts)
- [packages/js/src/__tests__/comprehensive.test.ts](packages/js/src/__tests__/comprehensive.test.ts)
- [packages/js/src/__tests__/extractUsage.test.ts](packages/js/src/__tests__/extractUsage.test.ts)
- [packages/js/src/__tests__/tieredPricing.test.ts](packages/js/src/__tests__/tieredPricing.test.ts)
- [packages/js/src/data.ts](packages/js/src/data.ts)
- [packages/js/src/engine.ts](packages/js/src/engine.ts)
- [packages/js/src/extractUsage.ts](packages/js/src/extractUsage.ts)
- [packages/js/src/types.ts](packages/js/src/types.ts)
- [packages/python/genai_prices/data.py](packages/python/genai_prices/data.py)
- [packages/python/genai_prices/types.py](packages/python/genai_prices/types.py)
- [prices/src/prices/prices_types.py](prices/src/prices/prices_types.py)
- [tests/test_extract_usage.py](tests/test_extract_usage.py)
- [tests/test_price_calc.py](tests/test_price_calc.py)
- [tests/test_tiered_pricing.py](tests/test_tiered_pricing.py)

</details>



The core pricing engine is a cross-platform logic layer implemented in both Python and JavaScript. It provides a standardized way to extract usage data from varied LLM provider responses and calculate costs based on complex pricing models, including multi-modality tokens and tiered "cliff" pricing.

## Usage Extraction Pipeline

The extraction pipeline transforms raw API response objects into a normalized `Usage` structure. This is governed by `UsageExtractor` configurations defined for each provider.

### Extraction Flow
1. **API Flavor Selection**: The engine selects an `UsageExtractor` based on the `api_flavor` (e.g., `chat`, `responses`, or `default`) [packages/python/genai_prices/data.py:18-44](), [packages/js/src/extractUsage.ts:16-20]().
2. **Path Traversal**: The engine follows the `root` path (usually `usage`) and `model_path` (usually `model`) to find relevant data segments [packages/js/src/extractUsage.ts:26-29]().
3. **Field Mapping**: `UsageExtractorMapping` entries define how to map source fields (like `prompt_tokens`) to destination fields (like `input_tokens`) [packages/python/genai_prices/types.py:20-30]().
4. **Aggregation**: Multiple source fields can map to the same destination (e.g., Anthropic's `input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens` all contribute to the base `input_tokens` count) [packages/python/genai_prices/data.py:21-28]().

### Extraction Logic Entity Map
The following diagram maps the conceptual extraction process to the specific code entities used in both implementations.

**Usage Extraction Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Raw API Response"]
        M["Model Name"]
        U["Token Counts"]
    end

    subgraph "Code Entity Space (Python/JS)"
        UE["UsageExtractor"]
        UEM["UsageExtractorMapping"]
        EP["ExtractPath"]
        AM["ArrayMatch"]
        US["Usage / ExtractedUsage"]
    end

    R -->|traversed via| EP
    EP -->|can use| AM
    UE -->|defines| UEM
    UEM -->|maps source to| US
    M -->|found at| UE
    U -->|extracted into| US
```
Sources: [packages/python/genai_prices/types.py:121-161](), [packages/js/src/extractUsage.ts:9-46](), [packages/python/genai_prices/data.py:18-44]()

## Price Calculation Logic

The `calc_price` (Python) or `calcPrice` (JS) function is the heart of the engine. It handles the math of converting token counts to currency.

### Calculation Steps
1. **Input Token Normalization**: The engine calculates uncached text, cached text, and audio tokens by subtracting specific cache/audio fields from the total `input_tokens` [packages/js/src/engine.ts:52-71]().
2. **Price Unit (MTok)**: Prices are defined per million tokens (`mtok`). The formula is: `(price * tokens) / 1,000,000` [packages/js/src/engine.ts:30-31]().
3. **Request Fees**: Some models (like Perplexity) charge a flat fee per request, added via `requests_kcount` (price per 1,000 requests) [packages/js/src/engine.ts:94-96](), [tests/test_price_calc.py:77-83]().
4. **Conditional Selection**: If multiple prices exist for a model, the engine selects the active one based on `genai_request_timestamp` using `StartDateConstraint` or `TimeOfDateConstraint` [packages/js/src/engine.ts:105-146](), [tests/test_price_calc.py:86-125]().

### Multi-Modality Handling
The engine supports granular pricing for:
*   **Text**: Standard input/output tokens.
*   **Audio**: `input_audio_tokens` and `output_audio_tokens` [packages/js/src/types.ts:1-9]().
*   **Caching**: `cache_read_tokens` (often cheaper) and `cache_write_tokens` (often more expensive than standard input) [packages/python/genai_prices/data.py:65-70]().

Sources: [packages/js/src/engine.ts:47-103](), [packages/python/genai_prices/types.py:240-270](), [packages/js/src/types.ts:27-36]()

## Tiered Cliff Pricing

The engine implements **threshold-based cliff pricing**, which is the industry standard for providers like Google (Gemini) and Anthropic.

### Logic
Unlike progressive tax brackets, cliff pricing applies the rate of the highest reached tier to **all** tokens in that category once a threshold is crossed [packages/js/src/engine.ts:4-11]().

**Example**:
*   **Base Price**: $1.00 / MTok
*   **Tier 1**: $0.50 / MTok if `input_tokens` > 128,000
*   **Calculation**: If usage is 150,000 tokens, the total cost is `(150,000 * 0.50) / 1,000,000`, not a mix of the two rates [packages/js/src/engine.ts:17-31](), [tests/test_price_calc.py:59-68]().

Sources: [packages/js/src/engine.ts:17-31](), [packages/js/src/__tests__/calcPrice.test.ts:99-124](), [packages/python/genai_prices/types.py:280-310]()

## MatchLogic System

The `MatchLogic` system is used to identify providers and models from arbitrary strings (like API URLs or model IDs).

### Supported Clauses
*   `ClauseEquals`: Exact string match [packages/python/genai_prices/types.py:54]().
*   `ClauseStartsWith` / `ClauseEndsWith`: Prefix/Suffix matching [packages/python/genai_prices/types.py:50-51]().
*   `ClauseContains`: Substring search [packages/python/genai_prices/types.py:52]().
*   `ClauseRegex`: Regular expression matching [packages/python/genai_prices/types.py:53]().
*   `ClauseOr` / `ClauseAnd`: Boolean compositions of the above [packages/python/genai_prices/types.py:55-56]().

### Match Engine Data Flow
This diagram illustrates how a model identifier is resolved to a specific price.

**Model and Provider Resolution**
```mermaid
graph TD
    subgraph "Input"
        ID["Model ID (e.g., 'gpt-4o')"]
        URL["API URL (e.g., 'https://api.openai.com')"]
    end

    subgraph "Engine (engine.ts / data.py)"
        MP["matchProvider()"]
        ML["matchLogic()"]
        FM["find_model()"]
    end

    subgraph "Data Registry"
        P["Provider Object"]
        MI["ModelInfo"]
    end

    ID --> MP
    URL --> MP
    MP -->|uses| ML
    ML -->|queries| P
    P --> FM
    FM -->|returns| MI
    MI -->|contains| Price["ModelPrice"]
```
Sources: [packages/js/src/engine.ts:148-185](), [packages/python/genai_prices/data.py:10-18](), [packages/python/genai_prices/types.py:48-59]()

## Provider Fallback Chains

The engine supports `fallback_model_providers` to handle scenarios where one provider (e.g., OpenRouter or AWS Bedrock) hosts another provider's models (e.g., Anthropic Claude).

1.  **Direct Match**: The engine first tries to find the model under the specified `provider_id`.
2.  **Chain Traversal**: If not found, it checks the `fallback_model_providers` list [prices/src/prices/prices_types.py:57-62]().
3.  **Recursive Search**: It searches the fallback providers for a model that matches the identifier [packages/js/src/engine.ts:187-195]().

Sources: [prices/src/prices/prices_types.py:57-62](), [packages/js/src/engine.ts:177-195]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [prices/pyproject.toml](prices/pyproject.toml)
- [prices/src/prices/__main__.py](prices/src/prices/__main__.py)
- [prices/src/prices/inject_providers.py](prices/src/prices/inject_providers.py)
- [pyproject.toml](pyproject.toml)

</details>



This guide covers the development workflow, build system, and toolchain for contributors working with the `genai-prices` codebase. It explains how to set up a local development environment, use the build system, run tests, and contribute to the project.

For information about the overall system architecture, see [System Architecture](#4). For deployment and release processes, see [Operations and Deployment](#6).

## Development Environment Setup

The `genai-prices` project is a monorepo that uses `uv` as the primary dependency manager for Python and `npm` for JavaScript components. The environment supports Python 3.9 through 3.13.

### Prerequisites and Installation

The project requires `uv` for Python dependency management and `pre-commit` for code quality hooks [Makefile:4-9](). The main installation command handles both dependency installation and pre-commit setup:

```bash
make install
```

This command performs several key setup steps:
- Installs all package dependencies using `uv sync --frozen --all-packages --all-extras` [Makefile:13]().
- Sets up pre-commit hooks with `pre-commit install --install-hooks` [Makefile:14]().
- Configures the development environment for the monorepo workspace.

### Monorepo Workspace Structure

The development environment is organized as a `uv` workspace with members defined in the root configuration:

```mermaid
graph TD
    subgraph "Root Workspace [pyproject.toml]"
        ROOT["genai-prices-root"]
        ROOT_DEPS["Dev Dependencies<br/>ruff, basedpyright, pytest"]
    end

    ROOT --> PRICES["prices/<br/>Data Pipeline"]
    ROOT --> PY_PKG["packages/python/<br/>Python Library"]
    ROOT --> JS_PKG["packages/js/<br/>JS/TS Library"]

    subgraph "Data & Logic"
        PRICES --> YML["Provider YAMLs<br/>prices/providers/"]
        PRICES --> SRC["Build Logic<br/>prices/src/prices/"]
    end

    subgraph "Distribution"
        PY_PKG --> PY_DIST["PyPI: genai-prices"]
        JS_PKG --> JS_DIST["npm: @pydantic/genai-prices"]
    end
```

Sources: [pyproject.toml:32-33](), [CLAUDE.md:25-30]()

## Build System Overview

The development workflow is orchestrated through a `Makefile` that provides targets for building, testing, and maintaining the pricing data and packages.

### Core Build Targets

The build system centers around data processing and package preparation. The `prices` module serves as the primary CLI for these operations [prices/src/prices/__main__.py:17-32]().

```mermaid
graph LR
    subgraph "Build Commands"
        BP["make build-prices"]
        PD["make package-data"]
        IP["make inject-providers"]
    end

    subgraph "Code Entities"
        BUILD_MOD["prices.build"]
        PKG_MOD["prices.package_data"]
        INJ_MOD["prices.inject_providers"]
    end

    subgraph "Artifacts"
        DATA_JSON["prices/data.json"]
        README["README.md"]
    end

    BP --> BUILD_MOD
    BUILD_MOD --> DATA_JSON
    PD --> PKG_MOD
    IP --> INJ_MOD
    INJ_MOD --> README
```

Key build commands include:
- `make build-prices`: Validates YAML provider files and generates `prices/data.json` [Makefile:30-32]().
- `make package-data`: Prepares pricing data for Python and JavaScript packages [Makefile:34-36]().
- `make inject-providers`: Updates the `README.md` with the current list of supported providers [Makefile:88-90](), [prices/src/prices/inject_providers.py:9-17]().
- `make build`: Runs the complete build pipeline [Makefile:38-39]().

Sources: [Makefile:30-40](), [prices/src/prices/__main__.py:4-8](), [prices/src/prices/inject_providers.py:9-25]()

### Code Quality and Formatting

The project uses `ruff` for code formatting and linting, with `basedpyright` for static type checking:

```bash
make format    # Format code and fix lint issues using ruff
make lint      # Check code formatting and style
make typecheck # Run basedpyright static type checking
```

Sources: [Makefile:20-29](), [Makefile:92-94](), [pyproject.toml:35-48](), [pyproject.toml:96-104]()

## Testing Framework

The testing system supports multiple Python versions and provides comprehensive coverage reporting.

### Test Execution and Coverage

The testing framework uses `pytest` with `coverage` for test execution and analysis [Makefile:96-101]().

```mermaid
graph TD
    T["make test"] --> PYTEST["pytest"]
    T --> USAGE["extract_usages.py"]
    
    TC["make testcov"] --> T
    TC --> HTML["coverage html"]
    
    TAP["make test-all-python"] --> V39["Python 3.9"]
    TAP --> V310["Python 3.10"]
    TAP --> V311["Python 3.11"]
    TAP --> V312["Python 3.12"]
    TAP --> V313["Python 3.13"]
    
    V39 & V310 & V311 & V312 & V313 --> COMBINE["coverage combine"]
```

The `test-all-python` target creates separate virtual environments for each Python version to ensure compatibility across the supported range [Makefile:107-115]().

Sources: [Makefile:96-116](), [pyproject.toml:57-63](), [pyproject.toml:66-94]()

## Data Management Workflow

The project includes specialized commands for managing pricing data from external sources, managed by the `prices` module [prices/src/prices/__main__.py:18-32]().

### External Data Integration

These commands integrate with external pricing APIs and services to maintain current pricing information:

| Command | Source / Action | File Reference |
| :--- | :--- | :--- |
| `make helicone-get` | Pulls prices from Helicone | [Makefile:45-48]() |
| `make openrouter-get` | Pulls prices from OpenRouter | [Makefile:50-52]() |
| `make litellm-get` | Pulls prices from LiteLLM | [Makefile:54-56]() |
| `make simonw-prices-get` | Pulls from Simon Willison's dataset | [Makefile:58-60]() |
| `make update-price-discrepancies` | Updates discrepancy reports | [Makefile:73-75]() |
| `make check-for-price-discrepancies` | Validates data against sources | [Makefile:80-82]() |

Sources: [Makefile:45-83](), [prices/src/prices/__main__.py:9-14]()

## Package Configuration

### Python Package Structure

The Python package is configured with modern packaging standards:
- **Build System**: Uses `uv_build` backend [prices/pyproject.toml:1-3]().
- **Python Support**: Compatible with Python 3.9+ [pyproject.toml:7]().
- **Dependencies**: Core dependencies include `httpx`, `pydantic`, and `ruamel-yaml` for data processing [prices/pyproject.toml:13]().
- **Development**: The root package is marked as `Private :: do not release` to prevent accidental publishing of the workspace root [pyproject.toml:8-9]().

Sources: [pyproject.toml:1-10](), [prices/pyproject.toml:1-14]()

---

# Page: Project Structure and Setup

# Project Structure and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)
- [package-lock.json](package-lock.json)
- [packages/js/package.json](packages/js/package.json)
- [packages/js/tsconfig.json](packages/js/tsconfig.json)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [prices/README.md](prices/README.md)
- [prices/pyproject.toml](prices/pyproject.toml)
- [prices/src/prices/inject_providers.py](prices/src/prices/inject_providers.py)
- [pyproject.toml](pyproject.toml)
- [uprev.sh](uprev.sh)
- [uv.lock](uv.lock)

</details>



This document explains the monorepo structure, workspace organization, dependency management systems, and local development environment setup for the `genai-prices` project. It covers the interaction between the data pipeline, the Python package, and the JavaScript package.

## Monorepo Workspace Architecture

The `genai-prices` project uses a monorepo architecture with three primary workspaces managed by different package managers. The structure separates data management, language-specific client implementations, and shared infrastructure.

```mermaid
graph TD
    Root["genai-prices (Root)"] --> PricesWS["prices/ (Data Workspace)"]
    Root --> PythonWS["packages/python/ (Python Package)"]  
    Root --> JSWS["packages/js/ (JavaScript Package)"]
    Root --> Tests["tests/ (Shared Python Tests)"]
    
    PricesWS --> ProvidersData["providers/*.yml"]
    PricesWS --> CompiledData["data.json & data_slim.json"]
    PricesWS --> BuildSrc["src/prices/ (Build System)"]
    
    PythonWS --> PyProject["pyproject.toml"]
    PythonWS --> GenaiPrices["genai_prices/ (Source)"]
    
    JSWS --> PackageJson["package.json"]
    JSWS --> JSSrc["src/ (TypeScript)"]
    
    Root --> Make["Makefile (Orchestration)"]
    Root --> PreCommit[".pre-commit-config.yaml"]
```

Sources: [uv.lock:14-18](), [package-lock.json:11-13](), [CLAUDE.md:25-30](), [pyproject.toml:32-33]()

## Dependency Management Systems

The project employs a dual package manager approach: `uv` for Python dependencies and `npm` for JavaScript dependencies, coordinated through workspace configurations.

### Python Dependency Management with uv

The Python ecosystem uses `uv` as the primary dependency manager. The root `pyproject.toml` defines a workspace that includes the core pricing data tools and the published Python package.

*   **Workspace Members**: `prices` and `packages/python` [pyproject.toml:32-33]().
*   **Python Support**: Supports versions `>=3.9` [pyproject.toml:7](), with resolution markers in the lockfile covering CPython and PyPy variants [uv.lock:4-11]().
*   **Build Backend**: Uses `uv_build` for both the data workspace [prices/pyproject.toml:1-3]() and the public package [packages/python/pyproject.toml:1-3]().

### JavaScript Dependency Management with npm

The JavaScript package resides in `packages/js/` and is managed via npm workspaces defined in the root `package-lock.json` [package-lock.json:11-13]().

*   **Package Name**: `@pydantic/genai-prices` [packages/js/package.json:2]().
*   **Engine Requirements**: Node.js `>=20` [packages/js/package.json:85]().
*   **Build Tooling**: Uses `vite` for bundling and `vitest` for testing [packages/js/package.json:80-82]().

## Local Development Environment Setup

### Prerequisites and Installation

Development requires both Python and Node.js toolchains. The project provides a `Makefile` to streamline the setup.

1.  **Install Python Tools**: Install `uv`.
2.  **Install Node.js Tools**: Install `node` (v20+) and `npm`.
3.  **Run Setup Commands**:
    *   `make install`: Installs Python dependencies, JS dependencies, and configures pre-commit hooks [CLAUDE.md:38]().
    *   `make sync`: Updates local packages and synchronizes the `uv.lock` file [CLAUDE.md:39]().

### Pre-commit Hooks

The project relies heavily on `pre-commit` to ensure data integrity and code quality. The hooks are defined in `.pre-commit-config.yaml` and include:

*   **Data Validation**: Automatically runs `make build` to regenerate `data.json` when YAML files in `prices/` are modified [ .pre-commit-config.yaml:62-68]().
*   **Formatting**: Runs `ruff` for Python and `prettier` for JS/TS [ .pre-commit-config.yaml:28-39]().
*   **Type Checking**: Executes `basedpyright` for Python and `tsc` for TypeScript [ .pre-commit-config.yaml:85-98]().
*   **Provider Sync**: Injects the list of supported providers into the root `README.md` [ .pre-commit-config.yaml:77-84]().

Sources: [.pre-commit-config.yaml:1-99](), [CLAUDE.md:38-40]()

## Project Directory Map

The following diagram maps high-level system components to their specific code entities and directories.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DataPipeline["Data Pipeline"]
        PythonSDK["Python SDK"]
        JSSDK["JS/TS SDK"]
        SharedTests["Shared Tests"]
    end

    subgraph "Code Entity Space"
        DataPipeline --> P1["prices/src/prices/build.py"]
        DataPipeline --> P2["prices/providers/*.yaml"]
        
        PythonSDK --> PY1["packages/python/genai_prices/"]
        PythonSDK --> PY2["packages/python/pyproject.toml"]
        
        JSSDK --> JS1["packages/js/src/"]
        JSSDK --> JS2["packages/js/package.json"]
        
        SharedTests --> T1["tests/test_calc.py"]
    end
```

Sources: [CLAUDE.md:23-30](), [pyproject.toml:32-33](), [packages/python/pyproject.toml:6-7]()

## Key Configuration Details

### Python Package (`packages/python`)
The public-facing Python library includes several optional dependency groups:
*   **CLI**: Includes `pydantic-settings`, `rich`, and `rich-argparse` [packages/python/pyproject.toml:41-46]().
*   **Entry Point**: The `genai-prices` command maps to `genai_prices._cli:cli` [packages/python/pyproject.toml:49]().

### Data Workspace (`prices/`)
This workspace is marked as `Private :: do not release` [prices/pyproject.toml:11](). It contains the source YAML files and the logic to compile them into the distributed JSON files.
*   **Source YAMLs**: Located in `prices/providers/` [CLAUDE.md:26]().
*   **Generated Artifacts**: `data.json` and `data_slim.json`. These **must not be edited directly** [prices/README.md:3-7]().

### Development Tools
The root `pyproject.toml` defines a comprehensive `dev` dependency group used for local development and CI:
*   **Linting/Formatting**: `ruff`, `black` [pyproject.toml:27, 19]().
*   **Testing**: `pytest`, `pytest-recording`, `coverage` [pyproject.toml:16, 21, 23]().
*   **Type Checking**: `basedpyright` [pyproject.toml:15]().

Sources: [packages/python/pyproject.toml:41-49](), [prices/pyproject.toml:10-11](), [pyproject.toml:12-30](), [prices/README.md:27-29]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [packages/js/src/__tests__/extractUsage.test.ts](packages/js/src/__tests__/extractUsage.test.ts)
- [packages/js/src/extractUsage.ts](packages/js/src/extractUsage.ts)
- [packages/js/vitest.config.ts](packages/js/vitest.config.ts)
- [packages/python/genai_prices/types.py](packages/python/genai_prices/types.py)
- [prices/README.md](prices/README.md)
- [prices/providers/aws.yml](prices/providers/aws.yml)
- [prices/src/prices/__main__.py](prices/src/prices/__main__.py)
- [tests/cassettes/test_update_prices/fail.yaml](tests/cassettes/test_update_prices/fail.yaml)
- [tests/cassettes/test_update_prices/success.yaml](tests/cassettes/test_update_prices/success.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_extract_usage.py](tests/test_extract_usage.py)
- [tests/test_model_matching.py](tests/test_model_matching.py)
- [tests/test_package_schema.py](tests/test_package_schema.py)
- [tests/test_price_calc.py](tests/test_price_calc.py)
- [tests/test_tiered_pricing.py](tests/test_tiered_pricing.py)

</details>



This document covers the build system, code quality tools, testing framework, and development workflow used in the `genai-prices` project. It explains how to use the Makefile-based build system, pre-commit hooks, and testing infrastructure for local development and CI/CD.

## Build System Overview

The `genai-prices` project uses a Makefile-based build system that coordinates multiple tools and processes across the monorepo. The build system handles Python package management with `uv`, JavaScript tooling with `npm`, code quality enforcement, data compilation, and testing across multiple Python versions.

### Build System Architecture

```mermaid
graph TB
    subgraph "Build_System_Entry_Points"
        Make["Makefile"]
        UV["uv"]
        NPM["npm"]
        PreCommit["pre-commit hooks"]
    end
    
    subgraph "Code_Quality_Tools"
        Ruff["ruff (format/lint)"]
        BasedPyright["basedpyright (type check)"]
        Prettier["prettier (JS format)"]
        Codespell["codespell (spell check)"]
    end
    
    subgraph "Testing_Framework"
        Pytest["pytest (Python)"]
        Vitest["vitest (JS)"]
        Coverage["coverage.py"]
    end
    
    subgraph "Data_Pipeline"
        Build["prices build"]
        PackageData["package_data"]
        Collapse["collapse"]
        Inject["inject_providers"]
    end
    
    Make --> UV
    Make --> NPM
    Make --> Ruff
    Make --> BasedPyright
    Make --> Pytest
    Make --> Build
    
    PreCommit --> Ruff
    PreCommit --> Prettier
    PreCommit --> Codespell
    PreCommit --> Build
    
    Build --> PackageData
    Build --> Collapse
    Build --> Inject
```

Sources: [Makefile:1-119](), [.pre-commit-config.yaml:1-99]()

## Makefile Targets

The build system is orchestrated through a comprehensive Makefile with the following key targets:

### Installation and Setup

| Target | Purpose | Command |
|--------|---------|---------|
| `install` | Install dependencies and pre-commit hooks | `make install` |
| `sync` | Update local packages and `uv.lock` | `make sync` |

Sources: [Makefile:11-19]()

### Code Quality

| Target | Purpose | Command |
|--------|---------|---------|
| `format` | Format Python code with `ruff` | `make format` |
| `lint` | Lint Python code with `ruff` | `make lint` |
| `typecheck` | Static type checking with `basedpyright` | `make typecheck` |

Sources: [Makefile:20-29](), [Makefile:92-94]()

### Testing

| Target | Purpose | Command |
|--------|---------|---------|
| `test` | Run pytest and collect coverage | `make test` |
| `testcov` | Run tests and generate HTML coverage report | `make testcov` |
| `test-all-python` | Run tests on Python 3.9 through 3.13 | `make test-all-python` |

Sources: [Makefile:96-116]()

### Data Pipeline

| Target | Purpose | Command |
|--------|---------|---------|
| `build-prices` | Build JSON Schema and write `data.json` | `make build-prices` |
| `package-data` | Prepare data for distribution packages | `make package-data` |
| `build` | Run full build: prices, package-data, and inject-providers | `make build` |
| `collapse-models` | Collapse duplicate similar models in YAMLs | `make collapse-models` |

Sources: [Makefile:30-43](), [Makefile:88-90]()

## Pre-commit Hooks

The project uses `pre-commit` to enforce standards before code is committed. This includes standard hooks (YAML/TOML validation) and local hooks that trigger the Makefile targets.

### Hook Configuration and Triggers

| Hook ID | Description | File Trigger |
|---------|-------------|--------------|
| `format-python` | Runs `make format` | `*.py` |
| `lint-python` | Runs `make lint` | `*.py` |
| `typecheck-python` | Runs `make typecheck` | `*.py` |
| `typecheck-ts` | Runs `npm run typecheck` | `*.ts` |
| `collapse-models` | Collapses similar models | `prices/providers/*.yml` |
| `build` | Rebuilds the pricing data | `prices/` |
| `inject-providers` | Updates README with provider list | `prices/` |

Sources: [.pre-commit-config.yaml:26-98]()

## Testing Frameworks

The repository contains testing suites for both the Python and JavaScript implementations, ensuring consistency in pricing logic and usage extraction.

### Python Testing (Pytest)

The Python test suite covers model matching, usage extraction, and price calculation logic. It uses `inline-snapshot` for maintaining expected values.

- **Model Matching**: Tests in `tests/test_model_matching.py` verify that various model strings (e.g., `gpt-4o-2024-08-06`) correctly map to the internal provider and model IDs [tests/test_model_matching.py:12-120]().
- **Usage Extraction**: Tests in `tests/test_extract_usage.py` verify that raw API responses from providers like OpenAI, Anthropic, and Google are correctly parsed into `Usage` objects [tests/test_extract_usage.py:28-128]().
- **Price Calculation**: Tests in `tests/test_price_calc.py` verify calculations for tiered pricing, time-of-day constraints, and provider fallback logic [tests/test_price_calc.py:13-125]().

### JavaScript Testing (Vitest)

The JavaScript package uses `vitest` to ensure the TypeScript implementation mirrors the Python logic.

- **Usage Extraction**: `packages/js/src/__tests__/extractUsage.test.ts` replicates the extraction tests for Anthropic, OpenAI, and Google providers [packages/js/src/__tests__/extractUsage.test.ts:11-213]().
- **Engine Validation**: Validates `matchLogic` and `extractPath` functions used during the extraction process [packages/js/src/extractUsage.ts:9-46]().

### Code Entity Mapping: Testing Space

```mermaid
graph LR
    subgraph "Python_Tests"
        T_Match["test_model_matching.py"]
        T_Extract["test_extract_usage.py"]
        T_Calc["test_price_calc.py"]
    end

    subgraph "Core_Logic"
        P_Provider["Provider.extract_usage"]
        P_Calc["calc_price"]
        P_Match["MatchLogic"]
    end

    subgraph "JS_Tests"
        JS_Extract["extractUsage.test.ts"]
    end

    T_Extract --> P_Provider
    T_Calc --> P_Calc
    T_Match --> P_Match
    JS_Extract --> P_Provider
```

Sources: [tests/test_extract_usage.py:9-11](), [tests/test_price_calc.py:7-8](), [packages/js/src/__tests__/extractUsage.test.ts:7-9]()

## Coverage Requirements

The build system tracks code coverage using `coverage.py`. The `make test` target runs the suite and prints a report to the terminal [Makefile:97-100](). For detailed analysis, `make testcov` generates an HTML report [Makefile:102-105]().

In CI, coverage is collected across all supported Python versions (3.9 to 3.13) and combined to ensure the entire codebase is exercised across environments [Makefile:107-116]().

## Price Data Validation

A critical part of the build system is validating the pricing data against its schema.

### Data Build Pipeline

```mermaid
graph TD
    subgraph "Source_Data"
        YAMLs["prices/providers/*.yml"]
    end

    subgraph "Build_Process"
        B_Main["prices.__main__:main"]
        B_Build["prices.build:build"]
        B_Pkg["prices.package_data:package_data"]
    end

    subgraph "Outputs"
        DataJSON["prices/data.json"]
        DataSlim["prices/data_slim.json"]
        PyData["packages/python/genai_prices/data.py"]
    end

    YAMLs --> B_Main
    B_Main --> B_Build
    B_Main --> B_Pkg
    B_Build --> DataJSON
    B_Build --> DataSlim
    B_Pkg --> PyData
```

Sources: [prices/src/prices/__main__.py:17-32](), [Makefile:30-36](), [prices/README.md:29-32]()

The `build-prices` target invokes `uv run -m prices build`, which performs:
1. Schema validation of all provider YAML files.
2. Compilation of YAML files into a single `data.json`.
3. Generation of a minified `data_slim.json` for web consumption.

Sources: [Makefile:30-32](), [prices/src/prices/__main__.py:4-8]()

---

# Page: Price Data Management

# Price Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prices/helicone_get/.gitignore](prices/helicone_get/.gitignore)
- [prices/helicone_get/.zed/settings.json](prices/helicone_get/.zed/settings.json)
- [prices/helicone_get/README.md](prices/helicone_get/README.md)
- [prices/helicone_get/deno.json](prices/helicone_get/deno.json)
- [prices/helicone_get/deno.lock](prices/helicone_get/deno.lock)
- [prices/helicone_get/main.ts](prices/helicone_get/main.ts)
- [prices/helicone_get/pull.sh](prices/helicone_get/pull.sh)
- [prices/src/prices/detect_deprecated.py](prices/src/prices/detect_deprecated.py)
- [prices/src/prices/price_discrepancies.py](prices/src/prices/price_discrepancies.py)
- [prices/src/prices/source_aws.py](prices/src/prices/source_aws.py)
- [prices/src/prices/source_huggingface.py](prices/src/prices/source_huggingface.py)
- [prices/src/prices/source_litellm.py](prices/src/prices/source_litellm.py)
- [prices/src/prices/source_openrouter.py](prices/src/prices/source_openrouter.py)
- [prices/src/prices/source_prices.py](prices/src/prices/source_prices.py)
- [prices/src/prices/source_simonw_prices.py](prices/src/prices/source_simonw_prices.py)
- [prices/src/prices/update.py](prices/src/prices/update.py)

</details>



This page outlines the processes and implementation details for maintaining the accuracy of LLM pricing data. The system utilizes a combination of manual YAML edits, automated external source integration, and discrepancy detection algorithms to ensure data integrity across over 30 providers.

## Provider Data Storage

Pricing data is primarily stored in YAML files located in the `prices/providers/` directory [prices/src/prices/update.py:26-30](). Each file represents a single provider and adheres to the `Provider` schema.

### Key Metadata Fields
*   **`prices_checked`**: A date field used to track when a model's pricing was last manually or automatically verified [prices/src/prices/price_discrepancies.py:32]().
*   **`price_discrepancies`**: A dictionary field in the YAML that stores conflicting price data found by the automated scripts, keyed by the source name (e.g., `openrouter`, `litellm`) [prices/src/prices/update.py:110-113]().
*   **`description`**: Multi-line strings are handled using `FoldedScalarString` to ensure clean YAML formatting [prices/src/prices/update.py:64-67]().

### The `ProviderYaml` Class
The `ProviderYaml` class in `prices/src/prices/update.py` provides an abstraction for programmatically modifying these YAML files while preserving comments and formatting [prices/src/prices/update.py:38-41]().

| Method | Purpose |
| :--- | :--- |
| `update_model` | Updates existing model fields (name, description, context window) or prices [prices/src/prices/update.py:60](). |
| `add_model` | Appends a new `ModelInfo` object to the provider's model list [prices/src/prices/update.py:115](). |
| `add_id_to_model` | Adds a new ID to a model's matching logic, typically converting a single match to an `OR` clause [prices/src/prices/update.py:102-105](). |
| `save` | Serializes the data back to disk, sorting models by ID and normalizing whitespace [prices/src/prices/update.py:134-147](). |

Sources: `[prices/src/prices/update.py:1-167]()`, `[prices/src/prices/price_discrepancies.py:32-41]()`.

---

## External Price Source Integration

The system synchronizes with several external aggregators and provider APIs to discover new models and detect price changes.

### Data Flow: External to Internal
The following diagram illustrates how external data is ingested into the local `source_prices/` cache before being compared against the primary YAML data.

**Price Ingestion Pipeline**
```mermaid
graph TD
    subgraph "External Sources"
        OR["OpenRouter API"]
        LW["Simon Willison (llm-prices.com)"]
        LLM["LiteLLM (GitHub)"]
        HC["Helicone (GitHub Repo)"]
        AWS["AWS Bedrock SDK"]
    end

    subgraph "Ingestion Logic (prices/src/prices/)"
        SOR["source_openrouter.py"]
        SLW["source_simonw_prices.py"]
        SLLM["source_litellm.py"]
        SHC["helicone_get/main.ts"]
        SAWS["source_aws.py"]
    end

    subgraph "Local Cache"
        JSON["prices/source_prices/*.json"]
    end

    OR --> SOR
    LW --> SLW
    LLM --> SLLM
    HC --> SHC
    AWS --> SAWS

    SOR --> JSON
    SLW --> JSON
    SLLM --> JSON
    SHC --> JSON
    SAWS --> JSON

    JSON -- "Loaded by" --> DISC["price_discrepancies.py"]
    DISC -- "Updates" --> YAML["prices/providers/*.yml"]
```

### Supported Source Implementations
1.  **OpenRouter**: Fetches from `https://openrouter.ai/api/v1/models`. It updates both pricing and metadata (descriptions, context windows) [prices/src/prices/source_openrouter.py:91-118]().
2.  **Helicone**: Uses a Deno script (`prices/helicone_get/main.ts`) to pull the `helicone` repository and extract mappings from their internal cost definitions [prices/helicone_get/pull.sh:14-17](), [prices/helicone_get/main.ts:48-63]().
3.  **LiteLLM**: Downloads `model_prices_and_context_window.json` from the LiteLLM GitHub repository [prices/src/prices/source_litellm.py:54-57]().
4.  **Simon Willison**: Consumes `https://www.llm-prices.com/current-v1.json` [prices/src/prices/source_simonw_prices.py:26-29]().
5.  **AWS Bedrock**: Uses `boto3` to query the AWS Pricing API and Bedrock foundation model list to sync first-party AWS prices [prices/src/prices/source_aws.py:34-60]().

Sources: `[prices/src/prices/source_openrouter.py:1-193]()`, `[prices/src/prices/source_litellm.py:1-79]()`, `[prices/src/prices/source_simonw_prices.py:1-76]()`, `[prices/helicone_get/main.ts:1-64]()`.

---

## Price Discrepancy Detection

The core logic for validating data resides in `prices/src/prices/price_discrepancies.py`. This module compares the "Source of Truth" (Provider YAMLs) against "Source Prices" (cached JSON from external sources).

### Conflict Logic
A conflict is detected if:
1.  The `is_free()` status differs between sources [prices/src/prices/price_discrepancies.py:164]().
2.  Any field in the `ModelPrice` object (e.g., `input_mtok`, `output_mtok`) has a different value, unless the YAML uses `TieredPrices` where the base price matches the source [prices/src/prices/price_discrepancies.py:167-175]().

### Interactive Update Workflow
When `update_price_discrepancies()` is run, it performs the following steps:
1.  **Filtering**: It checks models where `prices_checked` is older than a threshold (default 30 days) [prices/src/prices/price_discrepancies.py:15-32]().
2.  **Matching**: For unrecognized models found in external sources, it attempts to find a "Possible match" in the existing YAML based on price similarity [prices/src/prices/price_discrepancies.py:98-115]().
3.  **User Action**: The script prompts the user for action [prices/src/prices/price_discrepancies.py:117-128]():
    *   `n`: Add as a new model.
    *   `[index]`: Add the external ID to an existing model's match logic.

**Code Entity Interaction: Discrepancy Detection**
```mermaid
sequenceDiagram
    participant CLI as update_price_discrepancies()
    participant SP as source_prices.py
    participant PY as ProviderYaml
    participant PD as prices_conflict()

    CLI->>SP: load_source_prices()
    SP-->>CLI: dict[source, prices]
    
    loop For each Provider
        CLI->>PY: get_providers_yaml()
        loop For each Model in YAML
            CLI->>PD: prices_conflict(model.prices, source_price)
            alt Conflict Found
                CLI->>PY: set_price_discrepency()
            end
        end
        CLI->>PY: save()
    end
```

Sources: `[prices/src/prices/price_discrepancies.py:11-179]()`, `[prices/src/prices/source_prices.py:19-27]()`.

---

## Automated Provider Generation

For providers that are strictly mirrors of other sources (like HuggingFace's Inference API), the system supports full auto-generation.

`prices/src/prices/source_huggingface.py` performs the following:
1.  Fetches all models from the HuggingFace router [prices/src/prices/source_huggingface.py:44]().
2.  Groups models by their underlying provider (e.g., `huggingface_together`, `huggingface_novita`) [prices/src/prices/source_huggingface.py:53-54]().
3.  Generates a complete `Provider` object, injecting a standard `chat` extractor borrowed from the OpenAI configuration [prices/src/prices/source_huggingface.py:49-76]().
4.  Writes a YAML file with a warning header indicating it is auto-generated [prices/src/prices/source_huggingface.py:79-87]().

Sources: `[prices/src/prices/source_huggingface.py:13-100]()`.

---

# Page: Operations and Deployment

# Operations and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [RELEASE.md](RELEASE.md)
- [package.json](package.json)

</details>



This document covers the CI/CD pipeline, automated testing framework, and release processes for the `genai-prices` project. It explains how the system ensures code quality, manages multi-language testing, and automates package distribution to PyPI and npm registries.

For information about the development workflow and build system, see [Build System and Testing](#5.2). For details about continuous integration implementation, see [Continuous Integration](#6.1). For release workflow specifics, see [Release Management](#6.2).

## CI/CD Pipeline Overview

The `genai-prices` project implements a comprehensive GitHub Actions-based CI/CD pipeline that handles testing, quality assurance, and automated publishing across multiple programming languages and package ecosystems.

### Pipeline Architecture

```mermaid
flowchart TD
    A["Push/PR Trigger"] --> B["pre-commit Job"]
    A --> C["test-python Job"]
    A --> D["test-js Job"]
    
    C --> E["coverage Job"]
    
    B --> F["check Job"]
    C --> F
    E --> F
    D --> F
    
    F --> G{"Tag Push?"}
    G -->|Yes| H["release-pypi Job"]
    G -->|Yes| I["release-npm Job"]
    G -->|No| J["End"]
    
    H --> K["PyPI Distribution"]
    I --> L["npm Distribution"]
```

The pipeline is triggered by three events as defined in [.github/workflows/ci.yml:2-8]():
- Push to `main` branch
- Push of any tag
- Pull request creation

**Sources:** [.github/workflows/ci.yml:2-8]()

### Environment Configuration

The CI environment uses specific configurations to ensure reproducibility:

| Variable | Value | Purpose |
|----------|-------|---------|
| `COLUMNS` | `150` | Terminal width for consistent output formatting |
| `UV_PYTHON` | `3.13` | Default Python version for uv operations |
| `UV_FROZEN` | `1` | Prevents dependency resolution changes |

**Sources:** [.github/workflows/ci.yml:10-13]()

## Automated Testing Framework

### Multi-Language Testing Matrix

The system implements parallel testing across multiple environments and languages:

```mermaid
graph TB
    subgraph "Python Testing Matrix"
        P1["Python 3.9<br/>test-python Job"]
        P2["Python 3.10<br/>test-python Job"]
        P3["Python 3.11<br/>test-python Job"] 
        P4["Python 3.12<br/>test-python Job"]
        P5["Python 3.13<br/>test-python Job"]
    end
    
    subgraph "JavaScript Testing"
        JS["Node.js 22.x<br/>test-js Job"]
    end
    
    subgraph "Quality Checks"
        QC["pre-commit Job<br/>Format, Lint, Type Check"]
    end
    
    subgraph "Coverage Analysis"
        COV["coverage Job<br/>Combine & Report"]
    end
    
    P1 --> COV
    P2 --> COV
    P3 --> COV
    P4 --> COV
    P5 --> COV
    
    P1 --> CHECK["check Job"]
    P2 --> CHECK
    P3 --> CHECK
    P4 --> CHECK
    P5 --> CHECK
    JS --> CHECK
    QC --> CHECK
    COV --> CHECK
```

**Sources:** [.github/workflows/ci.yml:15-107]()

### Python Testing Configuration

The `test-python` job [.github/workflows/ci.yml:34-61]() uses a matrix strategy with `fail-fast: false` to ensure all Python versions are tested even if one fails. Key aspects:

- **Dependency Management**: Uses `uv sync --frozen --all-packages --all-extras` to install exact dependency versions [.github/workflows/ci.yml:48]().
- **Test Execution**: Runs `make test` which coordinates the Python test suite [.github/workflows/ci.yml:49]().
- **Lowest Resolution**: Verifies compatibility with the oldest supported dependencies using `uv sync --resolution lowest-direct` [.github/workflows/ci.yml:60-61]().
- **Coverage Collection**: Stores coverage files with Python version-specific naming using `COVERAGE_FILE: coverage/.coverage.py${{ matrix.python-version }}` [.github/workflows/ci.yml:51]().

### JavaScript Testing Process  

The `test-js` job [.github/workflows/ci.yml:90-103]() handles TypeScript/JavaScript validation:

- **Node Version**: Fixed to Node.js 22.x for consistency [.github/workflows/ci.yml:97]().
- **Dependency Management**: Uses `npm install` and cache based on `npm` [.github/workflows/ci.yml:98-100]().
- **Test Commands**: Executes `npm run ci` which runs the build and test pipeline defined in the root [package.json:16]().

### Pre-commit Quality Gates

The `pre-commit` job [.github/workflows/ci.yml:16-32]() enforces code quality standards:

- **Multi-language Setup**: Installs both Python (via uv) and Node.js environments [.github/workflows/ci.yml:20-25]().
- **Cache Optimization**: Uses pre-commit cache keyed by Python version and config hash [.github/workflows/ci.yml:26-29]().
- **Quality Tools**: Runs formatting, linting, and type checking across all files via `uvx pre-commit run` [.github/workflows/ci.yml:30]().

**Sources:** [.github/workflows/ci.yml:16-103](), [package.json:16]()

## Coverage Reporting System

### Coverage Aggregation Workflow

```mermaid
flowchart TD
    A["test-python Jobs<br/>(5 Python versions)"] --> B["Upload Artifacts<br/>coverage-$version"]
    B --> C["coverage Job<br/>Download All Artifacts"]
    C --> D["coverage combine<br/>Merge .coverage files"]
    D --> E["coverage html<br/>Generate Report"]
    D --> F["coverage report<br/>Enforce 95% Threshold"]
    E --> G["Store HTML Report<br/>coverage-html artifact"]
    F --> H{"Coverage >= 95%?"}
    H -->|No| I["Fail Build"]
    H -->|Yes| J["Continue Pipeline"]
```

The coverage system [.github/workflows/ci.yml:63-88]() implements several sophisticated features:

- **Multi-version Aggregation**: Downloads coverage artifacts from all Python test matrix jobs [.github/workflows/ci.yml:71-75]().
- **Deep Git History**: Uses `fetch-depth: 0` for potential diff-cover analysis capabilities [.github/workflows/ci.yml:70]().
- **Contextual Reporting**: Generates HTML reports with `--show-contexts` for detailed analysis [.github/workflows/ci.yml:81]().
- **Strict Enforcement**: Requires 95% coverage threshold with `coverage report --fail-under 95` [.github/workflows/ci.yml:88]().

**Sources:** [.github/workflows/ci.yml:52-88]()

## Release Management Process

### Automated Release Pipeline

The release process activates when tags are pushed, triggering parallel publication to both package registries:

```mermaid
graph LR
    A["Tag Push<br/>refs/tags/**"] --> B["check Job Success"]
    B --> C["release-pypi Job"]
    B --> D["release-npm Job"]
    
    subgraph "PyPI Release Flow"
        C --> C1["check-python-version Action<br/>packages/python/pyproject.toml"]
        C1 --> C2["uv build --package genai-prices"]
        C2 --> C3["uv publish --trusted-publishing"]
        C3 --> C4["PyPI Distribution"]
    end
    
    subgraph "npm Release Flow" 
        D --> D1["check-python-version Action<br/>packages/js/package.json"]
        D1 --> D2["npm install"]
        D2 --> D3["npm publish --workspace=packages/js"]
        D3 --> D4["npm Registry"]
    end
    
    C --> E["Environment: release-pypi<br/>OIDC Token Required"]
    D --> F["Environment: release-npm<br/>OIDC Token Required"]
```

### Release Job Configuration

Both release jobs use identical security and environment patterns:

**PyPI Release** [.github/workflows/ci.yml:115-141]():
- **Environment Protection**: Uses `release-pypi` environment with URL tracking [.github/workflows/ci.yml:119-121]().
- **OIDC Authentication**: Requires `id-token: write` permission for trusted publishing [.github/workflows/ci.yml:123]().
- **Version Validation**: Uses `samuelcolvin/check-python-version@v5` on `packages/python/pyproject.toml` [.github/workflows/ci.yml:133-136]().
- **Build Process**: Executes `uv build --package genai-prices` [.github/workflows/ci.yml:138]().

**npm Release** [.github/workflows/ci.yml:142-168]():
- **Environment Protection**: Uses `release-npm` environment [.github/workflows/ci.yml:146-148]().
- **Version Pattern Matching**: Custom regex pattern for `packages/js/package.json` [.github/workflows/ci.yml:159-163]().
- **Workspace Publishing**: Uses `npm publish --workspace=packages/js` for monorepo publishing [.github/workflows/ci.yml:167]().

### Manual Release Workflow

The [RELEASE.md:1-8]() file documents the manual release process:

1. **Version Update**: Run `./uprev.sh <new-version>` script [.RELEASE.md:5]().
2. **Code Integration**: Commit changes and merge with `main` branch [.RELEASE.md:6]().
3. **Release Creation**: Create a GitHub release and generate a changelog [.RELEASE.md:7]().

**Sources:** [.github/workflows/ci.yml:115-168](), [RELEASE.md:1-8]()

## Quality Gates and Branch Protection

### Comprehensive Check System

The `check` job [.github/workflows/ci.yml:105-114]() implements the "alls-green" pattern for branch protection:

- **Conditional Execution**: Always runs regardless of upstream job failures using `if: always()` [.github/workflows/ci.yml:106]().
- **Dependency Aggregation**: Requires successful completion of `[pre-commit, test-python, coverage, test-js]` [.github/workflows/ci.yml:107]().
- **Status Evaluation**: Uses `re-actors/alls-green@release/v1` to evaluate overall pipeline status [.github/workflows/ci.yml:111-113]().
- **Release Gating**: Both release jobs depend on `check` job success [.github/workflows/ci.yml:116, 143]().

**Sources:** [.github/workflows/ci.yml:105-143]()

## Package Distribution Infrastructure

### Monorepo Workspace Configuration

The project uses npm workspaces [package.json:7-9]() to coordinate multi-language package management:

```mermaid
graph TB
    ROOT["genai-prices-root<br/>package.json"] --> JS["packages/js<br/>JavaScript Package Workspace"]
    
    ROOT --> SCRIPTS["Root Scripts<br/>format, lint, typecheck, build, test, ci"]
    
    SCRIPTS --> JS_SCRIPTS["JavaScript Scripts<br/>npm run build/test"]
    
    subgraph "Distribution Targets"
        PYPI["PyPI<br/>genai-prices"]
        NPM["npm Registry<br/>@pydantic/genai-prices"]
    end
    
    JS_SCRIPTS --> NPM
```

### Trusted Publishing Security

Both package registries use OpenID Connect (OIDC) trusted publishing:

- **PyPI Configuration**: Uses `uv publish --trusted-publishing always` [.github/workflows/ci.yml:140]().
- **npm Configuration**: Leverages GitHub's OIDC token for authentication via `id-token: write` [.github/workflows/ci.yml:149-150]().
- **Environment Protection**: Uses GitHub environments for additional security controls [.github/workflows/ci.yml:119, 146]().

This eliminates the need for long-lived API tokens and provides audit trails for all releases.

**Sources:** [.github/workflows/ci.yml:115-168](), [package.json:7-17]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot/actions-setup-steps.yml](.github/copilot/actions-setup-steps.yml)
- [.github/workflows/after-ci.yml](.github/workflows/after-ci.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package.json](package.json)
- [prices/src/prices/package_data.py](prices/src/prices/package_data.py)

</details>



The continuous integration system provides automated testing, quality assurance, and release management for the `genai-prices` monorepo. The CI pipeline coordinates testing across both Python and JavaScript packages, enforces code quality standards, and handles automated publishing to PyPI and npm registries using trusted publishing.

## CI Pipeline Overview

The CI system is implemented using GitHub Actions and consists of multiple interconnected jobs that handle quality gates, multi-language testing, and automated releases.

### Main Workflow Structure

```mermaid
graph TD
    A["Trigger Events"] --> B["pre-commit"]
    A --> C["test-python"]
    A --> D["test-js"]
    
    C --> E["coverage"]
    
    B --> F["check"]
    E --> F
    D --> F
    
    F --> G["release-pypi"]
    F --> H["release-npm"]
    
    subgraph "Quality Gates"
        B1["Code Formatting"]
        B2["Linting"]
        B3["Pre-commit Hooks"]
        B --> B1
        B --> B2
        B --> B3
    end
    
    subgraph "Python Testing"
        C1["Python 3.9"]
        C2["Python 3.10"]
        C3["Python 3.11"]
        C4["Python 3.12"]
        C5["Python 3.13"]
        C --> C1
        C --> C2
        C --> C3
        C --> C4
        C --> C5
    end
    
    subgraph "Release Conditions"
        G1["Tag Push"]
        G2["All Tests Pass"]
        G3["Trusted Publishing"]
        G --> G1
        G --> G2
        G --> G3
        H --> G1
        H --> G2
        H --> G3
    end
```

**Sources:** [.github/workflows/ci.yml:1-168]()

The pipeline is triggered on pushes to `main`, tag pushes, and pull requests [.github/workflows/ci.yml:2-8](). The workflow uses environment variables to standardize Python version (`UV_PYTHON: 3.13`) and package management behavior (`UV_FROZEN: "1"`) across all jobs [.github/workflows/ci.yml:10-13]().

### Job Dependencies and Flow

```mermaid
graph LR
    subgraph "Parallel Execution"
        A["pre-commit"] 
        B["test-python"]
        C["test-js"]
    end
    
    B --> D["coverage"]
    
    subgraph "Gate Check"
        E["check Job"]
        E1["re-actors/alls-green"]
        E --> E1
    end
    
    A --> E
    D --> E
    C --> E
    
    subgraph "Conditional Release"
        F["release-pypi"]
        G["release-npm"]
        H["Tag Detection"]
        I["Trusted Publishing"]
    end
    
    E --> H
    H --> F
    H --> G
    F --> I
    G --> I
```

**Sources:** [.github/workflows/ci.yml:105-168]()

The `check` job uses the `re-actors/alls-green` action to verify that all required jobs (`pre-commit`, `test-python`, `coverage`, `test-js`) have passed, providing a single point of verification for branch protection rules [.github/workflows/ci.yml:105-114]().

## Quality Gates and Testing

### Pre-commit Quality Enforcement

The `pre-commit` job runs comprehensive code quality checks using cached hooks. It synchronizes all packages in the monorepo using `uv sync --all-packages` [.github/workflows/ci.yml:23]() and installs Node dependencies [.github/workflows/ci.yml:25]().

| Check Type | Implementation | Cache Strategy |
|------------|----------------|----------------|
| Code Formatting | `uvx pre-commit run` | `~/.cache/pre-commit` keyed by Python version and config hash |
| Linting | Pre-commit hooks | Cached across workflow runs |
| Dependency Sync | `uv sync --all-packages` | UV cache enabled via `astral-sh/setup-uv@v6` |

**Sources:** [.github/workflows/ci.yml:16-32]()

### Multi-Version Python Testing

Python testing is executed across a matrix of versions from 3.9 to 3.13 [.github/workflows/ci.yml:39]().

1.  **Standard Test**: Runs `make test` with frozen dependencies [.github/workflows/ci.yml:48-49]().
2.  **Lowest Version Test**: Runs `uv sync --resolution lowest-direct` to ensure compatibility with the minimum declared dependency versions [.github/workflows/ci.yml:60](). It specifically excludes tests marked with `requires_latest_pydantic` [.github/workflows/ci.yml:61]().
3.  **Coverage**: Individual coverage files are uploaded as artifacts [.github/workflows/ci.yml:52-57]().

The `coverage` job then combines these artifacts, generates an HTML report, and enforces a 95% minimum coverage threshold [.github/workflows/ci.yml:80-88]().

### JavaScript Testing Pipeline

The JavaScript testing job uses Node.js 22.x [.github/workflows/ci.yml:97]().

```mermaid
graph LR
    A["test-js Job"] --> B["actions/setup-node@v4"]
    B --> C["npm install"]
    C --> D["npm run ci"]
    
    subgraph "package.json scripts"
        D --> D1["npm run build"]
        D1 --> D2["npm run test"]
    end
```

**Sources:** [.github/workflows/ci.yml:90-103](), [package.json:16]()

The `npm run ci` script in the root `package.json` triggers both the build and test phases for the JS workspace [.package.json:16]().

## Post-CI Processing

### Smokeshow Coverage Reporting

After the main CI workflow completes, the `After CI` workflow triggers to upload coverage results to Smokeshow [.github/workflows/after-ci.yml:4-6]().

- It downloads the `coverage-html` artifacts generated in the CI workflow [.github/workflows/after-ci.yml:21-29]().
- It uses `uvx smokeshow upload` to publish the report and update the GitHub commit status with the coverage percentage [.github/workflows/after-ci.yml:31-40]().

**Sources:** [.github/workflows/after-ci.yml:1-40]()

## Release Pipeline

### Trusted Publishing Implementation

The repository uses Trusted Publishing (OIDC) for both PyPI and npm, removing the need for long-lived secrets.

| Platform | Build Command | Publish Command |
|----------|---------------|-----------------|
| **PyPI** | `uv build --package genai-prices` | `uv publish --trusted-publishing always` |
| **npm** | Handled by workspace | `npm publish --workspace=packages/js` |

**Sources:** [.github/workflows/ci.yml:138-140](), [.github/workflows/ci.yml:167]()

### Release Verification

Before publishing, the CI verifies that the version in the project metadata matches the expected format using `samuelcolvin/check-python-version`. This is performed for both `packages/python/pyproject.toml` [.github/workflows/ci.yml:136]() and `packages/js/package.json` [.github/workflows/ci.yml:162]().

### Data Packaging during Build

While CI handles the distribution, the data consistency is ensured by the `package_data` utility, which is typically run before a release via `make package-data`. This script:
- Validates the JSON data against the Pydantic schema [.prices/src/prices/package_data.py:22]().
- Injects the pricing data into `packages/python/genai_prices/data.py` [.prices/src/prices/package_data.py:38]().
- Generates the TypeScript data file in `packages/js/src/data.ts` [.prices/src/prices/package_data.py:78]().

**Sources:** [prices/src/prices/package_data.py:10-88]()

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [package-lock.json](package-lock.json)
- [packages/js/package.json](packages/js/package.json)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [uprev.sh](uprev.sh)
- [uv.lock](uv.lock)

</details>



This document covers the release workflow and version management processes for the `genai-prices` project. It explains how new versions are prepared, validated, and published across multiple package ecosystems (Python PyPI and JavaScript npm).

## Version Management

The `genai-prices` project maintains synchronized versions across multiple packages in the monorepo using the `uprev.sh` script. This script ensures that both Python and JavaScript packages are released with identical version numbers.

### Version Update Process

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer"]
        Ver["New Version String (e.g. 0.0.57)"]
    end

    subgraph "Code Entity Space"
        Script["uprev.sh"]
        PyProject["packages/python/pyproject.toml"]
        JSPackage["packages/js/package.json"]
        MakeSync["Makefile (sync target)"]
        GitCmd["git checkout -b"]
    end

    User -- "runs" --> Script
    Ver -- "argument to" --> Script
    Script -- "toml-cli set project.version" --> PyProject
    Script -- "npm version --workspace" --> JSPackage
    Script -- "calls" --> MakeSync
    Script -- "creates branch" --> GitCmd
```

The version update script [uprev.sh:1-27]() handles the following operations:

| Step | Action | Implementation |
|------|--------|----------------|
| 1 | **Validation** | Checks current versions on PyPI and npm via `curl` and `jq` [uprev.sh:5-11]() |
| 2 | **Python Update** | Uses `toml-cli` to update `project.version` in `packages/python/pyproject.toml` [uprev.sh:17-17]() |
| 3 | **Sync** | Runs `make sync` to ensure internal dependencies and lock files are consistent [uprev.sh:18-18]() |
| 4 | **JS Update** | Uses `npm version` to update `packages/js/package.json` [uprev.sh:21-21]() |
| 5 | **Branching** | Creates a new branch following the `release/X.Y.Z` convention [uprev.sh:23-23]() |

**Sources:** [uprev.sh:1-27](), [packages/python/pyproject.toml:7-7](), [packages/js/package.json:3-3]()

## Release Workflow

The release process follows a streamlined workflow designed for simplicity and reliability.

### Standard Release Pipeline

```mermaid
flowchart LR
    Step1["1. Run uprev.sh"] --> Step2["2. Commit & Merge"]
    Step2 --> Step3["3. Create GitHub Release"]
    
    subgraph "Verification"
        Step1 -.-> V1["Check PyPI/NPM status"]
    end
    
    subgraph "CI/CD Gate"
        Step2 -.-> V2["Run Tests & Lint"]
    end
    
    subgraph "Distribution"
        Step3 -.-> D1["Publish to PyPI"]
        Step3 -.-> D2["Publish to npm"]
    end
```

The complete release workflow [RELEASE.md:1-8]() consists of:

1.  **Version Update**: Execute `./uprev.sh <new-version>` to synchronize package versions across the monorepo.
2.  **Integration**: Commit the changes (typically with a message like `Prep X.Y.Z release`), push, and merge the release branch into `main` [uprev.sh:26-26]().
3.  **GitHub Release**: Manually create a release on GitHub. This action triggers the final publishing workflows. The project uses GitHub's automated changelog generation [RELEASE.md:7-7]().

**Sources:** [RELEASE.md:1-8](), [uprev.sh:23-27]()

## Package Distribution Strategy

The project publishes two primary public packages from the same source versioning.

### Package Distribution Matrix

| Package Name | Language | Registry | Source Directory |
|--------------|----------|----------|------------------|
| `genai-prices` | Python | PyPI | `packages/python/` |
| `@pydantic/genai-prices` | JS/TS | npm | `packages/js/` |

### Configuration Details

*   **Python**: Defined in `packages/python/pyproject.toml` [packages/python/pyproject.toml:6-8](). It uses `uv_build` as the build backend [packages/python/pyproject.toml:1-3]().
*   **JavaScript**: Defined in `packages/js/package.json` [packages/js/package.json:2-3](). It targets Node >= 20 [packages/js/package.json:84-86]() and exports both ESM and CJS formats [packages/js/package.json:29-40]().

**Sources:** [packages/python/pyproject.toml:1-10](), [packages/js/package.json:1-43]()

## Automated Publishing and Synchronization

Publishing is handled through CI/CD after a GitHub release is created. The project relies on coordinated lock files to ensure environment parity.

### Dependency Synchronization

When `uprev.sh` calls `make sync` [uprev.sh:18-18](), it updates the following lock files:
*   `uv.lock`: Python workspace dependencies [uv.lock:1-18]().
*   `package-lock.json`: JavaScript workspace and root dependencies [package-lock.json:1-17]().

### Release Branch Convention
The script automatically transitions the developer to a branch named `release/$VERSION` [uprev.sh:23-23](). This provides a clean environment for the final PR before merging to `main`.

**Sources:** [uprev.sh:18-24](), [uv.lock:1-18](), [package-lock.json:1-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/js/package.json](packages/js/package.json)
- [packages/js/src/__tests__/extractUsage.test.ts](packages/js/src/__tests__/extractUsage.test.ts)
- [packages/js/src/extractUsage.ts](packages/js/src/extractUsage.ts)
- [packages/python/genai_prices/types.py](packages/python/genai_prices/types.py)
- [packages/python/pyproject.toml](packages/python/pyproject.toml)
- [prices/data.json](prices/data.json)
- [prices/providers/anthropic.yml](prices/providers/anthropic.yml)
- [prices/providers/aws.yml](prices/providers/aws.yml)
- [prices/providers/google.yml](prices/providers/google.yml)
- [tests/test_extract_usage.py](tests/test_extract_usage.py)
- [tests/test_model_matching.py](tests/test_model_matching.py)
- [tests/test_price_calc.py](tests/test_price_calc.py)
- [tests/test_tiered_pricing.py](tests/test_tiered_pricing.py)
- [uprev.sh](uprev.sh)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `genai-prices` project. It covers pricing units, internal matching logic, system architecture components, and development tooling.

## Pricing Concepts

### mtok (Mega-token)
The standard unit for pricing in this codebase. All prices in the YAML configuration files and the generated `data.json` are expressed as **USD per 1 million tokens** `[prices/types.py:15-39]()`. This provides a consistent scale across providers who may otherwise quote per 1k, 10k, or 1M tokens.

### Tiered Pricing
A pricing structure where the cost per token changes based on usage volume within a single request (typically context length).
*   **Implementation**: Defined via the `TieredPrices` class and `Tier` dataclass `[packages/python/genai_prices/types.py:24-25]()`.
*   **Data Flow**: When `ModelPrice.calc_price` is called, it evaluates the number of tokens against the defined `tiers` `[packages/python/genai_prices/types.py:127-146]()`.

### Cliff Pricing
A specific behavior of tiered pricing where a higher price applies to **all** tokens once a threshold is crossed, rather than just the tokens exceeding that threshold.
*   **Logic**: If a model has a tier starting at 200,000 tokens with a higher price, and the input is 200,001 tokens, the entire 200,001 tokens are billed at the higher rate `[prices/data.json:61-82]()`.

### Prompt Caching
Mechanisms to reduce costs by reusing previously processed input.
*   **cache_write_tokens**: Tokens that are written to the cache for future use (often billed at a higher "creation" rate) `[packages/python/genai_prices/types.py:202-204]()`.
*   **cache_read_tokens**: Tokens retrieved from the cache (billed at a significantly lower rate) `[packages/python/genai_prices/types.py:206-211]()`.

## System Concepts

### api_flavor
A string identifier used to select a specific `UsageExtractor` when a provider supports multiple API formats (e.g., a provider supporting both their native API and an OpenAI-compatible "chat" API).
*   **Common values**: `default`, `chat`, `responses` `[tests/test_extract_usage.py:125-126]()`.
*   **Usage**: Passed to `extract_usage(..., api_flavor='chat')` to ensure the correct mapping logic is applied to the response payload `[packages/python/genai_prices/types.py:21-22]()`.

### Match Engine (MatchLogic)
The internal DSL used to map arbitrary model strings from API responses to standardized internal IDs.
*   **Operators**: Includes `equals`, `starts_with`, `contains`, `regex`, `or`, and `and` `[packages/python/genai_prices/types.py:48-59]()`.
*   **Implementation**: Handled by the `MatchLogic` union type which uses a discriminator to route matching logic `[packages/python/genai_prices/types.py:43-59]()`.

### Extractors
Configuration objects that define how to pull usage numbers (tokens) and model names out of a provider's JSON response.
*   **Mappings**: Define a `path` (location in JSON) and a `dest` (internal field like `input_tokens`) `[packages/python/genai_prices/types.py:20-21]()`.
*   **ArrayMatch**: A specialized extractor tool used to find data within a list by matching a field value (e.g., finding the "AUDIO" modality in a list of usage details) `[packages/python/genai_prices/types.py:81-92]()`.

### fallback_model_providers
A configuration field in provider YAMLs that allows one provider to inherit model definitions and pricing from another.
*   **Example**: Google Vertex AI may fallback to `anthropic` for Claude model definitions hosted on its platform `[prices/providers/google.yml:104-105]()`.

### Natural Language to Code Entity Space: Extraction
The following diagram bridges the gap between raw API response data and the code entities responsible for processing it.

**Diagram: Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / Data Space"
        R["JSON Response Body"]
        MT["'gpt-4o' (Model String)"]
        UT["'usage' (Token Count)"]
    end

    subgraph "Code Entity Space (Python/JS)"
        E["UsageExtractor [types.py]"]
        M["UsageExtractorMapping [types.py]"]
        P["Provider.extract_usage() [types.py]"]
        U["Usage (Class) [types.py]"]
    end

    R --> P
    P --> E
    E --> M
    M -- "path: 'usage.prompt_tokens'" --> UT
    M -- "dest: 'input_tokens'" --> U
    E -- "model_path: 'model'" --> MT
```
Sources: `[packages/python/genai_prices/types.py:20-21]()`, `[packages/python/genai_prices/types.py:121-126]()`, `[prices/providers/google.yml:21-66]()`.

## Tooling Terms

### uv
The Python package and project manager used for the monorepo. It handles virtual environments, dependency resolution, and workspace management `[uv.lock:1-18]()`.

### uprev
Refers to the `uprev.sh` script used to synchronize versions across the Python and JavaScript packages and update the project versioning `[uprev.sh:1-10]()`.

### Trusted Publishing
A security feature used in GitHub Actions to publish to PyPI and npm without long-lived secrets. It uses OIDC (OpenID Connect) to verify the workflow's identity `[.github/workflows/ci.yml:140-167]()`.

### alls-green
A GitHub Action job (`check`) that aggregates the status of multiple CI checks (linting, Python tests, JS tests) into a single status. This is used for branch protection rules `[.github/workflows/ci.yml:105-114]()`.

### Lowest-direct Resolution
A testing strategy where dependencies are installed at their minimum allowed versions defined in `pyproject.toml`. This ensures the library remains compatible with the oldest supported versions of its dependencies `[.github/workflows/ci.yml:58-61]()`.

### Entity Mapping: Build & Distribution
This diagram shows how source configurations become distributed packages.

**Diagram: Build and Distribution Flow**
```mermaid
graph LR
    subgraph "Source Space"
        Y["Provider YAMLs (e.g., anthropic.yml)"]
        S["JSON Schema (.schema.json)"]
    end

    subgraph "Build Entity Space"
        B["build.py (Script)"]
        D["data.json (Artifact)"]
    end

    subgraph "Package Space"
        PY["genai-prices (PyPI)"]
        JS["@pydantic/genai-prices (npm)"]
    end

    Y --> B
    S --> B
    B --> D
    D -- "Injected into" --> PY
    D -- "Bundled via Vite" --> JS
```
Sources: `[.github/workflows/ci.yml:138-167]()`, `[packages/python/pyproject.toml:1-10]()`, `[packages/js/package.json:1-9]()`.

Sources:
* `[packages/python/genai_prices/types.py:1-251]()`
* `[prices/data.json:1-100]()`
* `[prices/providers/google.yml:1-248]()`
* `[.github/workflows/ci.yml:1-168]()`
* `[packages/python/pyproject.toml:1-59]()`
* `[packages/js/package.json:1-93]()`
* `[uv.lock:1-18]()`