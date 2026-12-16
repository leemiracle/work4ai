<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 8 LLM and AI Integration · fetched 2026-11-19 -->

# LLM and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/lib/anthropic-federation.ts](apps/api/src/lib/anthropic-federation.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/search/tool-intent.ts](apps/api/src/search/tool-intent.ts)

</details>



This document covers Firecrawl's integration of Large Language Models (LLMs) for structured data extraction, autonomous research, and intelligent content processing. The system uses a unified AI SDK to route requests across multiple providers and employs sophisticated schema processing, telemetry wrapping, and specialized tool execution workflows.

## Overview

Firecrawl integrates LLMs throughout the data scraping and analysis pipelines:

- **AI Provider Router**: A unified interface for multi-provider model selection and cost telemetry [apps/api/src/lib/generic-ai.ts:51-75]().
- **Extract Service**: An advanced workflow for structured data extraction from web content [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:1-75]().
- **Agent System**: Autonomous capabilities and search enhancements using specialized model configurations.
- **Deep Research and LLMs.txt Generation**: Automated research services and documentation generation [apps/api/src/search/tool-intent.ts:31-45]().

For details on each sub-topic, see the child pages:
- [AI Provider Router](#8.1)
- [Extract Service](#8.2)
- [Agent System](#8.3)
- [Deep Research and LLMs.txt Generation](#8.4)

Sources: [apps/api/src/lib/generic-ai.ts:51-75](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:1-75](), [apps/api/src/search/tool-intent.ts:31-45]()

## AI Provider Integration and Model Routing

The `getModel` function inside `apps/api/src/lib/generic-ai.ts` acts as the central router for instantiating language models across supported providers like OpenAI, Anthropic, Google, and Ollama [apps/api/src/lib/generic-ai.ts:18-75](). It handles model overrides, US-only regional restrictions, and applies usage telemetry wrappers [apps/api/src/lib/generic-ai.ts:152-170]().

Title: "AI Model Routing Workflow"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt[""User Prompt & Schema""]
        ModelConfig[""Model Override Configuration""]
    end

    subgraph "Code Entity Space"
        GetModel[""getModel(name, provider, options)<br/>(generic-ai.ts:152)""]
        GetUsOnlyModel[""getUsOnlyModel(modelName, provider, feature)<br/>(generic-ai.ts:132)""]
        ProviderMap[""providerList[provider]<br/>(generic-ai.ts:51)""]
    end

    UserPrompt --> GetModel
    ModelConfig --> GetModel
    GetModel --> GetUsOnlyModel
    GetModel --> ProviderMap
```
Sources: [apps/api/src/lib/generic-ai.ts:18-75](), [apps/api/src/lib/generic-ai.ts:132-170]()

### Usage Telemetry and Schema Processing

To capture token metrics—such as cached input tokens, reasoning tokens, and tool usage—Firecrawl wraps language model instances with telemetry decorators [apps/api/src/lib/generic-ai.ts:161-170](). Furthermore, schemas processed via `normalizeSchema` ensure compatibility with strict provider requirements by enforcing object structures and properties [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:115-163]().

Sources: [apps/api/src/lib/generic-ai.ts:152-170](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:115-163]()

## Tool Intent and Intelligent Search Routing

Firecrawl employs specialized AI classification for tool intent inference, translating natural language search queries into catalog-style descriptions and domain filters [apps/api/src/search/tool-intent.ts:22-36](). The `parseSearchQuery` function splits query operators while `toolIntent` evaluations determine whether specialized structured tools are necessary [apps/api/src/search/tool-intent.ts:104-133]().

Title: "Search Tool Intent Inference"
```mermaid
graph TB
    subgraph "Natural Language Space"
        SearchQuery[""Raw Search Query String""]
        ToolIntentResult[""ToolIntent Object (toolQueries, domains, needsTools)""]
    end

    subgraph "Code Entity Space"
        ParseSearchQuery[""parseSearchQuery(query)<br/>(tool-intent.ts:104)""]
        ModelsConfigured[""modelsConfigured()<br/>(tool-intent.ts:31)""]
        IntentSchema[""intentSchema<br/>(tool-intent.ts:135)""]
    end

    SearchQuery --> ParseSearchQuery
    ParseSearchQuery --> ModelsConfigured
    ModelsConfigured --> IntentSchema
    IntentSchema --> ToolIntentResult
```
Sources: [apps/api/src/search/tool-intent.ts:22-45](), [apps/api/src/search/tool-intent.ts:104-151]()

Sources: [apps/api/src/search/tool-intent.ts:22-151]()

## Child Pages

For more in-depth technical details on specific AI subsystems, refer to the following child pages:

- **[AI Provider Router](#8.1)**: Details on the unified SDK, supported models, provider-specific configurations, usage telemetry, and model selection.
- **[Extract Service](#8.2)**: Deep dive into the extraction endpoint workflow, prompt building, schema normalization, document scraping, and legacy extraction.
- **[Agent System](#8.3)**: Documentation on the agent endpoint, spark models, effort levels, agent hints middleware, status/cancel actions, and interleaved thinking.
- **[Deep Research and LLMs.txt Generation](#8.4)**: Explanation of the deep research service, research manager, research proxy, keyless research, labs routes, and llms.txt generation.

Sources: [apps/api/src/lib/generic-ai.ts:1-170]()

---

