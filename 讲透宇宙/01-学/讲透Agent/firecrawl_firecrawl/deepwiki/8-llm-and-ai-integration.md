<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 8 LLM and AI Integration · fetched 2026-11-13 -->

# LLM and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/cost-tracking-helpers.ts](apps/api/src/__tests__/snips/cost-tracking-helpers.ts)
- [apps/api/src/__tests__/snips/job-log.ts](apps/api/src/__tests__/snips/job-log.ts)
- [apps/api/src/__tests__/snips/v2/developer.test.ts](apps/api/src/__tests__/snips/v2/developer.test.ts)
- [apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts](apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts](apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts](apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts)
- [apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts](apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.test.ts](apps/api/src/lib/ai-usage-telemetry.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.ts](apps/api/src/lib/ai-usage-telemetry.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/lib/xai-x-search.test.ts](apps/api/src/lib/xai-x-search.test.ts)
- [apps/api/src/lib/xai-x-search.ts](apps/api/src/lib/xai-x-search.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts)

</details>



This document covers Firecrawl's integration of Large Language Models (LLMs) for structured data extraction, autonomous research, and intelligent content processing. The system uses a unified AI SDK to route requests across multiple providers (OpenAI, Anthropic, Google, xAI, etc.) and employs sophisticated schema processing, telemetry wrapping, and specialized tool execution workflows.

## Overview

Firecrawl integrates LLMs throughout the data scraping and analysis pipelines:

- **AI Provider Router**: A unified interface for multi-provider model selection and cost telemetry [apps/api/src/lib/generic-ai.ts:57-73]().
- **Extract Service**: An advanced workflow for structured data extraction from web content [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:1-66]().
- **Agent System**: Autonomous capabilities and search enhancements using specialized model configurations.
- **Deep Research and LLMs.txt Generation**: Automated research services and documentation generation [apps/api/src/__tests__/snips/v2/developer.test.ts:19-43]().

## AI Provider Integration and Model Routing

The `getModel` function inside `apps/api/src/lib/generic-ai.ts` acts as the central router for instantiating language models across supported providers like OpenAI, Anthropic, Google, and Ollama [apps/api/src/lib/generic-ai.ts:13-55](). It handles model overrides and applies usage telemetry wrappers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt[""User Prompt & Schema""]
        ModelConfig[""Model Override Configuration""]
    end

    subgraph "Code Entity Space"
        GetModel[""getModel(name, provider, options)<br/>(generic-ai.ts:57)""]
        Telemetry[""withUsageTelemetry(model)<br/>(ai-usage-telemetry.ts:74)""]
        ProviderMap[""providerList[provider]<br/>(generic-ai.ts:25)""]
    end

    UserPrompt --> GetModel
    ModelConfig --> GetModel
    GetModel --> Telemetry
    Telemetry --> ProviderMap
```
**Sources**: [apps/api/src/lib/generic-ai.ts:13-73](), [apps/api/src/lib/ai-usage-telemetry.ts:74-76]()

### Usage Telemetry Middleware

To capture token metrics—such as cached input tokens, reasoning tokens, and tool usage—Firecrawl wraps language model instances with `withUsageTelemetry` [apps/api/src/lib/ai-usage-telemetry.ts:74-76](). This middleware intercepts execution spans (`ai.generateText.doGenerate` / `ai.generateObject.doGenerate`) and injects detailed OpenTelemetry attributes [apps/api/src/lib/ai-usage-telemetry.ts:17-46]().

**Sources**: [apps/api/src/lib/ai-usage-telemetry.ts:1-76]()

## Specialized Engines and Tool Execution

Certain extraction targets—such as X/Twitter URLs—require specialized engine handlers that interface directly with provider toolsets (e.g., xAI's `xSearch`) [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-70]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        TargetUrl[""X/Twitter URL or Profile Handle""]
        ExtractedPost[""Parsed Post & Profile Attributes""]
    end

    subgraph "Code Entity Space"
        ParseUrl[""parseXTwitterUrl(url)<br/>(url.ts:35)""]
        ScrapeEngine[""scrapeURLWithXTwitter(meta)<br/>(index.ts:240)""]
        RecordCost[""recordGrokCost(meta, method, result)<br/>(index.ts:39)""]
        ParseUsage[""xSearchUsageFromResponseBody(body)<br/>(xai-x-search.ts:27)""]
    end

    TargetUrl --> ParseUrl
    ParseUrl --> ScrapeEngine
    ScrapeEngine --> RecordCost
    RecordCost --> ParseUsage
    ParseUsage --> ExtractedPost
```
**Sources**: [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:39-70](), [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts:35-122](), [apps/api/src/lib/xai-x-search.ts:27-48]()

## Child Pages

For more in-depth technical details on specific AI subsystems, refer to the following child pages:

- **[AI Provider Router](#8.1)**: Details on the unified SDK, supported models, provider-specific configurations, and usage telemetry.
- **[Extract Service](#8.2)**: Deep dive into the extraction endpoint workflow, prompt building, schema normalization, and document scraping.
- **[Agent System](#8.3)**: Documentation on the agent endpoint, spark models, effort levels, agent hints middleware, and status/cancel actions.
- **[Deep Research and LLMs.txt Generation](#8.4)**: Explanation of the deep research service, research manager, research proxy, keyless research, and llms.txt generation.

---

