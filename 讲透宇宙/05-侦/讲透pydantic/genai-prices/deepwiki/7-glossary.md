<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 7 Glossary · fetched 2026-11-25 -->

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