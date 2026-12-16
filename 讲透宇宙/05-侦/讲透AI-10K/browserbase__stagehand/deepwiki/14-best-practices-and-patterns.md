<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 14 Best Practices and Patterns · fetched 2026-11-19 -->

# Best Practices and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/best-practices/cost-optimization.mdx](packages/docs/v4/best-practices/cost-optimization.mdx)
- [packages/docs/v4/best-practices/deployments.mdx](packages/docs/v4/best-practices/deployments.mdx)
- [packages/docs/v4/configuration/models.mdx](packages/docs/v4/configuration/models.mdx)
- [packages/docs/v4/first-steps/ai-rules.mdx](packages/docs/v4/first-steps/ai-rules.mdx)
- [packages/docs/v4/first-steps/installation.mdx](packages/docs/v4/first-steps/installation.mdx)
- [packages/docs/v4/first-steps/introduction.mdx](packages/docs/v4/first-steps/introduction.mdx)
- [packages/docs/v4/first-steps/quickstart.mdx](packages/docs/v4/first-steps/quickstart.mdx)
- [packages/docs/v4/migrations/playwright.mdx](packages/docs/v4/migrations/playwright.mdx)

</details>



This wiki page provides high-level guidance on effective patterns for using Stagehand v4 to build reliable, maintainable browser automations. It covers strategic primitive selection, caching and deterministic workflows, model selection guidelines, and cloud deployment architectures.

As a PARENT page, this document provides a high-level overview. For deep technical details, refer to the child pages:
- **When to Use Each Operation** — Choosing between `act()`, `extract()`, `observe()`, and deterministic page methods. For details, see [When to Use Each Operation](#14.1).
- **Building Deterministic Workflows** — Caching, observe+act, mixing deterministic APIs with AI primitives; cost/speed optimization and prompting. For details, see [Building Deterministic Workflows](#14.2).
- **Model Selection Guidelines** — Model choice balancing cost, speed, accuracy; Model Gateway vs explicit selection. For details, see [Model Selection Guidelines](#14.3).
- **Deployment Patterns** — Deployment patterns: Vercel Functions, cloud deployment, multi-tab workflows, user data persistence, production security. For details, see [Deployment Patterns](#14.4).

---

## Core Primitive Selection

Stagehand v4 exposes core AI-driven methods through the `Stagehand` class: `act()`, `extract()`, and `observe()` [packages/docs/v4/first-steps/ai-rules.mdx:93-105](). Choosing the right primitive is critical for creating resilient automations. Instead of autonomous agent loops, v4 encourages developers to compose these AI primitives with deterministic browser logic for predictable control flow [packages/docs/v4/first-steps/ai-rules.mdx:105-105]().

### Diagram: Natural Language Space to Code Entity Space: Core Primitives
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["SemanticActionInstruction"]
        NL2["StructuredDataExtractionPrompt"]
        NL3["ElementDiscoveryQuery"]
    end

    subgraph "CodeEntitySpace"
        ActMethod["Stagehand.act()"]
        ExtractMethod["Stagehand.extract()"]
        ObserveMethod["Stagehand.observe()"]
        ModelGateway["Model Gateway"]
    end

    NL1 --> ActMethod
    NL2 --> ExtractMethod
    NL3 --> ObserveMethod

    ActMethod --> ModelGateway
    ExtractMethod --> ModelGateway
    ObserveMethod --> ModelGateway
```
Sources: [packages/docs/v4/first-steps/ai-rules.mdx:93-105]()

For a deep dive into these decision criteria, see **When to Use Each Operation** (#14.1).

---

## Determinism and Performance

A core design philosophy of Stagehand is to transform non-deterministic AI-driven steps into deterministic, repeatable, and cacheable workflows. This is achieved through server-side caching and deterministic replay patterns that improve performance and cost-effectiveness [packages/docs/v4/best-practices/cost-optimization.mdx:127-129]().

### Diagram: Natural Language Space to Code Entity Space: Execution Flow
```mermaid
sequenceDiagram
    participant UserCode as "UserScriptCode"
    participant StagehandSDK as "Stagehand.act()"
    participant BrowserbaseAPI as "BrowserbaseCache"
    participant BrowserRuntime as "UnderstudyCDPRouter"

    UserCode->>StagehandSDK: act("click the login button")
    StagehandSDK->>BrowserbaseAPI: Request act() with cache key
    alt Cache Hit
        BrowserbaseAPI-->>StagehandSDK: ActResult (Cached Action)
        StagehandSDK->>BrowserRuntime: Execute Action via JSON-RPC
    else Cache Miss
        BrowserbaseAPI->>BrowserbaseAPI: Model Gateway Inference
        BrowserbaseAPI-->>StagehandSDK: ActResult (Fresh Inference)
        StagehandSDK->>BrowserRuntime: Execute Action via JSON-RPC
    end
```
Sources: [packages/docs/v4/best-practices/cost-optimization.mdx:127-129]()

For more detailed strategies and examples, see **Building Deterministic Workflows** (#14.2).

---

## Model Selection Guidelines

Stagehand v4 introduces the **Model Gateway**, a server-side model routing system that simplifies LLM provider management and enables automatic model picking for each operation [packages/docs/v4/configuration/models.mdx:7-14](). By omitting the `model` configuration in `Stagehand.create()`, all operations route through Model Gateway, which selects the most appropriate model per call [packages/docs/v4/configuration/models.mdx:7-14]().

When you require specific model features or provider control, you can explicitly configure your desired model and supply its API key to bypass the gateway [packages/docs/v4/configuration/models.mdx:13-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:17-38]().

For model evaluation, accuracy benchmarks, and detailed configuration syntax, see **Model Selection Guidelines** (#14.3).

Sources: [packages/docs/v4/configuration/models.mdx:7-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:17-38]()

---

## Deployment Patterns

Stagehand supports flexible deployment modes adapted to developer needs and production security requirements, including serverless cloud functions and Browserbase-hosted sessions [packages/docs/v4/best-practices/deployments.mdx:6-14](). Browserbase recommends deploying Stagehand as a Browserbase Function, running next to its browser session while reading encrypted API keys from project secrets [packages/docs/v4/best-practices/deployments.mdx:6-7](). Alternatively, automations can run within serverless environments like Vercel Functions by securing public endpoints with authorization headers [packages/docs/v4/best-practices/deployments.mdx:180-186]().

For more examples, troubleshooting guidance, and integration patterns, see **Deployment Patterns** (#14.4).

Sources: [packages/docs/v4/best-practices/deployments.mdx:6-14,180-186]()

---

### Diagram: Connecting Natural Language to Code Primitives and Deployment
```mermaid
graph LR
    NL["NaturalLanguageInstructions"]

    subgraph "CodeEntitySpace"
      SH1["Stagehand.act()"]
      SH2["Stagehand.extract()"]
      SH3["Stagehand.observe()"]
      SH4["page.locator()"]
      SGW["ModelGateway"]
      Cache["ServerSideCache"]
      Deploy["DeploymentPatterns"]
    end

    NL --> SH1 & SH2 & SH3
    SH1 & SH2 & SH3 --> SGW
    SGW --> Cache
    SH4 --> Cache
    Deploy --> SH1 & SH2 & SH3 & SH4
```
Sources: [packages/docs/v4/first-steps/ai-rules.mdx:93-105](), [packages/docs/v4/configuration/models.mdx:7-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:127-129]()

---

## Summary

This page introduces essential best practices for using Stagehand v4 effectively:

- Select core AI-driven operations (`act()`, `extract()`, `observe()`) appropriately, combining them with deterministic page methods (`locator`) for reliability.
- Leverage server-side caching and the observe-act pattern to build deterministic, cost-efficient workflows.
- Use Model Gateway for seamless model selection and fall back to explicit configuration when necessary.
- Deploy Stagehand using Browserbase Functions or serverless platforms with proper security and secrets management.

Refer to the linked child pages for deeper technical detail on each topic.

Sources: [packages/docs/v4/first-steps/ai-rules.mdx:93-105](), [packages/docs/v4/configuration/models.mdx:7-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:127-129](), [packages/docs/v4/best-practices/deployments.mdx:6-14]()

---

