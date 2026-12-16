<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 3 Data Structure and Providers · fetched 2026-11-25 -->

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

