# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [contributing.md](contributing.md)
- [data.json](data.json)
- [license](license)

</details>



`awesome-free-llm-apis` is a data-driven catalog and maintenance framework for LLM APIs offering permanent free tiers. Rather than maintaining manually formatted markdown lists, the project establishes a machine-readable single source of truth (`data.json`) from which the primary user-facing documentation (`README.md`), automated health verification harnesses, and AI agent skills are derived.

```mermaid
graph TD
    UserReq["Free LLM APIs Catalog"] --> DataJson["data.json Registry"]
    DataJson --> ReadmeGen["README.md Generator"]
    DataJson --> VerifyHarness["Verification Harness"]
    DataJson --> AgentSkill["SKILL.md Agent Skill"]

    sub-1["Natural Language Space"]
    sub-2["Code Entity Space"]
```
*Sources: `README.md:1-35` [README.md](), `data.json:1-12` [data.json]()*

The system ensures that providers listed meet strict permanence criteria (no trial-only credits, no mandatory credit card upfront) through structured validation and automated build pipelines. 

For detailed information on the repository structure, conventions, and reading the generated provider catalog, see the child pages below:
- [Repository Layout and Conventions](#1.1)
- [The Provider Catalog (README)](#1.2)

```mermaid
graph LR
    NL1["Provider Submission"] --> Code1["contributing.md"]
    NL2["Canonical Data Store"] --> Code2["data.json"]
    NL3["Automated Documentation"] --> Code3["README.md"]
    NL4["Health Verification"] --> Code4[".verify/"]

    sub-1["Natural Language Space"]
    sub-2["Code Entity Space"]
```
*Sources: `contributing.md:1-19` [contributing.md](), `data.json:1-5` [data.json]()*

## Core Components

The architecture relies on several interconnected layers:
* **Canonical Registry (`data.json`)**: Contains structured metadata for every provider, including base URLs, authentication types, supported models, context windows, max output tokens, modalities, and explicit rate limits [data.json:1-47].
* **Documentation Pipeline**: Automatically compiles the JSON registry into a clean, human-readable markdown catalog (`README.md`), preventing manual drift [README.md:36-121, contributing.md:5-8].
* **Verification Harness**: Automated scripts that test connectivity and model responses against provider endpoints using environment configurations.
* **Agent Integration (`SKILL.md`)**: Structured skill definitions that allow AI agents to parse the repository data and select appropriate free-tier endpoints dynamically.

Sources: `README.md:1-35` [README.md](), `data.json:1-12` [data.json](), `contributing.md:1-8` [contributing.md]()

---

# Page: Repository Layout and Conventions

# Repository Layout and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [contributing.md](contributing.md)
- [license](license)
- [media/awesome-free-llm-apis.png](media/awesome-free-llm-apis.png)
- [media/manifest-logo-dark.png](media/manifest-logo-dark.png)
- [media/manifest-logo-light.png](media/manifest-logo-light.png)

</details>



This page provides a detailed tour of the `awesome-free-llm-apis` repository's structure, conventions, and licensing. Understanding this layout is crucial for contributors and users to navigate the codebase effectively and comprehend how different components interact.

## Directory Structure

The repository is organized into several key directories and files, each serving a specific purpose in maintaining the catalog of free-tier LLM APIs.

```mermaid
graph TD
    A[Repository Root] --> B(data.json)
    A --> C(scripts/)
    A --> D(.verify/)
    A --> E(free-llm-apis/)
    A --> F(media/)
    A --> G(.github/)
    A --> H(license)
    A --> I(.gitignore)

    C --> C1(generate-readme.js)
    C --> C2(verify-providers.js)
    D --> D1(reports/)
    D --> D2(state.json)
    E --> E1(SKILL.md)
    E --> E2(references/)
    G --> G1(workflows/)
    G1 --> G1a(generate-readme.yml)
    G1 --> G1b(verify-providers.yml)
    E2 --> E2a(provider-apis.md)
    E2 --> E2b(inference-providers.md)
```
**Diagram 1: Repository Directory Structure**

Sources: [contributing.md:1-10](), [media/manifest-logo-dark.png:1-30](), [media/manifest-logo-light.png:1-33](), [.gitignore:1](), [media/awesome-free-llm-apis.png:1-34](), [license:1-121]()

### `data.json`

The `data.json` file is the single source of truth for all information about the free-tier LLM APIs listed in the catalog. It contains structured data for each provider, including their name, URL, base URL, description, and a list of models with their specifications. This file is central to the repository's automation, as the `README.md` is generated directly from its contents [contributing.md:6-7]().

Sources: [contributing.md:6-7]()

### `scripts/`

This directory houses the JavaScript files responsible for generating the `README.md` and verifying the listed providers.

*   `generate-readme.js`: This script reads `data.json` and programmatically constructs the `README.md` file. It ensures consistency and accuracy in the catalog's presentation.
*   `verify-providers.js`: This script is part of the verification harness, designed to check the health and availability of the listed LLM APIs.

Sources: [contributing.md:6-7]()

### `.verify/`

This directory is used by the verification harness to store reports and state information from the provider verification process.

*   `reports/`: Contains detailed JSON reports of the verification runs, indicating the status of each provider and model.
*   `state.json`: Stores the current state of the verification process, which can be used to track changes or resume interrupted runs.

### `free-llm-apis/`

This directory contains assets related to the "free-llm-apis" agent skill.

*   `SKILL.md`: This Markdown file outlines the agent skill, guiding users on how to select and configure a free provider.
*   `references/`: This subdirectory provides detailed setup guides for various providers.
    *   `provider-apis.md`: Reference documentation for provider APIs.
    *   `inference-providers.md`: Reference documentation for inference providers.

### `media/`

This directory stores branding assets and images used throughout the repository.

*   `manifest-logo-dark.png`: A dark-themed logo for the project [media/manifest-logo-dark.png:1-30]().
*   `manifest-logo-light.png`: A light-themed logo for the project [media/manifest-logo-light.png:1-33]().
*   `awesome-free-llm-apis.png`: The primary logo for the repository [media/awesome-free-llm-apis.png:1-34]().

Sources: [media/manifest-logo-dark.png:1-30](), [media/manifest-logo-light.png:1-33](), [media/awesome-free-llm-apis.png:1-34]()

### `.github/`

This directory contains GitHub-specific configurations, primarily for GitHub Actions workflows.

*   `workflows/`: This subdirectory defines automated workflows.
    *   `generate-readme.yml`: A workflow that triggers the `generate-readme.js` script, typically on pushes to `data.json`, to keep the `README.md` updated.
    *   `verify-providers.yml`: A workflow that runs the `verify-providers.js` script to regularly check the status of the listed APIs.

## Licensing

The content of this repository is licensed under the Creative Commons CC0 1.0 Universal Public Domain Dedication [license:3-5](). This means that the work is dedicated to the public domain, allowing anyone to use, modify, and distribute it for any purpose, including commercial, without needing permission or attribution. The Creative Commons Corporation explicitly states that it is not a law firm and provides the information "as-is" [license:5-12]().

Sources: [license:3-5](), [license:5-12]()

## `.gitignore`

The `.gitignore` file specifies intentionally untracked files that Git should ignore. In this repository, it includes `.claude/` [.gitignore:1](), indicating that Claude-related configuration or temporary files should not be committed to the repository.

Sources: [.gitignore:1]()

## Branding Assets

The `media/` directory contains various branding assets, primarily PNG images, used for the project's visual identity. These include different versions of the project logo to suit various display contexts.

```mermaid
graph TD
    A[Branding Assets] --> B("media/awesome-free-llm-apis.png")
    A --> C("media/manifest-logo-dark.png")
    A --> D("media/manifest-logo-light.png")
```
**Diagram 2: Branding Assets**

Sources: [media/manifest-logo-dark.png:1-30](), [media/manifest-logo-light.png:1-33](), [media/awesome-free-llm-apis.png:1-34]()

---

# Page: The Provider Catalog (README)

# The Provider Catalog (README)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains how to interpret the `README.md` file, which serves as the primary catalog of free-tier LLM APIs. It details the structure, content, and specific fields within the README, including the distinction between provider API and inference provider sections, model tables, rate-limit columns, and footnotes.

## README Structure Overview

The `README.md` [README.md:1-336]() is a generated document that provides a human-readable overview of all free LLM APIs listed in the `data.json` [data.json:1-1000]() file. It begins with a header section [README.md:1-28]() containing branding and a brief description. This is followed by a table of contents [README.md:30-34]() that links to the main sections: "Provider APIs" and "Inference providers", and a "Glossary".

The core content is organized into two main categories: "Provider APIs" [README.md:36-120]() and "Inference providers" [README.md:121-336](). Each category lists individual providers, with detailed information about their free-tier offerings.

### README Generation Process

The `README.md` is automatically generated from `data.json` by the `generate-readme.js` script [scripts/generate-readme.js:1-129](). This ensures that the catalog is always up-to-date with the latest information from the single source of truth. The generation process involves reading the `data.json` file, formatting the data, and assembling the Markdown content.

```mermaid
graph TD
    A["data.json (Source of Truth)"] --> B{{"scripts/generate-readme.js"}}
    B --> C["README.md (Generated Catalog)"]
    C --> D["User (Reads Catalog)"]
```
Title: README Generation Flow
Sources: [README.md:1-336](), [scripts/generate-readme.js:1-129](), [data.json:1-1000]()

## Provider API vs. Inference Provider Sections

The `README.md` categorizes LLM APIs into two distinct sections:

1.  **Provider APIs** [README.md:36-120](): These are APIs offered directly by the companies that develop or fine-tune the LLM models themselves. Examples include Aion Labs [README.md:40-52](), Cohere [README.md:53-72](), Google Gemini [README.md:73-92](), Mistral AI [README.md:93-108](), and Z AI (Zhipu AI) [README.md:109-120]().
2.  **Inference Providers** [README.md:121-336](): These are third-party platforms that host open-weight models from various sources. They act as intermediaries, providing access to a range of models that they do not necessarily develop. An example is Cloudflare Workers AI [README.md:125-131]().

This distinction is crucial for understanding the origin and potential implications (e.g., data usage policies, model ownership) of using a particular free LLM API.

Sources: [README.md:36-120](), [README.md:121-336]()

## Provider Details and Model Tables

Each provider entry in the `README.md` follows a consistent structure:

1.  **Provider Name and Link**: The name of the provider, hyperlinked to their API key page [README.md:40]().
2.  **Country Flag**: An emoji flag indicating the provider's country of origin [README.md:40]().
3.  **Free-tier Description**: A brief summary of the free-tier offering, including any specific limitations or requirements (e.g., "Permanent free tier, no credit card required" [README.md:42](), "Free 'Trial' API key, no credit card" [README.md:55]()).
4.  **Base URL**: The base URL for making API requests to that provider [README.md:45](). The `README.md` also notes that "All endpoints are OpenAI SDK-compatible unless noted" [README.md:15]().
5.  **Model Table**: A detailed table listing the models available from that provider on the free tier.

### Model Table Columns

The model tables [README.md:47-52]() provide key information for each model:

*   **Model Name**: The identifier for the model (e.g., `aion-labs/aion-2.0` [README.md:48](), `Command A+ (218B)` [README.md:61]()).
*   **Context**: The maximum input context window size, typically in tokens (e.g., `128K` [README.md:48](), `1M` [README.md:81]()).
*   **Max Output**: The maximum output length the model can generate, typically in tokens (e.g., `32K` [README.md:48](), `65K` [README.md:81]()).
*   **Modality**: The types of data the model can process or generate (e.g., `Text (reasoning)` [README.md:48](), `Text + Image` [README.md:61](), `Text + Image + Audio + Video` [README.md:81]()).
*   **Rate Limit**: Specific constraints on API usage, such as requests per minute (RPM), requests per day (RPD), tokens per minute (TPM), or concurrent requests (e.g., `15 RPM, 20K TPD` [README.md:48](), `20 RPM` [README.md:61](), `1 concurrent request` [README.md:117]()).

Sources: [README.md:40-52](), [README.md:53-72](), [README.md:73-92](), [README.md:93-108](), [README.md:109-120](), [README.md:125-131]()

## Rate Limit Columns

The "Rate Limit" column in the model tables is critical for understanding the usage constraints of each free-tier model. It specifies how many requests or tokens can be processed within a given time frame. Common abbreviations used include:

*   **RPM**: Requests Per Minute (e.g., `15 RPM` [README.md:48]())
*   **RPD**: Requests Per Day (e.g., `1,500 RPD` [README.md:81]())
*   **TPD**: Tokens Per Day (e.g., `20K TPD` [README.md:48]())
*   **TPM**: Tokens Per Minute (e.g., `500K TPM` [README.md:101]())
*   **RPS**: Requests Per Second (e.g., `~1 RPS` [README.md:101]())
*   **Concurrent requests**: The number of simultaneous requests allowed (e.g., `1 concurrent request` [README.md:117]()).

A dash (`—`) indicates that the rate limit information is not specified or is unlimited within the free tier.

Sources: [README.md:48](), [README.md:81](), [README.md:101](), [README.md:117]()

## Footnotes

The `README.md` includes footnotes to provide additional context or important disclaimers. These are referenced within the text using a superscript number (e.g., `[^1]` [README.md:75](), `[^13]` [README.md:95](), `[^12]` [README.md:111](), `[^11]` [README.md:127]()) and detailed at the end of the document in a dedicated "Footnotes" section [README.md:309-336]().

Footnotes often clarify:
*   Data usage policies (e.g., "Free-tier prompts may be used by Google to improve products." [README.md:75]())
*   Specific terms of service for the free tier (e.g., "Non-commercial use only." [README.md:56]())
*   Opt-out options for data usage (e.g., "free-mode prompts may be used to train Mistral models unless you opt out." [README.md:95]())

Sources: [README.md:75](), [README.md:95](), [README.md:111](), [README.md:127](), [README.md:309-336]()

---

# Page: Data Model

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

# Page: data.json Schema Reference

# 2.1 data.json Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [data.json](data.json)
- [license](license)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for the **data.json** file schema, which serves as the canonical registry and single source of truth for the *awesome-free-llm-apis* project. It details the structure and semantics of the top-level keys, the fields of provider objects, the nested model objects, and the notation standards used throughout the dataset. The explanations include insight into how this data model drives key repository features such as README generation, verification, and the free-llm-apis agent skill.

Being a leaf page, this document focuses solely on schema and notation without branching into related conceptual topics (covered elsewhere in the docs).

---

## 1. Top-Level Keys in data.json

The root JSON object of `data.json` contains the following principal keys:

| Key          | Type       | Description                                                                                         |
|--------------|------------|-------------------------------------------------------------------------------------------------|
| `lastUpdated` | string     | ISO-format date string for when the data was last modified.                                      |
| `providers`  | array      | Array of provider objects, each describing an LLM API provider's metadata and available models. |
| `footnotes`  | array      | Optional array of footnotes referenced in provider/model entries for extra clarification.       |
| `glossary`   | object     | Optional glossary definitions mapping terms used in data.json to explanatory text.              |

### Details:
- **`lastUpdated`** acts as a global version marker, enabling verification and update automation to detect data staleness.
- **`providers`** is the primary dataset enumerating API providers, their general attributes, and the models they expose.
- **`footnotes`** allow indexed explanatory notes to express special conditions or clarifications, reducing redundancy.
- **`glossary`** supports consistent terminology and helps maintain clarity for key concepts referenced in the dataset.

---

## 2. Provider Object Fields

Each entry in the `providers` array is a JSON object encapsulating all data necessary to describe an LLM API provider at a high level alongside its model offerings.

| Field          | Type   | Required | Description                                                                                       |
|----------------|--------|----------|-------------------------------------------------------------------------------------------------|
| `name`         | string | Yes      | The official provider name e.g., `"Cohere"` or `"Aion Labs"`.                                   |
| `category`     | string | Yes      | Either `"provider_api"` or `"inference_provider"` specifying the kind of API integration.       |
| `country`      | string | Yes      | ISO 3166-1 alpha-2 country code of the provider's headquarters.                                 |
| `flag`         | string | Yes      | Unicode emoji flag corresponding to the country code, e.g., `"🇺🇸"`.                           |
| `url`          | string | Yes      | The public URL where users can signup/get API keys for the provider.                            |
| `baseUrl`      | string | Yes      | The root REST API base URL for making requests.                                                |
| `description`  | string | Yes      | Short factual summary including free tier, credit card requirements, limitations.              |
| `footnoteRef`  | int/null | No     | Optional numeric link to a footnote clarifying special conditions about this provider.          |
| `models`       | array  | Yes      | List of model objects provided by this API.                                                    |

### Data Flow and Usage:
- This provider object populates sections in the generated README under provider API or inference provider lists.
- The baseUrl and metadata guide the verification checks, skill routing, and SDK compatibility layers.
- `footnoteRef` references enable concise and standardized conditions (e.g. free tier exceptions).
- Country and flag fields support geographic filtering and regional categorization in the UI.

---

## 3. Model Object Fields

Nested within each provider's `models` array are individual model entries capturing critical capabilities and constraints.

| Field        | Type   | Required | Description                                                                                |
|--------------|--------|----------|--------------------------------------------------------------------------------------------|
| `id`         | string | Yes      | Globally unique identifier, often with provider prefix, for the model: `"cohere/command-a-03-2025"`. |
| `name`       | string | Yes      | Human-readable model name or version string.                                              |
| `context`    | string | Yes      | Maximum input context window size, noted with suffix `K` (thousands of tokens) or `M` (millions).  |
| `maxOutput`  | string | Yes      | Maximum output token capability per request. Same notation style as context.              |
| `modality`   | string | Yes      | Modalities supported by the model e.g. `"Text"`, `"Text + Image"`, or `"Text (reasoning)"`.|
| `rateLimit`  | string | Yes      | Rate limiting info as requests per minute/day, tokens per day, etc., e.g., `"15 RPM, 20K TPD"`. |

### Notes on Model Values:
- Context and maxOutput use simplified notation: `128K` = 128,000 tokens, `1M` = 1,000,000 tokens, `~32K` denotes approximate.
- Modality field clarifies supported input-output patterns for intelligent routing and UI filters.
- Rate limits unify diverse free-tier policies into a concise format supporting enforcement simulations and user transparency.

---

## 4. Notation Standards

The `data.json` schema adopts standardized lexical conventions to maintain clarity and consistency across providers:

| Semantic        | Notation Example | Explanation                                                  |
|-----------------|------------------|--------------------------------------------------------------|
| Token counts    | `128K`, `1M`, `~32K` | K = thousands, M = millions, `~` prefix means approximate. |
| Rate limits    | `15 RPM, 20K TPD` | RPM = Requests Per Minute, RPD = Requests Per Day, TPD = Tokens Per Day |
| Categories    | `"provider_api"`, `"inference_provider"` | Defines two main API types recognized by downstream tooling. |

The consistency of notation was designed to ease automated parsing by the generator scripts (`scripts/generate-readme.js`), the verification harness (`.verify/verify-providers.js`), and the free-llm-apis skill (`free-llm-apis/skill/`).

---

## 5. Implementation and Data Flow

### Data Source

- The entire catalog originates from the JSON file `data.json` located at the repo root.
- This file is the base input read by the README generator and the verification system.

### Key Classes/Functions

- **README Generator (`scripts/generate-readme.js`)**:
  - Reads and parses `data.json`.
  - Invokes functions such as `buildProviderSection()`, `buildTable()`, `alignTable()` to convert provider and model data into markdown tables.
  - Applies notation formatting for rates, context, etc.
- **Verification System (`.verify/verify-providers.js`)**:
  - Loads `data.json`.
  - Iterates over provider `baseUrl` and `models`.
  - Calls provider-specific API samples, checking rate limits and key validity.
  - Produces pass/fail verdicts in the `.verify/` folder.
- **Agent Skill (`free-llm-apis/skill/`)**:
  - Uses the provider and model metadata for provider selection and tuning advice.
  - Employs fields such as `category` and `modality` to specialize skill behavior.

### System Interactions Diagram: Natural Language to Code Entities

```mermaid
flowchart TD
  NL["Natural Language: data.json"]
  GJS["scripts/generate-readme.js"]
  VPJS[".verify/verify-providers.js"]
  SK["free-llm-apis/skill/"]
  DS["File: data.json"]
  
  NL -->|contains| DS
  DS -->|input| GJS
  DS -->|input| VPJS
  DS -->|input| SK
  GJS -->|"calls buildProviderSection()"| GJS_func["buildProviderSection()"]
  GJS -->|"calls buildTable()"| GJS_func2["buildTable()"]
  VPJS -->|"checks baseUrl and models"| VPJS_func["verifyProviders()"]
  SK -->|"uses provider/models metadata"| SK_func["Skill workflow handlers"]
```

### Data Flow Summary

- The **data.json** file acts as the central data source.
- The **generator script** uses it to produce the user-facing README with tables and provider details derived from schema.
- The **verification harness** consumes the same data to perform automated health checks and usage compliance testing.
- The **agent skill** loads the data to guide skill invocation, user choices, and configuration.

---

## 6. Schema Example (Excerpt)

```json
{
  "lastUpdated": "2026-10-05",
  "providers": [
    {
      "name": "Aion Labs",
      "category": "provider_api",
      "country": "IL",
      "flag": "🇮🇱",
      "url": "https://www.aionlabs.ai/app/api-keys/",
      "baseUrl": "https://api.aionlabs.ai/v1",
      "description": "Permanent free tier, no credit card required. 15 RPM, 20K tokens/day.",
      "footnoteRef": null,
      "models": [
        {
          "id": "aion-labs/aion-2.0",
          "name": "aion-labs/aion-2.0",
          "context": "128K",
          "maxOutput": "32K",
          "modality": "Text (reasoning)",
          "rateLimit": "15 RPM, 20K TPD"
        }
      ]
    }
  ],
  "footnotes": [
    "1. Free tier prompts may be used by Google to improve products."
  ],
  "glossary": {
    "RPM": "Requests per minute",
    "TPD": "Tokens per day"
  }
}
```

---

## 7. Summary Table for Provider and Model Fields

| Object   | Field         | Type         | Description                            |
|----------|---------------|--------------|------------------------------------|
| Provider | `name`        | string       | Provider name                       |
| Provider | `category`    | string       | One of `"provider_api"`, `"inference_provider"` |
| Provider | `country`     | string       | Two-letter country code             |
| Provider | `flag`        | string       | Country flag emoji                  |
| Provider | `url`         | string       | Signup/API key URL                  |
| Provider | `baseUrl`     | string       | REST API base URL                   |
| Provider | `description` | string       | Free tier and credit card info     |
| Provider | `footnoteRef` | integer/null | Index to footnotes array            |
| Provider | `models`      | array        | List of model objects               |
| Model    | `id`          | string       | Globally unique model identifier   |
| Model    | `name`        | string       | Human readable model name           |
| Model    | `context`     | string       | Max tokens input window             |
| Model    | `maxOutput`   | string       | Max tokens output window            |
| Model    | `modality`    | string       | Input-output modality description   |
| Model    | `rateLimit`   | string       | Rate limiting info                  |

---

## 8. Notation Standardization References

The data notation standards employed throughout the JSON file are documented in the contribution guidelines to ensure external contributors maintain format consistency and semantic clarity when adding new providers or models:

- Use suffixes `K` for thousands and `M` for millions in token counts.
- Use commas in rate limits to separate multiple limits (e.g. `"30 RPM, 14,400 RPD"`).
- Apply footnotes to indicate exceptions or special policies (referenced by `footnoteRef`).
- All providers must have permanent free tiers without credit-card requirements as per inclusion criteria.

See [contributing.md:11-34]() for elaboration on formatting and inclusion requirements.

---

# Appendix: Glossary (as per data.json structure)

- **RPM**: Requests per minute.
- **RPD**: Requests per day.
- **TPD**: Tokens per day.
- **Modality**: Supported data input/output types, e.g., text, image, audio, video.
- **Category**: Distinguishes between provider API and inference provider types.

---

# Summary

The **data.json** schema is a structured JSON document centralizing provider and model metadata to power *awesome-free-llm-apis* tooling. Its top-level keys organize providers, temporal metadata, footnotes, and glossary references. Provider objects describe the API's organizational and operational details, while model objects list key capabilities and limits.

Strict notation standards and semantic conventions ensure consistent integration into generation, verification, and skill modules, enabling automated workflows to maintain an accurate and vetted catalog.

---

Sources:  
- `data.json:1-215`  
- `contributing.md:11-35`

---

# Page: Provider APIs vs Inference Providers

# Provider APIs vs Inference Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data.json](data.json)

</details>



## Purpose and Scope

This page defines the core architectural and organizational taxonomy used throughout `awesome-free-llm-apis`. It details the distinction between **Provider APIs** (first-party services operated by foundation model creators) and **Inference Providers** (third-party hosting platforms serving open-weight models). This classification governs schema design in `data.json`, documentation generation in `README.md`, and execution paths in the verification harness.

Sources: [README.md:30-131](), [data.json:1-10]()

---

## 1. Categorization Taxonomy in `data.json`

The repository categorizes every registered entry under a strict structural division via the `category` attribute within `data.json` [data.json:3-10](). This schema field dictates how entries are processed by generator scripts and presented in the canonical catalog [README.md:30-35]().

```mermaid
graph TD
    DataJson["data.json Registry"] --> ProvidersArray["providers[]"]
    ProvidersArray --> Cat1["category: provider_api"]
    ProvidersArray --> Cat2["category: inference_provider"]
    Cat1 --> Render1["README Section: Provider APIs"]
    Cat2 --> Render2["README Section: Inference Providers"]
```
*Sources: [README.md:30-35](), [data.json:3-10]()*

---

## 2. Provider APIs (First-Party Services)

### Characteristics and Examples
Provider APIs are services operated directly by the organizations that train, fine-tune, or own the underlying proprietary or open-weight foundation models [README.md:36-38](). Examples include Aion Labs, Cohere, Google Gemini, Mistral AI, and Zhipu AI (Z AI) [README.md:40-120](). 

### Base URLs and Endpoint Design
First-party provider APIs typically expose standard versioned REST endpoints that closely mirror or fully implement OpenAI-compatible route structures (e.g., `/v1/chat/completions` or `/v2`) [README.md:44,57,77]().

```json
{
  "name": "Aion Labs",
  "category": "provider_api",
  "baseUrl": "https://api.aionlabs.ai/v1"
}
```
*Sources: [README.md:44](), [data.json:5-10]()*

### Free-Tier Constraints
- **Rate Limits**: Often governed by strict Request Per Minute (RPM), Request Per Day (RPD), Token Per Minute (TPM), or Token Per Day (TPD) constraints [README.md:42,83,101]().
- **Data Usage Policies**: Some first-party providers (such as Google Gemini free tiers and Mistral AI free mode) explicitly state that free-tier prompts and completions may be utilized for product improvement or model training unless opted out [README.md:75,95]().
- **Commercial Restrictions**: Certain provider APIs (e.g., Cohere Trial keys) restrict usage strictly to non-commercial evaluation [README.md:55]().

Sources: [README.md:40-120](), [data.json:3-215]()

---

## 3. Inference Providers (Third-Party Platforms)

### Characteristics and Examples
Inference providers are third-party infrastructure platforms that host, scale, and serve a diverse catalog of open-weight models originating from various independent research labs and creators [README.md:121-123](). A prominent example cataloged in the repository is Cloudflare Workers AI [README.md:125-131]().

### Base URLs and Route Structures
Unlike first-party provider APIs which usually feature flat versioned base URLs, inference providers frequently incorporate dynamic account identifiers or platform-specific routing parameters into their `baseUrl` specifications [README.md:129]().

```json
{
  "name": "Cloudflare Workers AI",
  "category": "inference_provider",
  "baseUrl": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run"
}
```
*Sources: [README.md:129]()*

### Free-Tier Constraints
- **Resource Quotas**: Instead of traditional RPM/TPM limits, inference providers often meter usage using alternative units such as daily compute allowances (e.g., Cloudflare's Neurons/day free tier) [README.md:127]().
- **Model Availability**: Free tiers on inference platforms frequently rotate model availability or limit access to quantized versions of popular open-weight architectures.

Sources: [README.md:121-131]()

---

## 4. Architectural Routing and Execution Flow

The distinction between `provider_api` and `inference_provider` impacts how automated tooling interacts with endpoints. The verification harness (`verify-providers.js`) uses the category and `baseUrl` metadata to construct appropriate HTTP request payloads and authenticate against disparate API gateways.

```mermaid
sequenceDiagram
    participant Harness as "verify-providers.js"
    participant Registry as "data.json"
    participant TargetAPI as "API Gateway"

    Harness->>Registry: "Load provider entry and category"
    Registry-->>Harness: "Return category & baseUrl"
    alt category == provider_api
        Harness->>TargetAPI: "POST {baseUrl}/chat/completions"
    else category == inference_provider
        Harness->>TargetAPI: "POST {baseUrl}/{modelId}"
    end
    TargetAPI-->>Harness: "Return inference response / health status"
```
*Sources: [data.json:3-10]()*

Sources: [data.json:3-10]()

---

# Page: Build and Automation

# Build and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-readme.yml](.github/workflows/generate-readme.yml)
- [scripts/generate-readme.js](scripts/generate-readme.js)

</details>



The build and automation subsystem maintains synchronization between the canonical data source (`data.json`) and the rendered public catalog (`README.md`). By decoupling data entry from markdown presentation, the repository guarantees that manual updates to metadata are deterministically formatted and automatically committed without human formatting errors. 

For full details on the generation pipeline, see [generate-readme.js Generator](#3.1). For details on the continuous integration pipeline, see [GitHub Actions Workflow](#3.2).

```mermaid
graph TD
    DataJSON["data.json"] -->|read| Script["scripts/generate-readme.js"]
    Script -->|alignTable| Tables["Markdown Tables"]
    Script -->|buildProviderSection| Sections["Provider Sections"]
    Tables --> Assembler["Document Assembler"]
    Sections --> Assembler
    Assembler -->|write| ReadmeMD["README.md"]

    subgraph CodeEntitySpace
        Script
        Tables
        Sections
        Assembler
    end

    subgraph DataSpace
        DataJSON
        ReadmeMD
    end
```
Sources: [scripts/generate-readme.js:8-128](), [.github/workflows/generate-readme.yml:18-19]()

---

## 3.1 generate-readme.js Generator

The generation script acts as the primary compilation engine, transforming raw structured JSON into a formatted, human-readable markdown document. It loads the root dataset, processes provider entities by category (`provider_api` and `inference_provider`), compiles glossary definitions, and structures footnotes before outputting the final file [scripts/generate-readme.js:8-128]().

For detailed information on the parsing pipeline, table alignment algorithms, and template injection steps, refer to [generate-readme.js Generator](#3.1).

Sources: [scripts/generate-readme.js:1-129]()

---

## 3.2 GitHub Actions Workflow

To prevent drift between the source data and documentation, a GitHub Actions workflow executes automatically whenever modifications are merged into `data.json` on the default branch [.github/workflows/generate-readme.yml:3-6](). The workflow provisions a Node.js runtime environment, runs the generation script, and commits any resulting diffs back to the repository using a bot identity [.github/workflows/generate-readme.yml:10-26]().

```mermaid
graph TD
    Trigger["on:push:data.json"] -->|checkout| Runner["ubuntu-latest"]
    Runner -->|setup-node| NodeSetup["Node.js v20"]
    NodeSetup -->|run| GenScript["scripts/generate-readme.js"]
    GenScript -->|git add| GitDiff["README.md diff"]
    GitDiff -->|git commit| GitPush["Push to main"]

    subgraph CodeEntitySpace
        GenScript
    end

    subgraph WorkflowSpace
        Trigger
        Runner
        NodeSetup
        GitDiff
        GitPush
    end
```
Sources: [.github/workflows/generate-readme.yml:1-26]()

For detailed trigger configurations, permission sets, and git commit mechanics, refer to [GitHub Actions Workflow](#3.2).

---

# Page: generate-readme.js Generator

# generate-readme.js Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate-readme.js](scripts/generate-readme.js)

</details>



The `generate-readme.js` script is responsible for programmatically constructing the `README.md` file for the `awesome-free-llm-apis` repository. It acts as the central build process for the human-readable catalog, transforming structured data from `data.json` into a formatted Markdown document. This page details its implementation, data flow, and key functions.

## Purpose and Scope

The primary purpose of `generate-readme.js` is to ensure that the `README.md` is always up-to-date and consistent with the `data.json` source of truth. It automates the generation of provider sections, model tables, glossaries, and footnotes, eliminating manual errors and ensuring a standardized presentation. The script reads `data.json`, processes its contents, and writes the resulting Markdown to `README.md`.

Sources: [scripts/generate-readme.js:1-129]()

## Implementation Details

The script follows a clear pipeline: data ingestion, template application, data transformation and formatting, document assembly, and final output.

### Data Ingestion

The script begins by reading the `data.json` file, which serves as the single source of truth for all LLM API information. This JSON data is parsed into a JavaScript object, making it accessible for processing.

```javascript
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'data.json'), 'utf8'));
```

Sources: [scripts/generate-readme.js:8]()

### HEADER Template

A predefined `HEADER` constant contains the static Markdown content that appears at the very beginning of the `README.md` file. This includes the repository title, badges, a brief description, and a link to Manifest.build.

```javascript
const HEADER = `<h1 align="center">
	<a href="https://github.com/mnfst/awesome-free-llm-apis">
		<img src="media/awesome-free-llm-apis.png" width="500" alt="Awesome Free LLM APIs">
	</a>
</h1>
...
`;
```

Sources: [scripts/generate-readme.js:10-37]()

### Core Formatting and Building Functions

Several key functions are responsible for transforming the raw data into formatted Markdown components.

#### `alignTable(header, rows)`

This function takes a table header (an array of strings) and an array of table rows (each row being an array of strings) and returns a Markdown-formatted table with columns aligned. It calculates the maximum width required for each column based on the content of both the header and all rows, then pads each cell accordingly.

```javascript
function alignTable(header, rows) {
	const widths = header.map((cell, i) => {
		const longestRow = rows.reduce((max, row) => Math.max(max, row[i].length), 0);
		return Math.max(cell.length, longestRow, 3);
	});
	const pad = (cell, i) => cell + ' '.repeat(widths[i] - cell.length);
	const formatRow = cells => `| ${cells.map(pad).join(' | ')} |`;
	const separator = `| ${widths.map(w => '-'.repeat(w)).join(' | ')} |`;
	return [formatRow(header), separator, ...rows.map(formatRow)].join('\n');
}
```

Sources: [scripts/generate-readme.js:39-48]()

#### `formatModelName(name)`

This utility function formats model names. If a model name contains a slash (`/`) or a colon (`:`), it is wrapped in backticks to render as inline code in Markdown, improving readability for complex model identifiers.

```javascript
function formatModelName(name) {
	return /[/:]/.test(name) ? `\`${name}\`` : name;
}
```

Sources: [scripts/generate-readme.js:50-52]()

#### `buildTable(models)`

This function constructs a Markdown table specifically for a list of models. It defines the standard table header (`Model Name`, `Context`, `Max Output`, `Modality`, `Rate Limit`) and then uses `alignTable` to format the model data into a properly aligned table.

```javascript
function buildTable(models) {
	const header = ['Model Name', 'Context', 'Max Output', 'Modality', 'Rate Limit'];
	const rows = models.map(m => [formatModelName(m.name), m.context, m.maxOutput, m.modality, m.rateLimit]);
	return alignTable(header, rows);
}
```

Sources: [scripts/generate-readme.js:54-58]()

#### `buildProviderSection(provider)`

This is a crucial function that generates the Markdown content for a single provider. It constructs the provider's heading (linking to its URL), includes its description (with footnote reference if applicable), and lists its base URL if provided. Finally, it calls `buildTable` to embed the models associated with that provider.

```javascript
function buildProviderSection(provider) {
	const desc = provider.footnoteRef != null
		? `${provider.description} [^${provider.footnoteRef}]`
		: provider.description;
	const parts = [
		`### [${provider.name}](${provider.url}) ${provider.flag}`,
		'',
		desc,
	];
	if (provider.baseUrl != null) {
		parts.push('', `Base URL: \`${provider.baseUrl}\``);
	}
	parts.push('', buildTable(provider.models));
	return parts.join('\n');
}
```

Sources: [scripts/generate-readme.js:60-74]()

### Data Flow and Document Assembly

The script processes the `data.json` content to categorize providers and format other sections.

1.  **Provider Categorization**: Providers are filtered into two categories: `provider_api` and `inference_provider`. Both lists are then sorted alphabetically by name.
    ```javascript
    const providerAPIs = data.providers
    	.filter(p => p.category === 'provider_api')
    	.sort((a, b) => a.name.localeCompare(b.name));

    const inferenceProviders = data.providers
    	.filter(p => p.category === 'inference_provider')
    	.sort((a, b) => a.name.localeCompare(b.name));
    ```
    Sources: [scripts/generate-readme.js:76-82]()

2.  **Glossary Table**: The `glossary` entries from `data.json` are formatted into a Markdown table using `alignTable`.
    ```javascript
    const glossaryTable = alignTable(
    	['Abbreviation', 'Meaning'],
    	data.glossary.map(g => [`**${g.abbreviation}**`, g.meaning]),
    );
    ```
    Sources: [scripts/generate-readme.js:84-87]()

3.  **Footnote Lines**: Footnotes are extracted from `data.json`, sorted by their `id`, and formatted into standard Markdown footnote syntax.
    ```javascript
    const footnoteLines = data.footnotes
    	.sort((a, b) => a.id - b.id)
    	.map(f => `[^${f.id}]: ${f.text}`)
    	.join('\n');
    ```
    Sources: [scripts/generate-readme.js:89-92]()

4.  **Document Parts Assembly**: All generated sections (HEADER, table of contents, provider API sections, inference provider sections, glossary, contributing section, and footnotes) are concatenated into a single array of Markdown strings.

    ```javascript
    const parts = [
    	HEADER,
    	'',
    	'## Contents',
    	// ... other sections ...
    	providerAPIs.map(buildProviderSection).join('\n\n'),
    	// ... other sections ...
    	inferenceProviders.map(buildProviderSection).join('\n\n'),
    	// ... other sections ...
    	glossaryTable,
    	// ... other sections ...
    	footnoteLines,
    	'',
    ];
    ```
    Sources: [scripts/generate-readme.js:94-125]()

### Final Output

The assembled parts are joined into a single string, and this string is then written to `README.md` in the repository root. A confirmation message is logged to the console.

```javascript
const output = parts.join('\n');
fs.writeFileSync(path.join(ROOT, 'README.md'), output);
console.log('README.md generated successfully.');
```

Sources: [scripts/generate-readme.js:127-129]()

### Diagram: `generate-readme.js` Pipeline

```mermaid
graph TD
    A["scripts/generate-readme.js"] --> B["fs.readFileSync(data.json)"]
    B --> C{"data.json (Parsed)"}
    C -- "Filter & Sort" --> D["providerAPIs (List)"]
    C -- "Filter & Sort" --> E["inferenceProviders (List)"]
    C -- "Map" --> F["glossaryTable (Markdown)"]
    C -- "Map & Sort" --> G["footnoteLines (Markdown)"]

    subgraph "Markdown Generation"
        D -- "buildProviderSection()" --> D1["Provider API Sections"]
        E -- "buildProviderSection()" --> E1["Inference Provider Sections"]
        F --> F1["Glossary Section"]
        G --> G1["Footnotes Section"]
    end

    H["HEADER (Constant)"] --> I["parts (Array of Markdown Strings)"]
    D1 --> I
    E1 --> I
    F1 --> I
    G1 --> I
    J["Static Content (Contents, Contributing)"] --> I

    I -- "Array.join('\\n')" --> K["output (Full Markdown String)"]
    K --> L["fs.writeFileSync(README.md)"]
    L --> M["Console Log: 'README.md generated successfully.'"]
```

Sources: [scripts/generate-readme.js:4-129]()

### Diagram: Function Call Flow for Provider Section

```mermaid
graph TD
    A["scripts/generate-readme.js"] --> B["providerAPIs.map(buildProviderSection)"]
    A --> C["inferenceProviders.map(buildProviderSection)"]

    subgraph "buildProviderSection(provider)"
        B --> D["Construct Provider Header"]
        C --> D
        D --> E["Add Description (with footnoteRef)"]
        E --> F{"provider.baseUrl != null?"}
        F -- "Yes" --> G["Add Base URL"]
        F -- "No" --> H["Skip Base URL"]
        G --> I["buildTable(provider.models)"]
        H --> I
    end

    subgraph "buildTable(models)"
        I --> J["Define Table Header"]
        J --> K["models.map(m => [formatModelName(m.name), ...])"]
        K --> L["alignTable(header, rows)"]
    end

    subgraph "alignTable(header, rows)"
        L --> M["Calculate Column Widths"]
        M --> N["Pad Cells & Format Rows"]
        N --> O["Return Markdown Table String"]
    end

    subgraph "formatModelName(name)"
        K --> P{"/[/:].test(name)?"}
        P -- "Yes" --> Q["Return `name`"]
        P -- "No" --> R["Return name"]
    end

    O --> S["Return Provider Section Markdown"]
    Q --> K
    R --> K
```

Sources: [scripts/generate-readme.js:39-74]()

---

# Page: GitHub Actions Workflow

# GitHub Actions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-readme.yml](.github/workflows/generate-readme.yml)
- [scripts/generate-readme.js](scripts/generate-readme.js)

</details>



The GitHub Actions workflow automates the synchronization between the canonical data registry (`data.json`) and the project's documentation (`README.md`). Defined in `.github/workflows/generate-readme.yml` [.github/workflows/generate-readme.yml:1-26](), this pipeline ensures that whenever provider criteria, rate limits, or model lists are updated in `data.json`, the generated documentation is immediately and consistently re-built without manual developer intervention.

Sources: [.github/workflows/generate-readme.yml:1-26](), [scripts/generate-readme.js:1-129]()

---

## Trigger and Permissions Configuration

The workflow is bound exclusively to push events targeting the `main` branch, constrained by a strict file path filter [.github/workflows/generate-readme.yml:3-6](). 

* **Trigger Condition (`on.push`)**: The workflow executes only when modifications are pushed to `main` and include changes to `data.json` [.github/workflows/generate-readme.yml:3-6](). Changes to other files (such as workflows, scripts, or media assets) do not trigger this specific pipeline.
* **Job Permissions (`permissions.contents`)**: The job runs on an `ubuntu-latest` runner [._github/workflows/generate-readme.yml:10-10]() and requires explicit write access (`contents: write`) [._github/workflows/generate-readme.yml:11-12]() to successfully commit and push the regenerated `README.md` back to the repository.

```mermaid
graph TD
    A["Developer Push"] --> B["GitHub Event: push"]
    B --> C{{"Path Filter: data.json modified?"}}
    C -->|Yes| D["Trigger generate-readme.yml Job"]
    C -->|No| E["Ignore Event"]

    subgraph "Workflow Context"
    D --> F["ubuntu-latest Runner"]
    end
```
Sources: [.github/workflows/generate-readme.yml:1-13]()

---

## Execution Pipeline and Node Environment

Once triggered, the workflow provisions a clean runner environment and executes the readme generation script via Node.js [._github/workflows/generate-readme.yml:8-19]().

1. **Checkout Code (`actions/checkout@v4`)**: Clones the repository snapshot into the runner workspace [._github/workflows/generate-readme.yml:14-14]().
2. **Setup Node.js (`actions/setup-node@v4`)**: Configures Node.js runtime version `20` [.github/workflows/generate-readme.yml:15-17]().
3. **Execute Generator (`node scripts/generate-readme.js`)**: Executes the build script located at `scripts/generate-readme.js` [._github/workflows/generate-readme.yml:18-19](). This script reads `data.json`, parses provider arrays, structures markdown tables via `alignTable()` and `buildProviderSection()`, and overwrites `README.md` [scripts/generate-readme.js:4-128]().

```mermaid
graph LR
    subgraph "Workflow Steps (.github/workflows/generate-readme.yml)"
    S1["actions/checkout@v4"] --> S2["actions/setup-node@v4 (Node 20)"]
    S2 --> S3["node scripts/generate-readme.js"]
    end
    subgraph "Execution Script (scripts/generate-readme.js)"
    S3 --> E1["fs.readFileSync data.json"]
    E1 --> E2["buildProviderSection() & alignTable()"]
    E2 --> E3["fs.writeFileSync README.md"]
    end
```
Sources: [.github/workflows/generate-readme.yml:14-19](), [scripts/generate-readme.js:4-128]()

---

## Git Auto-Commit and Push Architecture

After `README.md` is regenerated by the Node.js script, the workflow configures a bot user identity, stages the documentation file, checks for actual differences, and commits/pushes the update [._github/workflows/generate-readme.yml:20-26]().

* **Bot Identity**: Configures `git config user.name` as `"github-actions[bot]"` and `git config user.email` as `"github-actions[bot]@users.noreply.github.com"` [.github/workflows/generate-readme.yml:22-23]().
* **Staging and Diff Guard**: Runs `git add README.md` followed by `git diff --staged --quiet` [.github/workflows/generate-readme.yml:24-25](). The conditional operator (`||`) ensures that a commit is triggered only if visual or structural diffs exist, preventing empty commits when a `data.json` push modifies only non-rendered metadata or comments.
* **Commit Message**: If changes are staged, commits with the standardized message `"docs: regenerate README from data.json"` [.github/workflows/generate-readme.yml:25-25]().
* **Push**: Pushes the resulting commit back to the tracking branch [.github/workflows/generate-readme.yml:26-26]().

```mermaid
graph TD
    A["README.md Regenerated"] --> B["git add README.md"]
    B --> C["git diff --staged --quiet"]
    C -->|Diff Exists| D["git commit -m docs: regenerate README from data.json"]
    C -->|No Changes| E["Skip Commit"]
    D --> F["git push to main"]
```
Sources: [.github/workflows/generate-readme.yml:20-26]()

---

# Page: Verification Harness

# Verification Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.verify/report-2026-07-30-v2.json](.verify/report-2026-07-30-v2.json)
- [scripts/verify-providers.js](scripts/verify-providers.js)

</details>



The Verification Harness is an automated health-check system designed to validate the availability, response schema, and operational status of every provider and model registered in the catalog. Executed via `scripts/verify-providers.js`, the harness queries providers using configured API keys, tests individual models against live endpoints, classifies error states, and emits structured health reports into the `.verify/` directory.

Sources: `scripts/verify-providers.js:1-6`, `.verify/report-2026-07-30-v2.json:1-15`

## 4.1. `verify-providers.js` Internals

The harness core script (`scripts/verify-providers.js`) manages command-line arguments, securely loads environment keys from `.env.verify`, and dispatches requests through provider-specific callers. It supports standard OpenAI-compatible endpoints as well as custom payload structures for services like Google Gemini, Cohere, Cloudflare, and Ollama. The engine includes timeout handling, retry logic, and base URL pings to establish precise operational verdicts (`PASS`, `FAIL`, `SKIPPED`, `UNKNOWN`).

For deep technical details on CLI flags, environment key loading, provider-specific request handlers, retry logic, and error classification classes, see [verify-providers.js Internals](#4.1).

```mermaid
graph TD
    A["CLIArguments"] --> B["scripts/verify-providers.js"]
    C[".env.verify"] --> B
    B --> D["httpRequest()"]
    D --> E["classify()"]
    E --> F["verdict()"]
```
Sources: `scripts/verify-providers.js:16-64`, `scripts/verify-providers.js:74-100`, `scripts/verify-providers.js:114-146`

Sources: `scripts/verify-providers.js:1-169`

## 4.2. Verification Reports (`.verify/`)

The verification run serializes its findings into structured JSON artifacts stored within the `.verify/` directory. These reports capture comprehensive metadata including `modelResults`, `baseUrlChecks`, latency measurements, HTTP status codes, and specific error classes. Additionally, auxiliary state files like `state.json` track historical trends to help maintainers monitor API reliability over time and diagnose intermittent regressions.

For deep technical details on the report JSON schema, state tracking, sample reports, and how to interpret failure verdicts, see [Verification Reports (.verify/)](#4.2).

```mermaid
graph TD
    A["HealthCheckRun"] --> B["scripts/verify-providers.js"]
    B --> C["modelResults"]
    B --> D["baseUrlChecks"]
    C --> E[".verify/ report-YYYY-MM-DD.json"]
    D --> E
    B --> F[".verify/ state.json"]
```
Sources: `scripts/verify-providers.js:1-6`, `.verify/report-2026-07-30-v2.json:1-15`

Sources: `.verify/report-2026-07-30-v2.json:1-50`

---

# Page: verify-providers.js Internals

# verify-providers.js Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/verify-providers.js](scripts/verify-providers.js)

</details>



This page details the internal workings of the `verify-providers.js` script used in the verification harness of the `awesome-free-llm-apis` repository. It covers the CLI interface, environment variable loading, provider-specific API callers, retry logic for calls, error classification and verdicts, custom error classes, and base URL health checking. The goal of this script is to programmatically verify the operational status of listed LLM providers and models by sending test requests and analyzing the responses.

---

## 1. Purpose and Scope

`verify-providers.js` is designed as a daily automated harness that exercises the free-tier APIs from different LLM providers cataloged in the repository. It runs CLI commands, loads API keys securely, dispatches requests with provider-specific nuances, handles retries, classifies errors into meaningful categories, sets verdicts (PASS, FAIL, SKIPPED, UNKNOWN), and performs base URL pings to validate endpoint health.

This page strictly covers the architecture and implementation details inside `scripts/verify-providers.js`. It does not cover report interpretation or agent skills which are documented separately.

---

## 2. CLI Flags and Environment Key Loading

### CLI Flags

- `--out <file>` (required unless `--self-test` is present): Output path to the JSON verification report.
- `--provider <name>` (optional): Restrict the run to a specific provider by name.
- `--model <id>` (optional): Restrict verification to a particular model id.
- `--self-test` (optional): Runs an internal self-test mode instead of live verification.

The argument parsing is implemented by iterating over `process.argv` and extracting values for key flags. Lack of `--out` and `--self-test` leads to an immediate usage error and exit, ensuring mandatory output file presence during normal runs.

### Environment Variables and API Key Loading

API keys for supported providers are loaded preferentially from a local `.env.verify` file located in the repository root, falling back to environment variables if not present. The file is parsed line-by-line to extract key-value pairs matching pattern `KEY=VALUE`, stripping quotes around values. Supported keys include `GROQ_API_KEY`, `GEMINI_API_KEY`, `COHERE_API_KEY`, `CF_API_TOKEN` (Cloudflare), `OLLAMA_API_KEY`, among others.

Loaded keys are aggregated in a `KEY` object using uppercase provider codes as keys. This object is then used throughout the script for authenticating requests.

```js
const KEY = {
  GROQ: env.GROQ_API_KEY || process.env.GROQ_API_KEY,
  GEMINI: env.GEMINI_API_KEY || process.env.GEMINI_API_KEY,
  COHERE: env.COHERE_API_KEY || process.env.COHERE_API_KEY,
  CLOUDFLARE: env.CF_API_TOKEN || process.env.CF_API_TOKEN,
  OLLAMA: env.OLLAMA_API_KEY || process.env.OLLAMA_API_KEY,
  // etc.
};
```

Sources: `scripts/verify-providers.js:10-64`()

---

## 3. Provider-Specific Callers and Request Dispatch

The script includes specialized caller functions for different providers to accommodate each API's unique request and response format.

### Generic HTTP Request Helper

At the core is a reusable `httpRequest(options, body)` function which supports both HTTP and HTTPS protocols, sets JSON content headers, and returns a promise resolving with structured `{status, body}` results. It includes timeout and error event handlers.

### Provider Caller Implementations

Each provider caller accepts model info and dispatches an HTTP POST request with request body tailored to that provider’s API contract. The main callers include:

- **Standard LLM APIs** (e.g., OpenAI-like):
  Uses JSON body with prompt/completion structure, expects `choices[]` in response.

- **Gemini API Caller**:
  Uses Google Gemini-specific parameters, sends API key in headers. Incorporates retry logic for transient errors.

- **Cohere Caller**:
  Calls Cohere’s generation endpoint and parses `message.content` or `text` fields.

- **Cloudflare Caller**:
  Uses token from `CF_API_TOKEN`, calls Cloudflare's workers endpoint in a specific format.

- **Ollama Caller**:
  Custom path using Ollama API key header and parses their unique response format.

Each caller implements parsing to assert valid success responses or null on schema mismatch for further verdict classification.

```mermaid
flowchart TB
  A["verify-providers.js main loop"] --> B["Identify provider"]
  B --> C{Provider name}
  C -->|Standard| D["Standard caller: POST with prompt JSON"]
  C -->|Gemini| E["Gemini caller: add specific headers, parse response"]
  C -->|Cohere| F["Cohere caller: POST to cohere, parse message.text"]
  C -->|Cloudflare| G["Cloudflare caller: use CF token, POST request"]
  C -->|Ollama| H["Ollama caller: custom endpoint and header"]
  D & E & F & G & H --> I["Raw HTTP Request"]
  I --> J["Parsed response or null"]
  J --> K["Pass parsed response to verdict system"]
```

Sources: `scripts/verify-providers.js:74-166`()

---

## 4. Retry Logic and Sleep

Verification attempts incorporate retry logic with exponential backoff waiting. For example, the Gemini implementation retries API calls up to 3 times if the reply may indicate a transient rate limit or server failure.

The `sleep(ms)` function returns a promise delaying flow a given number of milliseconds, used to pause between retries:

```js
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
```

This retry mechanism helps smooth over intermittent network or server issues that do not reflect permanent failures.

Sources: `scripts/verify-providers.js:108-109, partial in caller functions`()

---

## 5. Error Classification and Verdicts

### Error Classification

The function `classify(status, bodyStr)` maps HTTP status codes and response content to semantic error categories:

- `AUTH` for 401/403 responses.
- `BILLING` for 402 or credit/quota errors detected in response text.
- `RATE_LIMIT` for 429.
- `SERVER` for 5xx codes.
- `NETWORK` for connection errors or 0 status.
- `NOT_FOUND` for 404 or 400 with messages indicating invalid/missing model.
- `SCHEMA` otherwise (malformed, unexpected body).

This classification aids downstream decision making by grouping errors into actionable buckets.

### Verdict Computation

The `verdict(status, bodyStr, parsed)` function applies this classification to produce a reportable verdict:

| Condition                              | Verdict  |
|--------------------------------------|----------|
| status 200 AND parsed response       | PASS     |
| status 200 AND parse failed           | UNKNOWN  |
| AUTH errors                         | SKIPPED  |
| RATE_LIMIT or SERVER errors          | UNKNOWN  |
| BILLING, NOT_FOUND, NETWORK errors | FAIL     |
| All others                          | UNKNOWN  |

These verdicts appear in the final verification report for each model tested.

Sources: `scripts/verify-providers.js:114-146`()

---

## 6. Base URL Ping and Health Checks

The script performs pings to provider base URLs using bare HTTP GET to verify endpoint availability. It parses the URL, chooses the correct protocol handler (`http` vs `https`), and checks if the response status is 200.

These checks are aggregated alongside model verification to detect infrastructural outages or invalid base URLs.

Sources: `scripts/verify-providers.js:102-104, 74-100`()

---

## 7. Custom Error Classes and Data Flow

Though not heavily relying on custom error classes, the script’s internal flow uses:

- Redaction utility `redactKeys(str)` to sanitize logs by masking API keys in request/response strings.
  
- Parser functions for different response types:
  - `parseCompletion` (standard choices array presence)
  - `parseCohereResponse` (checking for `message.content`, `text`)
  - `parseOllamaResponse` (Ollama API response format)

The overall data flow:

1. CLI args and keys loaded.
2. Loop through configured providers and models (filtered if specified).
3. For each, call provider-specific request function.
4. Receive raw HTTP response.
5. Parse with appropriate parser.
6. Compute verdict with status + parse result.
7. Write per-model verdict and any error details to output JSON.

```mermaid
flowchart TD
  AA["CLI Args & API keys"] --> BB["Provider & Model selection"]
  BB --> CC["Call provider-specific request()"]
  CC --> DD["Receive HTTP response {status, body}"]
  DD --> EE["Parse response for validity"]
  EE --> FF["Classify error & compute verdict"]
  FF --> GG["Aggregate results & write to output JSON"]
```

Sources: `scripts/verify-providers.js:69-157, 168-169 (partial), 138-146, 151-166`()

---

## 8. Summary Diagram: Natural Language to Code

This diagram bridges conceptual components with their corresponding code entities within `verify-providers.js`:

```mermaid
graph LR
  subgraph Natural_Language_Space
    NL_CLI["CLI Flags (--out, --provider, --model, --self-test)"]
    NL_Env["API Keys via .env.verify / env vars"]
    NL_Callers["Provider-Specific API callers (standard, gemini, cohere, cloudflare, ollama)"]
    NL_Retry["Retry logic and backoff"]
    NL_Errors["Error Classification & Verdicts"]
    NL_Health["Base URL Health Checks"]
  end

  subgraph Code_Entity_Space
    CE_parseArgs["args, getArg() - lines 16-23"]
    CE_envLoad["env variable loading (.env.verify) - 34-64"]
    CE_callers["callProviderX() variants - 74-166"]
    CE_retry["sleep(), retry loops - 108-109"]
    CE_classify["classify(), verdict() - 114-146"]
    CE_ping["httpRequest() with URL parse - 74-104"]
  end

  NL_CLI --> CE_parseArgs
  NL_Env --> CE_envLoad
  NL_Callers --> CE_callers
  NL_Retry --> CE_retry
  NL_Errors --> CE_classify
  NL_Health --> CE_ping
```

---

## 9. Summary Diagram: Verification Data Flow in Code

```mermaid
graph TD
  Start["Start: Read CLI args & Load Keys"]
  Select["Select Providers/Models to verify"]
  Call["Invoke Provider-Specific API Callers"]
  Req["Perform HTTP Request (httpRequest)"]
  Resp["Receive response {status, body}"]
  Parse["Parse response (parseCompletion, etc.)"]
  Class["Classify error and produce verdict"]
  Aggregate["Aggregate results in report JSON"]
  End["Write out report & exit"]

  Start --> Select --> Call --> Req --> Resp --> Parse --> Class --> Aggregate --> End
```

---

# References

For detailed usage and verification report structure, consult section 4.2 - Verification Reports (.verify/). For full contextual understanding of provider/models registry, see sections 2.1 and 2.2 in this wiki.

---

# Sources

- `scripts/verify-providers.js:1-169`()  
- `scripts/verify-providers.js:114-146`()  
- `scripts/verify-providers.js:74-104`()  
- `scripts/verify-providers.js:108-109`()  
- `scripts/verify-providers.js:151-166`()

---

# Page: Verification Reports (.verify/)

# Verification Reports (.verify/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.verify/report-2026-07-29.json](.verify/report-2026-07-29.json)
- [.verify/report-2026-07-30-v2.json](.verify/report-2026-07-30-v2.json)
- [.verify/report-2026-07-30.json](.verify/report-2026-07-30.json)
- [.verify/report-llm7-test.json](.verify/report-llm7-test.json)
- [.verify/report-ovh-llama-now.json](.verify/report-ovh-llama-now.json)
- [.verify/report-ovh-test.json](.verify/report-ovh-test.json)
- [.verify/state.json](.verify/state.json)

</details>



This section documents the **Verification Reports** generated and stored within the `.verify/` directory of the repository. These reports are the primary artifacts of the automated **verification harness** which systematically tests each provider's models for availability, correctness, and responsiveness. Understanding the JSON schema, structure, and interpretation of these reports is crucial for maintaining quality in the registry of free LLM APIs.

---

## Purpose and Scope

The verification system verifies each registered LLM model endpoint, recording health and operational metrics as structured JSON reports. This page details the content schema of reports (notably `modelResults` and `baseUrlChecks`), the role of the state file `state.json`, how to interpret common failure modes, and illustrates with real sample reports. Verification reports are leaf-level data and are not further subdivided.

---

## 1. Report JSON Schema

Verification reports are saved as JSON files in `.verify/`. They contain two key parts:

### 1.1 `modelResults`

`modelResults` is an array of objects; each object represents the verification result of a single model in the catalog. The typical schema for an entry is:

| Field           | Type          | Description                                                                                      |
|-----------------|---------------|------------------------------------------------------------------------------------------------|
| `provider`      | `string`      | Provider name exactly as in the catalog.                                                       |
| `modelId`       | `string`      | Unique model identifier string.                                                                |
| `verdict`       | `string`      | One of the verdict status codes: `PASS`, `FAIL`, `SKIPPED`, or `UNKNOWN`.                      |
| `httpStatus`    | `integer|null`| HTTP status code returned, if applicable; `null` if not present.                               |
| `latencyMs`     | `integer|null`| Request latency in milliseconds; `null` if not measured or skipped.                            |
| `errorClass`    | `string|null` | Categorized error class (e.g., `NOT_FOUND`, `RATE_LIMIT`), or `null` if none.                   |
| `responseSnippet`| `string|null`| Small snippet or summary of response/error text captured for diagnosis.                         |
| `billed`        | `boolean|null`| Indicates if the request was billed (`true`) or free (`false`); `null` if unknown/not reported.|
| `evidenceUrl`   | `string|null` | URL linking to additional evidence/logs for the failure or anomaly; `null` if none.            |

The `verdict` codes mean:

- **PASS**: Model responded successfully and as expected.
- **FAIL**: Model responded with an error or unexpected result.
- **SKIPPED**: Model test was skipped (commonly due to missing credentials or config).
- **UNKNOWN**: Result unclear, such as rate limited or ambiguous errors.

### 1.2 `baseUrlChecks`

Some reports also contain a `baseUrlChecks` array which holds probe results for the base URLs of providers, verifying their reachability before model-level tests. These include basic HTTP status and latency but are often empty if no base URL checks were performed or if integrated into model tests.

---

## 2. `state.json`

The file `.verify/state.json` records historic state information, tracking:

- **Current and past runs** (by date).
- **Failure streaks**: continuous failure counts per `provider/modelId` pair.
- The first date a failure was observed.
- Error classification to assist with triage and regression detection.

The structure is an object with keys:

- `runs`: array of string timestamps for prior verification runs.
- `streaks`: keyed by `"ProviderName/ModelId"` with value of:
  - A count of consecutive failures.
  - The date of the first failure in the streak.
  - The `errorClass` of recent failure.

This file allows maintainers to distinguish persistent errors from one-offs and optimize attention accordingly.

---

## 3. Data Flow and Implementation Overview

The lifecycle of verification reports is:

1. **Invocation**: `verify-providers.js` (described in 4.1 Verify Providers) executes, reading API keys and config from `.env.verify`.
2. **Provider and model enumeration**: it iterates over the catalog of providers and models.
3. **Model test execution**: For each model, sends test requests, capturing status, latency, response snippet, and billing info.
4. **Verdict assignment**: Determines `PASS`, `FAIL`, `SKIPPED`, or `UNKNOWN` based on response and errors.
5. **Aggregation**: Constructs the `modelResults` array and optionally `baseUrlChecks`.
6. **Write report**: Saves a JSON report with timestamped filename into `.verify/`.
7. **Update `state.json`**: Updates aggregated streak tracking and history.

---

## 4. Sample Report Analysis

Below are excerpts from actual `.verify/` reports illustrating different verdicts and failure types.

### 4.1 Skipped Tests Due to Missing Keys

```json
{
  "provider": "Cohere",
  "modelId": "command-a-plus-05-2026",
  "verdict": "SKIPPED",
  "httpStatus": null,
  "latencyMs": null,
  "errorClass": null,
  "responseSnippet": "no key configured",
  "billed": null,
  "evidenceUrl": null
}
```

Interpretation: The test skipped because the necessary API key or credentials were not configured in environment variables, common when testing locally or in CI without credentials.

### 4.2 Failed Model with Not Found Error

```json
{
  "provider": "OVHcloud AI Endpoints",
  "modelId": "Llama-3.1-8B-Instruct",
  "verdict": "FAIL",
  "httpStatus": 404,
  "latencyMs": 132,
  "errorClass": "NOT_FOUND",
  "responseSnippet": "{\"error\":{\"code\":\"model_not_found\",\"message\":\"The model `Llama-3.1-8B-Instruct` does not exist.\"}}",
  "billed": null,
  "evidenceUrl": null
}
```

Interpretation: The endpoint returned a 404 HTTP status and an error message indicating the model is unavailable or incorrectly named in the catalog. This is a genuine failure to resolve the model.

### 4.3 Passed Model

```json
{
  "provider": "OVHcloud AI Endpoints",
  "modelId": "Qwen3.5-397B-A17B",
  "verdict": "PASS",
  "httpStatus": 200,
  "latencyMs": 10553,
  "errorClass": null,
  "responseSnippet": "{\"id\":\"chatcmpl-xyz\",\"choices\":[{\"message\":{\"role\":\"assistant\"}}]}",
  "billed": null,
  "evidenceUrl": null
}
```

Interpretation: The model successfully responded with a 200 status and valid output, thus passing the verification test.

---

## 5. How to Interpret Failures

Failures can be diagnosed primarily by these fields:

| Field          | Usage for Interpretation                                                                            |
|----------------|---------------------------------------------------------------------------------------------------|
| `verdict`      | Quickly indicates if the test passed, failed, or was skipped.                                      |
| `httpStatus`   | Common failure codes like `404` (Not Found), `429` (Rate Limit), `400` (Bad Request) hint problems|
| `errorClass`   | Normalized error categories (`NOT_FOUND`, `RATE_LIMIT`, etc.) help automated filtering.            |
| `responseSnippet`| Provides raw or partial response for manual diagnosis, including error messages or JSON snippets. |
| `latencyMs`    | High latencies combined with failures may imply transient issues or throttling.                    |
| `billed`       | Used to check if the call incurred charges, useful in billing-sensitive environments.               |

Errors with `SKIPPED` verdict are usually anticipated due to missing secrets or purposely disabled test runs.

---

## 6. Mermaid Diagrams

### 6.1 High-Level Verification Data Flow

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    A[User requests verification run]
    B[Verification Harness CLI]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    C[verify-providers.js: entry]
    D[Provider-specific callers]
    E[Model Test Requests]
    F[JSON Report Generation]
    G[.verify/ report files]
    H[.verify/state.json: failure tracking]
  end

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  F --> H
```

---

### 6.2 Model Result Entry Schema Mapping

```mermaid
classDiagram
  class ModelResult {
    +string provider
    +string modelId
    +string verdict
    +int? httpStatus
    +int? latencyMs
    +string? errorClass
    +string? responseSnippet
    +bool? billed
    +string? evidenceUrl
  }

  class StateStreak {
    +int count
    +string firstFail
    +string errorClass
  }

  ModelResult <|-- .verify/report-*.json : parsed from
  StateStreak <|-- .verify/state.json : used to track
```

---

## 7. Key Files and Code References

- `.verify/report-YYYY-MM-DD(-v2).json`: Full model test results arrays, aggregated per date. Sample files at lines 1-246 in `.verify/report-2026-07-30-v2.json` and others.
- `.verify/state.json`: Tracks failure streaks and runs history, JSON structure shown above.
- `verify-providers.js`: Executes tests for each provider and model, handles verdicts, errors, and report writing [scripts/verify-providers.js:1-~]().
- Reports use strict JSON schema with the fields described, allowing automated downstream processing.

---

## Summary

The `.verify/` directory holds detailed JSON reports produced by the verification harness which tests all registered free LLM provider models. These reports use a consistent schema in the `modelResults` array entries recording verdict, HTTP response metadata, error classification, and diagnostic snippets. The `state.json` file captures cumulative failure streak information for historical trending. Together these reports enable automated, systematic quality control of the registry and support maintainers in promptly identifying broken or unreachable models.

---

Sources:  
`.verify/report-2026-07-30-v2.json:1-246`  
`.verify/report-ovh-llama-now.json:1-16`  
`.verify/report-llm7-test.json:1-68`  
`.verify/report-ovh-test.json:1-145`  
`.verify/state.json:1-12`  
`scripts/verify-providers.js:1-~`()

---

# Page: free-llm-apis Agent Skill

# free-llm-apis Agent Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [free-llm-apis/SKILL.md](free-llm-apis/SKILL.md)

</details>



This page provides an overview of the `free-llm-apis` agent skill, defined in [free-llm-apis/SKILL.md](). This skill is designed to guide users through the process of selecting a free Large Language Model (LLM) API provider and configuring their API keys. It acts as an intelligent assistant, helping users navigate the various options available in the `awesome-free-llm-apis` catalog.

The skill's primary purpose is to simplify the initial setup for developers looking to integrate free-tier LLMs into their applications. It achieves this by offering a structured workflow for provider selection, linking to detailed setup instructions, and providing a quick test template for verification.

## Skill Workflow and Provider Selection

The `free-llm-apis` skill is triggered by natural language queries related to setting up free LLM APIs, obtaining API keys, or inquiring about free tiers for AI models [free-llm-apis/SKILL.md:3-3](). Once activated, it guides the user through a selection process based on their priorities.

The skill's frontmatter defines its `name` and `description`, along with a list of `triggers` that activate it [free-llm-apis/SKILL.md:1-3](). A key component of the skill is a priority table that helps users choose a provider based on criteria such as rate limits, model selection, inference speed, token budget, and geographical location [free-llm-apis/SKILL.md:14-23]().

The skill categorizes providers into "Provider APIs" (companies that train models) and "Inference providers" (third-party platforms hosting open-weight models) [free-llm-apis/SKILL.md:25-32](). This distinction helps users understand the different types of services available.

For details on the skill's triggers, the priority table, the selection workflow, and the quick test template, see [Skill Workflow and Provider Selection](#5.1).

### Skill Workflow Diagram

```mermaid
graph TD
    A[User Query] --> B{Trigger Skill?};
    B -- Yes --> C[SKILL.md: "free-llm-apis" Activated];
    C --> D{Ask User Priorities};
    D -- "e.g., 'Highest rate limits'" --> E[Consult Priority Table];
    E --> F[Recommend Provider(s)];
    F --> G{User Selects Provider};
    G --> H[Load Setup Reference];
    H --> I[Guide Through Setup Steps];
    I --> J[Offer Quick Test Template];
    J --> K[User Verifies Setup];
    K --> L[Setup Complete];

    subgraph "SKILL.md Components"
        C
        E["Priority Table (SKILL.md:14-23)"]
        H["Provider Categories (SKILL.md:25-32)"]
        J["Quick Test Template (SKILL.md:44-58)"]
    end
```
Sources: [free-llm-apis/SKILL.md:1-3](), [free-llm-apis/SKILL.md:14-23](), [free-llm-apis/SKILL.md:25-32](), [free-llm-apis/SKILL.md:44-58]()

## Setup Reference Guides

Once a user selects a provider, the `free-llm-apis` skill directs them to specific reference guides for detailed setup instructions. These guides are crucial for obtaining API keys, understanding code examples, and configuring environment variables.

The skill explicitly links to two main reference files:
*   `references/provider-apis.md`: For setup instructions related to "Provider APIs" like Google Gemini, Cohere, and Mistral AI [free-llm-apis/SKILL.md:28-28]().
*   `references/inference-providers.md`: For setup instructions related to "Inference providers" such as GitHub Models, NVIDIA NIM, Groq, and Cloudflare Workers AI [free-llm-apis/SKILL.md:32-32]().

These reference guides contain provider-specific information, including how to sign up for keys, base URLs, and model names, which are essential for using the provided quick test template [free-llm-apis/SKILL.md:58-58]().

For detailed setup instructions for each provider, see [Setup Reference Guides](#5.2).

### Setup Reference Flow

```mermaid
graph TD
    A[User Selects Provider] --> B{Provider Type?};
    B -- "Provider API" --> C["references/provider-apis.md"];
    B -- "Inference Provider" --> D["references/inference-providers.md"];
    C --> E[API Key Signup Steps];
    D --> E;
    E --> F[Code Examples];
    F --> G[Environment Variable Configuration];
    G --> H[Quick Test Template (SKILL.md:44-58)];
    H --> I[Successful API Call];
```
Sources: [free-llm-apis/SKILL.md:28-28](), [free-llm-apis/SKILL.md:32-32](), [free-llm-apis/SKILL.md:44-58]()

---

# Page: Skill Workflow and Provider Selection

# Skill Workflow and Provider Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [free-llm-apis/SKILL.md](free-llm-apis/SKILL.md)

</details>



This page details the implementation and workflow of the `free-llm-apis` agent skill, which guides users in selecting and configuring free-tier LLM API providers. It covers the skill's frontmatter, trigger phrases, provider selection logic, and a quick test template for verification.

## SKILL.md Frontmatter and Triggers

The `SKILL.md` file defines the metadata and activation conditions for the agent skill. The `name` field identifies the skill as `free-llm-apis`, and the `description` provides a summary of its purpose: guiding users to obtain and configure free API keys for LLM providers [free-llm-apis/SKILL.md:2-3]().

The `triggers` field specifies a list of keywords and phrases that will activate the skill when detected in user input. These include common queries related to free LLM APIs, such as "free API key", "free LLM", "set up Gemini/Groq/Mistral/etc.", "which free provider", "how to get an API key", "free model access", and "configure LLM for free" [free-llm-apis/SKILL.md:3]().

```mermaid
graph TD
    A[User Input] --> B{Detect Trigger Phrase?};
    B -- Yes --> C[Activate "free-llm-apis" Skill];
    B -- No --> D[Continue Other Agent Processing];

    C --> E[Guide User to Pick Provider];
    E --> F[Provide Setup Instructions];
    F --> G[Offer Quick Test];

    subgraph Trigger Phrases
        T1["free API key"]
        T2["free LLM"]
        T3["set up Gemini/Groq/Mistral/etc."]
        T4["which free provider"]
        T5["how to get an API key"]
        T6["free model access"]
        T7["configure LLM for free"]
    end

    T1 & T2 & T3 & T4 & T5 & T6 & T7 --> B;
```
**Diagram: Skill Activation Flow**
Sources: [free-llm-apis/SKILL.md:2-3]()

## Provider Selection Workflow

The core of the skill's functionality lies in assisting users with provider selection based on their priorities. The workflow is structured to first understand user needs, then recommend suitable providers, and finally provide detailed setup instructions and a verification method [free-llm-apis/SKILL.md:34-40]().

### Priority Table

A key component of the selection process is a priority table that maps common user priorities to recommended providers [free-llm-apis/SKILL.md:14-23](). This table allows the agent to quickly suggest options based on criteria such as:

*   **Highest rate limits**: Groq, Cerebras [free-llm-apis/SKILL.md:16]()
*   **Largest model selection**: Cloudflare Workers AI, OpenRouter [free-llm-apis/SKILL.md:17]()
*   **Strongest proprietary models**: Google Gemini, GitHub Models [free-llm-apis/SKILL.md:18]()
*   **Fastest inference**: Groq, Cerebras [free-llm-apis/SKILL.md:19]()
*   **Highest token budget**: Mistral AI [free-llm-apis/SKILL.md:20]()
*   **European provider**: Mistral AI, LLM7.io [free-llm-apis/SKILL.md:21]()
*   **No signup required**: LLM7.io [free-llm-apis/SKILL.md:22]()

### Provider Categories

The skill distinguishes between two main categories of providers to help users understand the landscape:

*   **Provider APIs**: These are run by the companies that train the models, such as Google Gemini, Cohere, Mistral AI, and Zhipu AI [free-llm-apis/SKILL.md:26-27](). Setup instructions for these are found in `references/provider-apis.md` [free-llm-apis/SKILL.md:28]().
*   **Inference providers**: These are third-party platforms hosting open-weight models, including GitHub Models, NVIDIA NIM, Groq, Cerebras, Cloudflare Workers AI, LLM7.io, Kluster AI, OpenRouter, and Hugging Face [free-llm-apis/SKILL.md:30-31](). Setup instructions for these are in `references/inference-providers.md` [free-llm-apis/SKILL.md:32]().

```mermaid
graph TD
    A[User Expresses Needs] --> B{What matters most?};

    B -- "Highest rate limits" --> C1[Groq, Cerebras];
    B -- "Largest model selection" --> C2[Cloudflare Workers AI, OpenRouter];
    B -- "Strongest proprietary models" --> C3[Google Gemini, GitHub Models];
    B -- "Fastest inference" --> C4[Groq, Cerebras];
    B -- "Highest token budget" --> C5[Mistral AI];
    B -- "European provider" --> C6[Mistral AI, LLM7.io];
    B -- "No signup required" --> C7[LLM7.io];

    C1 & C2 & C3 & C4 & C5 & C6 & C7 --> D[Suggest 1-2 Options];
    D --> E{User Selects Provider / Already Knows};

    E -- Yes --> F[Load Reference File];
    F -- "Provider API" --> G[references/provider-apis.md];
    F -- "Inference Provider" --> H[references/inference-providers.md];

    G & H --> I[Walk Through Setup Steps];
    I --> J[Offer Quick Test Template];
```
**Diagram: Provider Selection Logic**
Sources: [free-llm-apis/SKILL.md:10-32](), [free-llm-apis/SKILL.md:36-38]()

## Quick Test Template

After guiding the user through the setup process, the skill offers a Python code snippet to quickly verify that the API key and configuration are working correctly [free-llm-apis/SKILL.md:39-40](). This template uses the `openai` Python client library, which is compatible with most providers [free-llm-apis/SKILL.md:46-55]().

The template requires the user to replace placeholders for `KEY`, `BASE_URL`, and `MODEL_NAME` with the specific values obtained from the provider's setup guide [free-llm-apis/SKILL.md:57-58]().

```python
from openai import OpenAI

client = OpenAI(api_key="KEY", base_url="BASE_URL")

response = client.chat.completions.create(
    model="MODEL_NAME",
    messages=[{"role": "user", "content": "Say hello in one sentence."}],
    max_tokens=50
)
print(response.choices[0].message.content)
```
**Code: Quick Test Template**
Sources: [free-llm-apis/SKILL.md:45-55]()

### Key Notes

The skill also provides important general notes to the user, including:
*   Most endpoints are compatible with the OpenAI SDK [free-llm-apis/SKILL.md:62]().
*   Definitions for common rate limit acronyms: RPM (requests per minute) and RPD (requests per day) [free-llm-apis/SKILL.md:63]().
*   Specific regional restrictions for Google Gemini's free tier [free-llm-apis/SKILL.md:64]().
*   Clarification for "Limits undocumented" [free-llm-apis/SKILL.md:65]().
*   A best practice recommendation to avoid hardcoding API keys [free-llm-apis/SKILL.md:66]().

Sources: [free-llm-apis/SKILL.md:60-66]()

---

# Page: Setup Reference Guides

# Setup Reference Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [free-llm-apis/references/inference-providers.md](free-llm-apis/references/inference-providers.md)
- [free-llm-apis/references/provider-apis.md](free-llm-apis/references/provider-apis.md)

</details>



This page provides detailed setup instructions and code examples for integrating with various free-tier LLM APIs. It covers both "Provider APIs" (APIs from companies that train or fine-tune models) and "Inference Providers" (third-party platforms hosting open-weight models). Each entry includes steps to obtain an API key, a Python usage example using the OpenAI-compatible client, and the corresponding environment variable for key storage.

## Provider APIs - Setup Guides

Provider APIs are offered by the companies that develop and maintain the LLM models themselves. These guides detail how to get API keys and use them with the respective services.

### Google Gemini

Google Gemini offers various models like Gemini 2.5 Pro, Flash, and Flash-Lite. Free tier limits typically range from 5-15 RPM and 100-1K RPD, with region restrictions (not available in EEA, UK, or Switzerland) [free-llm-apis/references/provider-apis.md:5-9]().

#### Get your API key

1.  Navigate to [Google AI Studio](https://aistudio.google.com/app/apikey) [free-llm-apis/references/provider-apis.md:13]().
2.  Sign in with your Google account [free-llm-apis/references/provider-apis.md:14]().
3.  Click "Create API Key" and either select an existing Google Cloud project or create a new one [free-llm-apis/references/provider-apis.md:15]().
4.  Copy the generated API key [free-llm-apis/references/provider-apis.md:16]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_GEMINI_API_KEY",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/provider-apis.md:20-33]()

#### Environment variable

```bash
export GEMINI_API_KEY="your-key-here"
# Or for OpenAI-compatible usage:
export OPENAI_API_KEY="your-key-here"
export OPENAI_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai/"
```
[free-llm-apis/references/provider-apis.md:37-42]()

Sources:
- [free-llm-apis/references/provider-apis.md:5-42]()

### Cohere

Cohere provides models such as Command A, Command R+, and Aya Expanse 32B. The free tier typically allows 20 RPM and 1K requests per month [free-llm-apis/references/provider-apis.md:47-49]().

#### Get your API key

1.  Go to the [Cohere Dashboard](https://dashboard.cohere.com/api-keys) [free-llm-apis/references/provider-apis.md:53]().
2.  Create an account or sign in [free-llm-apis/references/provider-apis.md:54]().
3.  Navigate to API Keys and generate a trial key [free-llm-apis/references/provider-apis.md:55]().
4.  Copy the key [free-llm-apis/references/provider-apis.md:56]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_COHERE_API_KEY",
    base_url="https://api.cohere.com/v2/"
)

response = client.chat.completions.create(
    model="command-a-03-2025",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/provider-apis.md:60-73]()

#### Environment variable

```bash
export CO_API_KEY="your-key-here"
```
[free-llm-apis/references/provider-apis.md:77-79]()

Sources:
- [free-llm-apis/references/provider-apis.md:47-79]()

### Mistral AI

Mistral AI offers models like Mistral Large 3, Small 3.1, and Ministral 8B. Limits are generally 1 request per second and 1 billion tokens per month [free-llm-apis/references/provider-apis.md:84-86]().

#### Get your API key

1.  Visit the [Mistral Console](https://console.mistral.ai/api-keys) [free-llm-apis/references/provider-apis.md:90]().
2.  Create an account or sign in [free-llm-apis/references/provider-apis.md:91]().
3.  Go to API Keys and create a new key [free-llm-apis/references/provider-apis.md:92]().
4.  Copy the key [free-llm-apis/references/provider-apis.md:93]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_MISTRAL_API_KEY",
    base_url="https://api.mistral.ai/v1/"
)

response = client.chat.completions.create(
    model="mistral-small-latest",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/provider-apis.md:97-110]()

#### Environment variable

```bash
export MISTRAL_API_KEY="your-key-here"
```
[free-llm-apis/references/provider-apis.md:114-116]()

Sources:
- [free-llm-apis/references/provider-apis.md:84-116]()

### Zhipu AI

Zhipu AI provides models such as GLM-4.7-Flash, GLM-4.5-Flash, and GLM-4.6V-Flash. Limits are currently undocumented [free-llm-apis/references/provider-apis.md:121-123]().

#### Get your API key

1.  Go to [Zhipu AI](https://open.bigmodel.cn/usercenter/apikeys) [free-llm-apis/references/provider-apis.md:127]().
2.  Sign up (a Chinese phone number might be required) [free-llm-apis/references/provider-apis.md:128]().
3.  Go to API Keys and create a new key [free-llm-apis/references/provider-apis.md:129]().
4.  Copy the key [free-llm-apis/references/provider-apis.md:130]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_ZHIPU_API_KEY",
    base_url="https://open.bigmodel.cn/api/paas/v4/"
)

response = client.chat.completions.create(
    model="glm-4-flash",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/provider-apis.md:134-147]()

#### Environment variable

```bash
export ZHIPU_API_KEY="your-key-here"
```
[free-llm-apis/references/provider-apis.md:151-153]()

Sources:
- [free-llm-apis/references/provider-apis.md:121-153]()

## Inference Providers - Setup Guides

Inference providers are third-party platforms that host and offer access to various open-weight models. These guides detail how to get API keys and use them with the respective services.

### GitHub Models

GitHub Models offers models like GPT-4o, Llama 3.3 70B, and DeepSeek-R1. Limits are typically 10-15 RPM and 50-150 RPD [free-llm-apis/references/inference-providers.md:7-8]().

#### Get your API key

1.  Go to the [GitHub Models Marketplace](https://github.com/marketplace/models) [free-llm-apis/references/inference-providers.md:12]().
2.  Sign in with your GitHub account [free-llm-apis/references/inference-providers.md:13]().
3.  Select a model and click "Get API key" or navigate to GitHub settings > Developer settings > Personal access tokens [free-llm-apis/references/inference-providers.md:14]().
4.  Generate a fine-grained token with the "Models" permission [free-llm-apis/references/inference-providers.md:15]().
5.  Copy the token [free-llm-apis/references/inference-providers.md:16]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_GITHUB_TOKEN",
    base_url="https://models.inference.ai.azure.com/"
)

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:21-33]()

#### Environment variable

```bash
export GITHUB_TOKEN="your-token-here"
```
[free-llm-apis/references/inference-providers.md:37-39]()

Sources:
- [free-llm-apis/references/inference-providers.md:7-39]()

### NVIDIA NIM

NVIDIA NIM hosts models such as Llama 3.3 70B, Mistral Large, and Qwen3 235B. The typical limit is 40 RPM [free-llm-apis/references/inference-providers.md:46-47]().

#### Get your API key

1.  Go to [NVIDIA NIM](https://build.nvidia.com/explore/discover) [free-llm-apis/references/inference-providers.md:50]().
2.  Create an NVIDIA account or sign in [free-llm-apis/references/inference-providers.md:51]().
3.  Select a model and click "Get API Key" [free-llm-apis/references/inference-providers.md:52]().
4.  Copy the key [free-llm-apis/references/inference-providers.md:53]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_NVIDIA_API_KEY",
    base_url="https://integrate.api.nvidia.com/v1/"
)

response = client.chat.completions.create(
    model="meta/llama-3.3-70b-instruct",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:58-70]()

#### Environment variable

```bash
export NVIDIA_API_KEY="your-key-here"
```
[free-llm-apis/references/inference-providers.md:74-76]()

Sources:
- [free-llm-apis/references/inference-providers.md:46-76]()

### Groq

Groq offers models like Llama 3.3 70B, Llama 4 Scout, and Kimi K2. Limits are 30 RPM and 14,400 RPD [free-llm-apis/references/inference-providers.md:81-83]().

#### Get your API key

1.  Go to the [Groq Console](https://console.groq.com/keys) [free-llm-apis/references/inference-providers.md:87]().
2.  Create an account or sign in [free-llm-apis/references/inference-providers.md:88]().
3.  Click "Create API Key" [free-llm-apis/references/inference-providers.md:89]().
4.  Name it and copy the key [free-llm-apis/references/inference-providers.md:90]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_GROQ_API_KEY",
    base_url="https://api.groq.com/openai/v1/"
)

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:95-107]()

#### Environment variable

```bash
export GROQ_API_KEY="your-key-here"
```
[free-llm-apis/references/inference-providers.md:111-113]()

Sources:
- [free-llm-apis/references/inference-providers.md:81-113]()

### Cerebras

Cerebras provides models such as Llama 3.3 70B, Qwen3 235B, and GPT-OSS-120B. Limits are 30 RPM and 14,400 RPD [free-llm-apis/references/inference-providers.md:118-120]().

#### Get your API key

1.  Go to [Cerebras Cloud](https://cloud.cerebras.ai/) [free-llm-apis/references/inference-providers.md:124]().
2.  Create an account or sign in [free-llm-apis/references/inference-providers.md:125]().
3.  Go to API Keys and create a new one [free-llm-apis/references/inference-providers.md:126]().
4.  Copy the key [free-llm-apis/references/inference-providers.md:127]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_CEREBRAS_API_KEY",
    base_url="https://api.cerebras.ai/v1/"
)

response = client.chat.completions.create(
    model="llama-3.3-70b",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:132-145]()

#### Environment variable

```bash
export CEREBRAS_API_KEY="your-key-here"
```
[free-llm-apis/references/inference-providers.md:149-151]()

Sources:
- [free-llm-apis/references/inference-providers.md:118-151]()

### Cloudflare Workers AI

Cloudflare Workers AI offers models like Llama 3.3 70B and Qwen QwQ 32B. The limit is 10K neurons per day [free-llm-apis/references/inference-providers.md:156-157]().

#### Get your API key

1.  Go to [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens) [free-llm-apis/references/inference-providers.md:161]().
2.  Sign in or create a Cloudflare account [free-llm-apis/references/inference-providers.md:162]().
3.  Create an API token with the "Workers AI" permission [free-llm-apis/references/inference-providers.md:163]().
4.  Note your Account ID from the dashboard sidebar [free-llm-apis/references/inference-providers.md:164]().
5.  Copy both the token and account ID [free-llm-apis/references/inference-providers.md:165]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_CLOUDFLARE_API_TOKEN",
    base_url="https://api.cloudflare.com/client/v4/accounts/YOUR_ACCOUNT_ID/ai/v1/"
)

response = client.chat.completions.create(
    model="@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:170-183]()

#### Environment variable

```bash
export CLOUDFLARE_API_TOKEN="your-token-here"
export CLOUDFLARE_ACCOUNT_ID="your-account-id"
```
[free-llm-apis/references/inference-providers.md:187-189]()

Sources:
- [free-llm-apis/references/inference-providers.md:156-189]()

### LLM7.io

LLM7.io hosts models like DeepSeek R1, Flash-Lite, and Qwen2.5 Coder. Limits are 30 RPM (120 with token) [free-llm-apis/references/inference-providers.md:194-196]().

#### Get your API key

1.  Go to [LLM7 Token page](https://token.llm7.io) [free-llm-apis/references/inference-providers.md:200]().
2.  Register or sign in to get a token [free-llm-apis/references/inference-providers.md:201]().
3.  Copy the token [free-llm-apis/references/inference-providers.md:202]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_LLM7_TOKEN",
    base_url="https://api.llm7.io/v1/"
)

response = client.chat.completions.create(
    model="deepseek-r1",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:207-219]()

#### Environment variable

```bash
export LLM7_API_KEY="your-token-here"
```
[free-llm-apis/references/inference-providers.md:223-225]()

Sources:
- [free-llm-apis/references/inference-providers.md:194-225]()

### Kluster AI

Kluster AI offers models such as DeepSeek-R1, Llama 4 Maverick, and Qwen3-235B. Limits are currently undocumented [free-llm-apis/references/inference-providers.md:230-232]().

#### Get your API key

1.  Go to [Kluster AI Platform](https://platform.kluster.ai/apikeys) [free-llm-apis/references/inference-providers.md:236]().
2.  Create an account or sign in [free-llm-apis/references/inference-providers.md:237]().
3.  Generate a new API key [free-llm-apis/references/inference-providers.md:238]().
4.  Copy the key [free-llm-apis/references/inference-providers.md:239]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_KLUSTER_API_KEY",
    base_url="https://api.kluster.ai/v1/"
)

response = client.chat.completions.create(
    model="deepseek-ai/DeepSeek-R1",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:244-257]()

#### Environment variable

```bash
export KLUSTER_API_KEY="your-key-here"
```
[free-llm-apis/references/inference-providers.md:261-263]()

Sources:
- [free-llm-apis/references/inference-providers.md:230-263]()

### OpenRouter

OpenRouter provides access to models like DeepSeek R1, Llama 3.3 70B, and GPT-OSS-120B. Limits are 20 RPM and 50 RPD [free-llm-apis/references/inference-providers.md:268-270]().

#### Get your API key

1.  Go to [OpenRouter Keys](https://openrouter.ai/keys) [free-llm-apis/references/inference-providers.md:274]().
2.  Create an account or sign in [free-llm-apis/references/inference-providers.md:275]().
3.  Click "Create Key" [free-llm-apis/references/inference-providers.md:276]().
4.  Copy the key [free-llm-apis/references/inference-providers.md:277]().

#### Usage example

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_OPENROUTER_API_KEY",
    base_url="https://openrouter.ai/api/v1/"
)

response = client.chat.completions.create(
    model="deepseek/deepseek-r1:free",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```
[free-llm-apis/references/inference-providers.md:282-294]()

Sources:
- [free-llm-apis/references/inference-providers.md:268-294]()

## API Key and Usage Flow

The following diagram illustrates the general workflow for obtaining and using API keys for both Provider APIs and Inference Providers.

```mermaid
graph TD
    A[User] --> B{Select Provider Type};
    B -- "Provider API" --> C[Go to Provider's Console/Studio];
    B -- "Inference Provider" --> D[Go to Inference Platform's Console/Marketplace];

    C --> E[Sign In/Create Account];
    D --> E;

    E --> F[Navigate to API Keys Section];
    F --> G[Generate New API Key];
    G --> H[Copy API Key];

    H --> I[Set Environment Variable];
    H --> J[Integrate Key in Code (e.g., OpenAI client)];

    J --> K[Make API Call];
    K --> L[Receive Response];

    subgraph "Code Entity Space"
        I["`export API_KEY='your-key'`"]
        J["`OpenAI(api_key=..., base_url=...)`"]
        K["`client.chat.completions.create(...)`"]
    end

    subgraph "Natural Language Space"
        A
        B
        C
        D
        E
        F
        G
        H
        L
    end
```
"API Key and Usage Workflow"
Sources:
- [free-llm-apis/references/provider-apis.md]()
- [free-llm-apis/references/inference-providers.md]()

## OpenAI-Compatible Client Integration

Most of the listed providers support an OpenAI-compatible API, allowing the use of the `openai` Python client library. The key parameters for configuration are `api_key` and `base_url`.

```mermaid
classDiagram
    class OpenAIClient {
        +api_key: str
        +base_url: str
        +chat.completions.create(model, messages)
    }

    class ProviderAPI {
        +get_api_key_url(): str
        +get_base_url(): str
        +get_model_names(): list
    }

    class InferenceProvider {
        +get_api_key_url(): str
        +get_base_url(): str
        +get_model_names(): list
    }

    OpenAIClient --|> ProviderAPI : "Configured with"
    OpenAIClient --|> InferenceProvider : "Configured with"

    ProviderAPI <|-- GoogleGemini
    ProviderAPI <|-- Cohere
    ProviderAPI <|-- MistralAI
    ProviderAPI <|-- ZhipuAI

    InferenceProvider <|-- GitHubModels
    InferenceProvider <|-- NVIDIA_NIM
    InferenceProvider <|-- Groq
    InferenceProvider <|-- Cerebras
    InferenceProvider <|-- CloudflareWorkersAI
    InferenceProvider <|-- LLM7_io
    InferenceProvider <|-- KlusterAI
    InferenceProvider <|-- OpenRouter

    GoogleGemini : +base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    Cohere : +base_url="https://api.cohere.com/v2/"
    MistralAI : +base_url="https://api.mistral.ai/v1/"
    ZhipuAI : +base_url="https://open.bigmodel.cn/api/paas/v4/"

    GitHubModels : +base_url="https://models.inference.ai.azure.com/"
    NVIDIA_NIM : +base_url="https://integrate.api.nvidia.com/v1/"
    Groq : +base_url="https://api.groq.com/openai/v1/"
    Cerebras : +base_url="https://api.cerebras.ai/v1/"
    CloudflareWorkersAI : +base_url="https://api.cloudflare.com/client/v4/accounts/YOUR_ACCOUNT_ID/ai/v1/"
    LLM7_io : +base_url="https://api.llm7.io/v1/"
    KlusterAI : +base_url="https://api.kluster.ai/v1/"
    OpenRouter : +base_url="https://openrouter.ai/api/v1/"
```
"OpenAI Client Integration with Providers"
Sources:
- [free-llm-apis/references/provider-apis.md]()
- [free-llm-apis/references/inference-providers.md]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [license](license)

</details>



This page outlines the guidelines and processes for contributing to the `awesome-free-llm-apis` repository. Your contributions help maintain a comprehensive and up-to-date catalog of free-tier LLM APIs. This repository operates under the [CC0 1.0 Universal license](license:3-4) which means all contributions are dedicated to the public domain.

The core principle of this repository is that `README.md` is automatically generated from `data.json` [contributing.md:6-7] by a CI process. Therefore, all contributions related to provider information must be made by modifying `data.json`.

## Contribution Workflow Overview

The contribution process involves proposing changes to the `data.json` file through a Pull Request (PR). These changes are then reviewed against specific inclusion criteria before being merged.

### Contribution Workflow
```mermaid
graph TD
    A["Start: Identify a Free LLM API"] --> B["Review Inclusion Criteria"];
    B -- "Meets Criteria?" --> C{{"No: Stop"}};
    B -- "Meets Criteria?" --> D["Yes: Prepare data.json Entry"];
    D --> E["Create Pull Request (PR)"];
    E --> F["Provide Evidence (Docs Link)"];
    F --> G["Review and Verification"];
    G -- "Changes Requested?" --> D;
    G -- "Approved" --> H["Merge PR"];
    H --> I["CI Generates README.md"];
    I --> J["End: README.md Updated"];
```
Sources: [contributing.md:10-19]()

## Inclusion Criteria

To ensure the quality and relevance of the listed APIs, specific criteria must be met for a provider to be included. These criteria focus on the nature of the free tier and the API's accessibility. For a detailed breakdown of these requirements, refer to the [Inclusion Criteria](#6.1) child page.

In summary, a provider must offer:
*   A permanent free tier, not temporary trials or promotions [contributing.md:22]().
*   No credit card requirement for signup [contributing.md:23]().
*   A REST API for text/LLM inference, not just a web UI [contributing.md:24]().

Sources: [contributing.md:21-30]()

## Submitting a Provider Entry

Adding a new provider involves creating a Pull Request that modifies the `data.json` file. This process requires adherence to specific data fields, notation standards, and the provision of supporting evidence. For a comprehensive guide on how to format your submission and what information is required, please visit the [Submitting a Provider Entry](#6.2) child page.

Key aspects of submitting an entry include:
*   Populating required fields such as `name`, `url`, `country`, `flag`, `baseUrl`, and `description` [contributing.md:12-17]().
*   Defining models with their `id`, `name`, `context`, `max_output`, `modality`, and `rate_limit` [contributing.md:17]().
*   Following existing notation standards for sizes (e.g., `128K`) and rate limits (e.g., `30 RPM, 14,400 RPD`) [contributing.md:34]().
*   Providing a link in the PR description to official documentation confirming the free tier and its limits [contributing.md:18]().
*   **Never directly editing `README.md`** as it is automatically generated [contributing.md:6-7]().

Sources: [contributing.md:10-19](), [contributing.md:32-34]()

---

# Page: Inclusion Criteria

# Inclusion Criteria

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [license](license)

</details>



This page outlines the specific requirements for a Large Language Model (LLM) API provider to be included in the `awesome-free-llm-apis` catalog. The primary goal is to ensure that all listed providers offer genuinely free, accessible, and usable services for developers. These criteria are enforced during the contribution process, specifically when adding new entries to the `data.json` file [contributing.md:11-11]().

## Core Requirements

For a provider to be considered, it must meet the following fundamental criteria:

*   **Permanent Free Tier**: The service must offer a free tier that is permanent, not time-limited, and does not rely on expiring trial credits or promotional offers [contributing.md:22-22](). This ensures long-term usability without unexpected costs.
*   **No Credit Card Required**: Users should be able to sign up and access the free tier without providing credit card details [contributing.md:23-23](). This removes a significant barrier to entry and prevents accidental charges.
*   **REST API for Inference**: The provider must expose a RESTful API for text/LLM inference [contributing.md:24-24](). This excludes providers that only offer web-based playgrounds or chat UIs, as the focus of this catalog is programmatic access.

## Exclusions

The following types of offerings are explicitly excluded from the catalog:

*   **Expiring Credits**: Any "free credits" that have an expiration date are not eligible [contributing.md:28-28]().
*   **Credit Card Requirement**: Free tiers that necessitate a credit card on file for activation or continued use are excluded [contributing.md:29-29]().
*   **Web UI Only Access**: Providers that only offer free access through a web user interface and lack a programmatic API are not included [contributing.md:30-30]().

## Contribution Process and Verification

When a new provider is submitted, contributors are required to provide evidence in the pull request description, linking to official documentation that confirms the free tier and its limits [contributing.md:18-18](). This ensures that all entries adhere to the inclusion criteria. The `README.md` is automatically generated from `data.json` [contributing.md:6-7](), and direct edits to `README.md` are not accepted [contributing.md:7-7]().

### Inclusion Criteria Workflow
```mermaid
graph TD
    A[Contributor Submits PR] --> B{Check: Permanent Free Tier?};
    B -- Yes --> C{Check: No Credit Card Required?};
    B -- No --> F[Reject: Trial/Time-Limited/Expiring Credits];
    C -- Yes --> D{Check: REST API for Inference?};
    C -- No --> G[Reject: Credit Card Required];
    D -- Yes --> E[Accept Provider for data.json];
    D -- No --> H[Reject: Web UI Only Access];
    E --> I[data.json Updated];
    I --> J[README.md Regenerated];
```
Sources: [contributing.md:22-30]()

## Data Model Implications

The `data.json` schema reflects these criteria by requiring specific fields for each provider entry:

*   `description`: A short factual description stating the free tier and whether a credit card is required [contributing.md:16-16](). This field directly addresses the "Permanent Free Tier" and "No Credit Card Required" criteria.
*   `baseUrl`: The base URL of the API [contributing.md:15-15](), confirming the existence of a REST API.
*   `url`: A link to the API key or signup page [contributing.md:13-13](), which helps in verifying the "No Credit Card Required" criterion.

### Data.json Provider Object Structure
```mermaid
classDiagram
    direction LR
    class Provider {
        +String name
        +String url
        +String country
        +String flag
        +String baseUrl
        +String description
        +Model[] models
    }
    class Model {
        +String id
        +String name
        +String context
        +String maxOutput
        +String modality
        +String rateLimit
    }
    Provider "1" -- "*" Model : contains
```
Sources: [contributing.md:13-17]()

---

# Page: Submitting a Provider Entry

# Submitting a Provider Entry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [data.json](data.json)
- [license](license)

</details>



This page outlines the process for contributing a new LLM API provider entry to the `awesome-free-llm-apis` repository. It details the required fields, notation standards, how to use footnotes, the evidence needed for pull requests, and emphasizes that the `README.md` should never be edited directly.

## Contribution Workflow

To add a new provider, you must open a pull request that modifies the `data.json` file [contributing.md:10-11](). The `README.md` file is automatically generated from `data.json` by a continuous integration (CI) process, so direct edits to `README.md` will be rejected [contributing.md:6-7]().

The overall workflow for submitting a new provider entry is as follows:

```mermaid
graph TD
    A[Identify New Free LLM API Provider] --> B{Meets Inclusion Criteria?};
    B -- Yes --> C[Gather Provider Information];
    B -- No --> D[Do Not Submit];
    C --> E[Edit data.json];
    E --> F[Create Pull Request (PR)];
    F --> G[Provide Evidence in PR Description];
    G --> H{Review and Verification};
    H -- Approved --> I[Merge PR];
    H -- Changes Requested --> E;
    I --> J[CI Regenerates README.md];
    J --> K[New Provider Entry Live];
```
Sources: [contributing.md:6-7](), [contributing.md:10-11]()

## Required Fields for a Provider Entry

Each provider entry in `data.json` is a JSON object within the `providers` array [data.json:3-4](). The following fields are mandatory for each new provider:

*   `name`: The official name of the provider [contributing.md:13]().
*   `category`: Must be either `"provider_api"` or `"inference_provider"`.
*   `country`: The two-letter ISO country code where the provider is headquartered [contributing.md:14]().
*   `flag`: The Unicode flag emoji corresponding to the `country` [contributing.md:14]().
*   `url`: A direct link to the provider's API key or signup page [contributing.md:13]().
*   `baseUrl`: The base URL for the provider's API [contributing.md:15]().
*   `description`: A concise, factual summary of the free tier, including any credit card requirements [contributing.md:16]().
*   `footnoteRef`: An optional field to reference a numbered footnote for additional conditions. Set to `null` if not needed.
*   `models`: An array of model objects, each describing a notable model offered by the provider [contributing.md:17]().

Each model object within the `models` array requires these fields:

*   `id`: A unique identifier for the model, often in the format `provider-name/model-name`.
*   `name`: The human-readable name of the model.
*   `context`: The maximum context window size for the model.
*   `maxOutput`: The maximum output token size for the model.
*   `modality`: The data types the model can process (e.g., "Text", "Text + Image").
*   `rateLimit`: The free-tier rate limits for the model.

### Example Provider Entry Structure

```json
{
  "name": "Example Provider",
  "category": "provider_api",
  "country": "US",
  "flag": "🇺🇸",
  "url": "https://example.com/api-keys",
  "baseUrl": "https://api.example.com/v1",
  "description": "Permanent free tier, no credit card required. 10 RPM, 50K tokens/day.",
  "footnoteRef": null,
  "models": [
    {
      "id": "example/model-a",
      "name": "Example Model A",
      "context": "64K",
      "maxOutput": "16K",
      "modality": "Text",
      "rateLimit": "10 RPM, 50K TPD"
    },
    {
      "id": "example/model-b",
      "name": "Example Model B",
      "context": "128K",
      "maxOutput": "32K",
      "modality": "Text + Image",
      "rateLimit": "10 RPM, 50K TPD"
    }
  ]
}
```
Sources: [data.json:4-46](), [contributing.md:13-17]()

## Notation Standards

Consistency in notation is crucial for readability and automated processing. Follow these standards when populating `data.json`:

### Sizes (Context and Max Output)

Use standard abbreviations for sizes:
*   Kilobytes: `K` (e.g., `"128K"`) [data.json:16]()
*   Megabytes: `M` (e.g., `"1M"`) [data.json:161]()
*   Approximate values: `~` prefix (e.g., `"~32K"`) [data.json:126]()

### Rate Limits

Rate limits should be expressed using the following abbreviations:
*   Requests Per Minute: `RPM` (e.g., `"15 RPM"`) [data.json:20]()
*   Requests Per Day: `RPD` (e.g., `"1,500 RPD"`) [data.json:180]()
*   Tokens Per Day: `TPD` (e.g., `"20K TPD"`) [data.json:20]()
*   If a rate limit is not specified or unlimited, use `"—"` (e.g., `"—"`) [data.json:164]()

Multiple rate limits should be separated by a comma and space (e.g., `"15 RPM, 20K TPD"`) [data.json:20]().

### Modality

Use clear, concise descriptions for the `modality` field. If a model supports multiple modalities, list them separated by " + " (e.g., `"Text + Image"`) [data.json:63]().

## Footnotes

For additional conditions or important disclaimers that don't fit neatly into the `description` field, use footnotes.

1.  Add a new entry to the `footnotes` array at the top level of `data.json`.
2.  Assign a unique integer `id` to the footnote.
3.  Set the `text` field to the footnote's content.
4.  In the provider entry, set the `footnoteRef` field to the `id` of the corresponding footnote [data.json:156]().

### Footnote Example

```json
{
  "lastUpdated": "2026-10-05",
  "providers": [
    {
      "name": "Google Gemini",
      "category": "provider_api",
      "country": "US",
      "flag": "🇺🇸",
      "url": "https://aistudio.google.com/app/apikey",
      "baseUrl": "https://generativelanguage.googleapis.com/v1beta",
      "description": "Free tier, no credit card. Free-tier prompts may be used by Google to improve products.",
      "footnoteRef": 1,
      "models": [
        // ... models ...
      ]
    }
  ],
  "footnotes": [
    {
      "id": 1,
      "text": "Free-tier prompts may be used by Google to improve products."
    }
  ],
  "glossary": []
}
```
Sources: [data.json:154-156]()

## Pull Request Evidence

When submitting a pull request, it is mandatory to include a link in the PR description to the official documentation that confirms the free tier and its limits [contributing.md:18-19](). This evidence is crucial for verifying the accuracy of the submitted information.

## Never Edit `README.md` Directly

As stated in the `contributing.md` file, the `README.md` is automatically generated from `data.json` by CI [contributing.md:6-7](). Any pull requests that only modify `README.md` will be asked to move the changes to `data.json` [contributing.md:7](). This ensures that `data.json` remains the single source of truth for all provider information.

The generation process can be visualized as follows:

```mermaid
graph TD
    A["data.json"] --> B["generate-readme.js"];
    B --> C["README.md"];
    subgraph GitHub Actions
        D["Push to main branch"] --> E["generate-readme.yml"];
        E --> B;
        B --> F["Commit README.md changes"];
    end
```
Sources: [contributing.md:6-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data.json](data.json)
- [scripts/generate-readme.js](scripts/generate-readme.js)
- [scripts/verify-providers.js](scripts/verify-providers.js)

</details>



This glossary provides detailed technical definitions of key terms, concepts, and code entities used throughout the **awesome-free-llm-apis** project. It bridges natural language explanations with their concrete implementation details in the codebase. The aim is to clarify terminology such as rate limits (RPM, RPD, TPM, etc.), system concepts like neurons, auto-router, provider_api, inference_provider, context windows, verdicts from the verification harness, error classes, and metadata keys like footnoteRef. For each entry, relevant code locations are cited to enable quick navigation and deeper inspection.

---

## Rate Limits: RPM, RPD, TPM, TPD, RPS

- **RPM**: *Requests Per Minute* — maximum number of API calls allowed per minute.
- **RPD**: *Requests Per Day* — maximum number of API calls allowed per day.
- **TPM**: *Tokens Per Minute* — maximum tokens processed per minute.
- **TPD**: *Tokens Per Day* — maximum tokens processed per day.
- **RPS**: *Requests Per Second* — maximum number of API calls allowed per second.

These rate limit abbreviations are commonly listed in the provider catalog (see `rateLimit` fields of models in `data.json`), describing the free tier constraints for model APIs.

### Example in data.json
```json
"rateLimit": "15 RPM, 20K TPD"
```

This indicates 15 requests per minute and 20,000 tokens per day.

### Usage
Rate limits appear in API provider entries under the `"rateLimit"` field for each model, and are displayed in the README table generated by `scripts/generate-readme.js` (lines 54-58) with these columns:
- Model Name
- Context (context window)
- Max Output
- Modality
- Rate Limit

The parsing and display functions (`buildTable`, `alignTable`) format these limits for human readability.

Sources: `data.json:13-146`,`scripts/generate-readme.js:54-58`().

---

## Neurons

- **Neurons** represent a proprietary usage metric specifically referenced by Cloudflare Workers AI's inference provider.
- The free tier allowance is quoted as *"10,000 Neurons/day"* which is a usage unit distinct from raw API requests or tokens.

Neurons are used internally at Cloudflare to meter usage granularly, indicating computational steps or workload equivalent rather than token or request counts.

This term appears in the provider description (see Cloudflare entry in data.json) but no explicit implementation detail is in this public repo.

Sources: `README.md:121-131`, `data.json:121-131`().

---

## Auto-router

- An **auto-router** is a component that dynamically routes requests to a selection of available inference providers based on criteria like model availability, rate limits, latency, or priority rules.

While the repository does not contain a formal auto-router class, the concept is implied in the agent skill (`5. free-llm-apis Agent Skill`) which helps users select providers dynamically.

No explicit auto-router source code is present in the base repo or verification scripts, but the agent's skill logic handles provider prioritization.

Sources: conceptual reference in SKILL.md (not shown), implicit in provider selection workflow.

---

## provider_api vs inference_provider

- `provider_api`: APIs run by the originating companies who train or fine-tune the models themselves. These providers expose their own direct model endpoints. Examples include Aion Labs, Cohere, Google Gemini.

- `inference_provider`: Third-party platforms hosting open-weight models from several sources. They act as aggregators or inference platforms offering multiple models. Examples include Cloudflare Workers AI, Hugging Face Inference API.

This distinction is encoded in the `"category"` field per provider in `data.json` (e.g., `"category": "provider_api"` or `"category": "inference_provider"`).

This category guides rendering sections of the README (see `generate-readme.js` lines 76-82) where the providers are sorted and categorized under separate headings.

### Relationship Diagram: Provider Categories in Code and Documentation

```mermaid
flowchart TD
  NatLang["Natural Language Space: Provider Types"]
  CodeModel1["data.json: provider objects with `category` field"]
  CodeModel2["scripts/generate-readme.js: filter and render by category"]
  Documentation["README.md: Separate sections for Provider APIs and Inference providers"]

  NatLang --> CodeModel1
  CodeModel1 --> CodeModel2
  CodeModel2 --> Documentation
```

Sources: `data.json:6-7,50-51,150-151`, `scripts/generate-readme.js:76-82` ().

---

## Modality

- The **modality** describes the type of data the model handles, e.g., `"Text"`, `"Text (reasoning)"`, `"Text + Image"`, `"Text + Image + Audio + Video"`, or `"Code"`.
- It characterizes the input-output domain of the model, important for filtering models by supported data types.

In the data model, modality is a string per model under the `"modality"` field.

This value is presented in the model tables in the README for user reference.

Sources: `data.json:15-145`, `scripts/generate-readme.js:56` ().

---

## Context Window

- The **context window** (or just "context") indicates the maximum input token length a model can accept in a single prompt.
- Represented as strings like `"128K"`, `"256K"`, `"1M"`, indicating token counts (thousands or millions).
- Critical for users to understand how large prompts can be.

Available per model in `data.json` as the `"context"` field, and shown in the README model tables.

---

## Verdicts (PASS / FAIL / SKIPPED / UNKNOWN)

These verdict statuses represent the outcome of the automated verification process in `scripts/verify-providers.js`. They report the health or availability of providers/models after test calls.

- **PASS** — The model responded correctly and parsed successfully.
- **FAIL** — The test was unable to complete due to errors like billing issues, network failure, or model not found.
- **SKIPPED** — Test skipped due to authentication errors or missing keys.
- **UNKNOWN** — Indeterminate result, e.g., rate-limit or server errors or parsing failures.

### Implementation Details

The function `verdict(status, bodyStr, parsed)` in `scripts/verify-providers.js` derives verdicts from HTTP status codes and response bodies using internal error classification (`classify()`).

```js
function verdict(status, bodyStr, parsed) {
  if (status === 200 && parsed) return 'PASS';
  if (status === 200 && !parsed) return 'UNKNOWN';
  const cls = classify(status, bodyStr);
  if (cls === 'AUTH') return 'SKIPPED';
  if (cls === 'RATE_LIMIT' || cls === 'SERVER') return 'UNKNOWN';
  if (cls === 'BILLING' || cls === 'NOT_FOUND' || cls === 'NETWORK') return 'FAIL';
  return 'UNKNOWN';
}
```

### Error Classes used for Classification

- `AUTH` — Authentication errors (401, 403).
- `BILLING` — Payment required or quota exceeded errors (402 or error text).
- `RATE_LIMIT` — Too many requests (429).
- `SERVER` — Server errors (5xx).
- `NETWORK` — Network failures or timeouts.
- `NOT_FOUND` — Model not found or invalid model.
- `SCHEMA` — Response did not match expected schema.

They are derived in the `classify(status, bodyStr)` function.

Sources: `scripts/verify-providers.js:114-146` ().

---

## Error Classes

The verification harness classifies errors into these categories for fine-grained handling and reporting during model pings:

| Error Class | Description |
|-------------|-------------|
| AUTH        | Authentication or authorization failures (401,403) |
| BILLING     | Billing-related errors such as insufficient credits or payment required (402) |
| RATE_LIMIT  | Rate limiting responses (429) |
| SERVER      | Server-side errors (5xx) |
| NETWORK     | Network errors, connection refused, or timeouts |
| NOT_FOUND   | Model or resource not found (404 with specific error text) |
| SCHEMA     | Response format or schema mismatches |

These classes determine retry behavior and verdict status.

Sources: `scripts/verify-providers.js:114-146` ().

---

## baseUrlChecks

- `baseUrlChecks` are connectivity health checks that the verification harness performs against each provider's baseUrl to verify the endpoint is reachable.
- The results are stored in the verification report JSON files in `.verify` folder.
- They contain HTTP status and timing info from ping requests.

Though the specific structure is not fully exposed here, baseUrlChecks assist in early failure detection before model tests.

Sources: `scripts/verify-providers.js:...` (general references, not explicitly shown).

---

## footnoteRef

- `footnoteRef` is a numeric reference linking a provider entry to explanatory footnotes containing additional commentary, restrictions, or caveats.
- Found in `data.json` as `"footnoteRef"` field in providers.
- Rendered in README as Markdown footnotes for enhanced documentation.

Example:
```json
"footnoteRef": 1
```
Will render a footnote indexed `[1]` linked to text in the bottom of README.

The generator script inserts footnotes using this property (`scripts/generate-readme.js:61-63`).

Sources: `data.json:12,156`, `scripts/generate-readme.js:61-63` ().

---

## Key Code Entities Overview and Their Role

### Data Model Representation (`data.json`)

- Central registry holds all providers and their models with metadata fields like `name`, `category`, `baseUrl`, `models`, `rateLimit`, `context`, `modality`, and `footnoteRef`.
- Serves as the canonical source of truth for the catalog.

### README Generator (`scripts/generate-readme.js`)

- Loads `data.json`
- Splits providers into `provider_api` and `inference_provider` groups
- Formats Markdown tables including rate limits, context windows, and modality
- Handles footnote references and README sections

### Verification Harness (`scripts/verify-providers.js`)

- Invoked via CLI with filters or output file flags
- Loads API keys from `.env.verify`
- Performs HTTP requests to providers' endpoints
- Parses and classifies responses
- Produces verdicts for each model test
- Supports retries and error classification for robust health checks

---

## Diagram: Natural Language Concepts Mapped to Code Entities in Repository

```mermaid
flowchart TB
  subgraph NL["Natural Language Domain"]
    LLMModels["LLM Models: name, context, modality, rateLimit"]
    Providers["Providers: provider_api or inference_provider"]
    Verification["Verification: verdicts, error classes, baseUrlChecks"]
    Metadata["Metadata: footnoteRef, descriptions, URLs"]
  end
  
  subgraph Code["Code Entity Domain"]
    DataJson["data.json"]
    GenReadme["scripts/generate-readme.js"]
    VerifyScript["scripts/verify-providers.js"]
    EnvVerify[".env.verify"]
    VerifyReports[".verify/*.json reports"]
  end

  LLMModels -- stored in --> DataJson
  Providers -- stored in --> DataJson
  Metadata -- stored in --> DataJson

  DataJson -- input to --> GenReadme
  GenReadme -- outputs --> READMEmd["README.md"]

  EnvVerify -- holds keys for --> VerifyScript
  DataJson -- input to --> VerifyScript
  VerifyScript -- outputs --> VerifyReports
  VerifyScript -- assigns --> Verification
```

Sources: Combined from `data.json`, `scripts/generate-readme.js`, `scripts/verify-providers.js`, `.env.verify`.

---

# Summary Table

| Term             | Description                                                                                               | Key Code Location                      |
|------------------|-----------------------------------------------------------------------------------------------------------|--------------------------------------|
| RPM, RPD, TPM... | Rate limits for API usage (Requests/Tokens per Minute/Day/Second)                                           | `data.json` (models:rateLimit), `scripts/generate-readme.js` (buildTable) |
| Neurons          | Cloudflare Workers AI usage quota unit                                                                     | `data.json` provider description     |
| Auto-router      | Dynamic routing mechanism for provider selection (conceptual in agent skill)                               | Conceptual, no direct code            |
| provider_api     | Model provider category for originating API providers                                                     | `data.json` (`category`), `generate-readme.js` (76-82)     |
| inference_provider | Category for third-party inference platforms                                                             | `data.json` (`category`), `generate-readme.js` (76-82)     |
| Modality         | Input/output data type handled by model (text/image/audio/video/code)                                     | `data.json` models (`modality`), README      |
| Context window   | Maximum prompt length in tokens                                                                             | `data.json` models (`context`)       |
| Verdicts         | PASS/FAIL/SKIPPED/UNKNOWN status for verification results                                                 | `scripts/verify-providers.js:138-146` |
| Error classes    | Categories of API errors: AUTH, BILLING, RATE_LIMIT, SERVER, NETWORK, NOT_FOUND, SCHEMA                    | `scripts/verify-providers.js:114-146` |
| baseUrlChecks    | Endpoint connectivity tests run by verification harness                                                  | `scripts/verify-providers.js` (referenced, implementation implicit) |
| footnoteRef      | Numeric references linking to README footnotes                                                          | `data.json` (provider), `scripts/generate-readme.js:61-63` |

---

This completes the detailed glossary page for **awesome-free-llm-apis** linking terminology with code implementation and data model references.

---

## Sources

- `data.json:1-215`  
- `scripts/generate-readme.js:54-74,76-82,84-92`  
- `scripts/verify-providers.js:114-146`  
- `README.md:30-131`