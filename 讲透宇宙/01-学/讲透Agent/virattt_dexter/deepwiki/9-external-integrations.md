<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 9 External Integrations · fetched 2026-11-13 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cron/executor.ts](src/cron/executor.ts)
- [src/gateway/gateway.ts](src/gateway/gateway.ts)
- [src/gateway/heartbeat/suppression.ts](src/gateway/heartbeat/suppression.ts)
- [src/tools/search/x-search.test.ts](src/tools/search/x-search.test.ts)
- [src/tools/search/x-search.ts](src/tools/search/x-search.ts)

</details>



This document describes Dexter's integrations with external APIs and services. Dexter depends on multiple third-party services for LLM inference, institutional financial data retrieval, web search, and messaging gateways. The system implements a provider-agnostic architecture that abstracts these dependencies behind unified interfaces.

For specific details on financial data APIs, see [Financial Datasets API](#9.1). For web search integrations, see [Search APIs](#9.2). For the WhatsApp integration, see [WhatsApp Gateway Architecture](#9.3). For the background task system, see [Cron & Heartbeat System](#9.4).

---

## Integration Overview

Dexter integrates with five primary categories of external services:

| Category | Services | Purpose | Configuration |
|----------|----------|---------|---------------|
| **LLM Providers** | OpenAI, Anthropic, Google, xAI, OpenRouter, Ollama | Natural language inference, tool routing, and reasoning | API keys in `.env` |
| **Financial Data** | Financial Datasets API | SEC filings, income statements, stock/crypto prices, analyst estimates | `FINANCIAL_DATASETS_API_KEY` |
| **Web Search** | Exa, Perplexity, Tavily, X (Twitter) | General web search and real-time social sentiment | `EXASEARCH_API_KEY`, `X_BEARER_TOKEN`, etc. |
| **Messaging** | WhatsApp (via Baileys) | Mobile interface for interacting with the agent | `gateway.json` and session QR login [src/gateway/gateway.ts:10-11]() |
| **Observability** | LangSmith | Agent execution tracing and evaluation tracking | `LANGSMITH_API_KEY` |

### System Integration Map

The following diagram bridges high-level service concepts to the specific code entities responsible for managing them.

```mermaid
graph TB
    subgraph "Dexter Core"
        Agent["Agent class<br/>(src/agent/agent.ts)"]
        ToolExecutor["AgentToolExecutor<br/>(src/agent/tool-executor.ts)"]
    end

    subgraph "Data & Search Tools"
        FinAPI["api client<br/>(src/tools/finance/api.ts)"]
        SearchRouter["web_search router<br/>(src/tools/search/index.ts)"]
        XSearch["x_search tool<br/>(src/tools/search/x-search.ts)"]
    end

    subgraph "Interface Gateways"
        WAGateway["WhatsApp Gateway<br/>(src/gateway/gateway.ts)"]
        CronRunner["Cron Runner<br/>(src/cron/runner.ts)"]
        AgentRunner["runAgentForMessage<br/>(src/gateway/agent-runner.ts)"]
    end

    Agent --> ToolExecutor
    ToolExecutor --> FinAPI
    ToolExecutor --> SearchRouter
    ToolExecutor --> XSearch
    WAGateway --> AgentRunner
    AgentRunner --> Agent
    CronRunner --> AgentRunner
```

**Sources:** [src/gateway/gateway.ts:1-15](), [src/gateway/agent-runner.ts:12-24](), [src/cron/executor.ts:1-15](), [src/tools/search/x-search.ts:209-215]()

---

## Search & Social Integrations

Dexter utilizes a suite of search APIs to provide the agent with real-time information. Beyond traditional search engines like Exa and Tavily, Dexter integrates directly with the X (Twitter) API for social sentiment and breaking news.

### X (Twitter) Integration
The `x_search` tool allows the agent to perform three primary actions: `search` (recent tweets), `profile` (user timeline), and `thread` (conversation retrieval) [src/tools/search/x-search.ts:211-216](). It includes sophisticated handling for X's aggressive rate limits, implementing a wait-and-retry strategy based on the `x-rate-limit-reset` header [src/tools/search/x-search.ts:57-73]().

For details, see [Search APIs](#9.2).

---

## WhatsApp Gateway

The WhatsApp integration allows Dexter to function as a messaging bot. It uses the `Baileys` library to establish a socket connection and handles inbound messages via `handleInbound` in `src/gateway/gateway.ts` [src/gateway/gateway.ts:44-50]().

### Message Processing Flow
1. **Inbound & Gating**: Messages are received; for groups, the system checks for bot mentions via `isBotMentioned` before proceeding [src/gateway/gateway.ts:51-74]().
2. **Session Management**: Each chat is assigned a `sessionKey` to maintain conversation history [src/gateway/gateway.ts:77-93]().
3. **Typing Indicators**: The `startTypingLoop` maintains the "typing..." status on WhatsApp during long-running agent iterations [src/gateway/gateway.ts:99-117]().
4. **Outbound Verification**: Before replying, `assertOutboundAllowed` verifies the destination is permitted [src/gateway/gateway.ts:120-130]().

For details, see [WhatsApp Gateway Architecture](#9.3).

**Sources:** [src/gateway/gateway.ts:44-180](), [src/gateway/agent-runner.ts:12-24]()

---

## Cron & Heartbeat System

Dexter includes a background execution framework for scheduled tasks. This is primarily used for the **Heartbeat**, a periodic check that monitors market conditions or specific tickers.

### Execution & Suppression
- **Execution**: The `executeCronJob` function runs an isolated agent session to evaluate a specific monitoring task [src/cron/executor.ts:94-149]().
- **Suppression**: To avoid noise, the system uses `evaluateSuppression` to check for a `HEARTBEAT_OK_TOKEN` [src/gateway/heartbeat/suppression.ts:58-97](). If the agent finds nothing noteworthy, the message is suppressed and not sent to the user [src/cron/executor.ts:166-169]().
- **Scheduling**: Supports active hours (e.g., market hours) and specific timezones via `isWithinActiveHours` [src/cron/executor.ts:49-70]().

The following diagram shows the flow from a scheduled trigger to a WhatsApp notification:

```mermaid
graph LR
    [Cron Trigger] --> Executor["executeCronJob<br/>(src/cron/executor.ts)"]
    Executor --> Agent["Agent Run<br/>(isolated)"]
    Agent --> Eval["evaluateSuppression<br/>(suppression.ts)"]
    Eval -- "Alert Found" --> WA["sendMessageWhatsApp<br/>(whatsapp/index.ts)"]
    Eval -- "HEARTBEAT_OK" --> Log["Suppress Message"]
```

For details, see [Cron & Heartbeat System](#9.4).

**Sources:** [src/cron/executor.ts:94-197](), [src/gateway/heartbeat/suppression.ts:1-97]()

---

