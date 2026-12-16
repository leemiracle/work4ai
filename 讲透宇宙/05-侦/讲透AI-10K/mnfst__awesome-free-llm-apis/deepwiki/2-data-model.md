<!-- source: DeepWiki mcp.deepwiki.com · repo mnfst/awesome-free-llm-apis · page 2 Data Model · fetched 2026-11-19 -->

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)

</details>



This page provides a high-level overview of the data model used in the `awesome-free-llm-apis` project. The core of this project is `data.json` [data.json:1-1253](), which serves as the canonical registry for all free-tier LLM APIs and inference providers. It is the single source of truth from which the `README.md` [README.md:1-1]() is generated and against which providers are verified.

The data model is structured to capture essential information about each provider and their available models, including their free-tier constraints, API endpoints, and supported modalities. This page will introduce the main components of `data.json` and how they relate to the overall project. For detailed specifications and examples, refer to the child pages.

## The `data.json` Registry

The `data.json` file [data.json:1-1253]() is a JSON array of provider objects, each containing information about a specific LLM provider or inference service. It also includes top-level metadata such as `lastUpdated` [data.json:2-2](), `footnotes` [data.json:1240-1240](), and `glossary` [data.json:1247-1247]().

The structure is designed to be easily machine-readable for automated processing (e.g., README generation, verification) and human-readable for direct inspection.

### `data.json` Structure Overview

```mermaid
graph TD
    A["data.json"] --> B["lastUpdated: String"]
    A --> C["providers: Array<ProviderObject>"]
    A --> D["footnotes: Array<FootnoteObject>"]
    A --> E["glossary: Array<GlossaryObject>"]

    C --> F["ProviderObject"]
    F --> G["name: String"]
    F --> H["category: String ('provider_api' | 'inference_provider')"]
    F --> I["country: String"]
    F --> J["flag: String (Emoji)"]
    F --> K["url: String (Provider Website)"]
    F --> L["baseUrl: String (API Endpoint)"]
    F --> M["description: String"]
    F --> N["footnoteRef: Number | null"]
    F --> O["models: Array<ModelObject>"]

    O --> P["ModelObject"]
    P --> Q["id: String (Model Identifier)"]
    P --> R["name: String (Display Name)"]
    P --> S["context: String (Context Window)"]
    P --> T["maxOutput: String (Max Output Tokens)"]
    P --> U["modality: String"]
    P --> V["rateLimit: String"]
```
Sources: [data.json:1-1253]()

For a comprehensive breakdown of each field, its data type, and expected values, see [data.json Schema Reference](#2.1).

## Provider Categories: `provider_api` vs. `inference_provider`

The `category` field [data.json:6-6]() within each provider object is crucial, distinguishing between two main types of LLM services: `provider_api` and `inference_provider`. This distinction impacts how they are used, their typical base URLs, and their compatibility with standard SDKs like OpenAI's.

*   **`provider_api`**: These are direct API endpoints offered by the LLM developers themselves (e.g., Google Gemini [data.json:149-150](), Cohere [data.json:49-50]()). They often have their own SDKs and specific authentication methods.
*   **`inference_provider`**: These are services that host various LLMs (often open-source) and provide a unified API interface, frequently compatible with the OpenAI SDK. Examples include Perplexity AI [data.json:300-301]() and OpenRouter [data.json:270-271]().

Understanding this categorization is vital for both users looking to integrate these APIs and contributors adding new entries. For a detailed explanation, examples, and implications for usage, refer to [Provider APIs vs Inference Providers](#2.2).

---

