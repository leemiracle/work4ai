<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 1 Overview · fetched 2026-11-25 -->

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

