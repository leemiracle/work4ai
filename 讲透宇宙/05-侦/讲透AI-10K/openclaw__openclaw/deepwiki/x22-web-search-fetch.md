<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Web Search & Fetch · fetched 2026-11-19 -->

# Web Search & Fetch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-timeout-race-baseline.txt](config/test-timeout-race-baseline.txt)
- [docs/tools/web-fetch.md](docs/tools/web-fetch.md)
- [extensions/discord/src/accounts.test.ts](extensions/discord/src/accounts.test.ts)
- [extensions/discord/src/components-registry.persistence.test.ts](extensions/discord/src/components-registry.persistence.test.ts)
- [extensions/discord/src/probe.intents.test.ts](extensions/discord/src/probe.intents.test.ts)
- [extensions/discord/src/security-audit.test.ts](extensions/discord/src/security-audit.test.ts)
- [extensions/opencode/session-upstream-activity.test.ts](extensions/opencode/session-upstream-activity.test.ts)
- [extensions/qa-channel/src/http.test-support.ts](extensions/qa-channel/src/http.test-support.ts)
- [extensions/qa-lab/src/live-transports/discord/channel-e2e.test.ts](extensions/qa-lab/src/live-transports/discord/channel-e2e.test.ts)
- [extensions/qa-lab/src/live-transports/discord/discord-live.runtime.test.ts](extensions/qa-lab/src/live-transports/discord/discord-live.runtime.test.ts)
- [extensions/qa-lab/src/live-transports/shared/credential-lease.runtime.test.ts](extensions/qa-lab/src/live-transports/shared/credential-lease.runtime.test.ts)
- [extensions/qa-lab/src/live-transports/shared/live-gateway.runtime.test.ts](extensions/qa-lab/src/live-transports/shared/live-gateway.runtime.test.ts)
- [extensions/qa-lab/src/live-transports/shared/live-transport-suite.runtime.test.ts](extensions/qa-lab/src/live-transports/shared/live-transport-suite.runtime.test.ts)
- [extensions/qa-lab/src/qa-credentials-admin.runtime.test.ts](extensions/qa-lab/src/qa-credentials-admin.runtime.test.ts)
- [extensions/reef/protocol/identity-envelope.test.ts](extensions/reef/protocol/identity-envelope.test.ts)
- [extensions/reef/protocol/identity.ts](extensions/reef/protocol/identity.ts)
- [extensions/web-readability/web-content-extractor.test.ts](extensions/web-readability/web-content-extractor.test.ts)
- [extensions/web-readability/web-content-extractor.ts](extensions/web-readability/web-content-extractor.ts)
- [packages/memory-host-sdk/src/host/batch-upload.test.ts](packages/memory-host-sdk/src/host/batch-upload.test.ts)
- [packages/memory-host-sdk/src/host/openclaw-runtime-network.ts](packages/memory-host-sdk/src/host/openclaw-runtime-network.ts)
- [packages/memory-host-sdk/src/host/post-json.test.ts](packages/memory-host-sdk/src/host/post-json.test.ts)
- [packages/memory-host-sdk/src/host/response-snippet.test.ts](packages/memory-host-sdk/src/host/response-snippet.test.ts)
- [packages/memory-host-sdk/src/host/response-snippet.ts](packages/memory-host-sdk/src/host/response-snippet.ts)
- [packages/net-policy/src/ip.ts](packages/net-policy/src/ip.ts)
- [packages/normalization-core/src/markdown-plain-text.test.ts](packages/normalization-core/src/markdown-plain-text.test.ts)
- [packages/normalization-core/src/markdown-plain-text.ts](packages/normalization-core/src/markdown-plain-text.ts)
- [scripts/perf/context-engine-factory-retention.ts](scripts/perf/context-engine-factory-retention.ts)
- [scripts/perf/host-cpu-sample-measure.mjs](scripts/perf/host-cpu-sample-measure.mjs)
- [scripts/perf/ingress-ip-measure.ts](scripts/perf/ingress-ip-measure.ts)
- [scripts/perf/reef-device-sign-measure.ts](scripts/perf/reef-device-sign-measure.ts)
- [src/agents/embedded-agent-runner/compact.delegate-resources.test.ts](src/agents/embedded-agent-runner/compact.delegate-resources.test.ts)
- [src/agents/model-catalog.ts](src/agents/model-catalog.ts)
- [src/agents/sandbox/container-inspect.ts](src/agents/sandbox/container-inspect.ts)
- [src/agents/tool-result-limits.ts](src/agents/tool-result-limits.ts)
- [src/agents/tools/web-fetch-utils.test.ts](src/agents/tools/web-fetch-utils.test.ts)
- [src/agents/tools/web-fetch-utils.ts](src/agents/tools/web-fetch-utils.ts)
- [src/agents/tools/web-fetch-visibility.test.ts](src/agents/tools/web-fetch-visibility.test.ts)
- [src/agents/tools/web-fetch-visibility.tool-extraction.test.ts](src/agents/tools/web-fetch-visibility.tool-extraction.test.ts)
- [src/agents/tools/web-fetch-visibility.ts](src/agents/tools/web-fetch-visibility.ts)
- [src/agents/tools/web-fetch.sandbox.test.ts](src/agents/tools/web-fetch.sandbox.test.ts)
- [src/commands/status-all/channels.test.ts](src/commands/status-all/channels.test.ts)
- [src/context-engine/registry.metadata.test.ts](src/context-engine/registry.metadata.test.ts)
- [src/context-engine/registry.resources.ts](src/context-engine/registry.resources.ts)
- [src/gateway/net.test.ts](src/gateway/net.test.ts)
- [src/gateway/net.ts](src/gateway/net.ts)
- [src/gateway/server/event-loop-health.cpu.test.ts](src/gateway/server/event-loop-health.cpu.test.ts)
- [src/gateway/server/event-loop-health.ts](src/gateway/server/event-loop-health.ts)
- [src/gateway/session-display-projection.test.ts](src/gateway/session-display-projection.test.ts)
- [src/gateway/session-display-projection.ts](src/gateway/session-display-projection.ts)
- [src/gateway/session-row-projection.backfill.test.ts](src/gateway/session-row-projection.backfill.test.ts)
- [src/gateway/session-row-transcript-backfill.test.ts](src/gateway/session-row-transcript-backfill.test.ts)
- [src/gateway/session-row-transcript-preview.ts](src/gateway/session-row-transcript-preview.ts)
- [src/infra/net/fetch-guard.ssrf.test.ts](src/infra/net/fetch-guard.ssrf.test.ts)
- [src/infra/net/provider-websocket.test.ts](src/infra/net/provider-websocket.test.ts)
- [src/logging/diagnostic-argument-churn-activity.ts](src/logging/diagnostic-argument-churn-activity.ts)
- [src/logging/diagnostic-liveness.ts](src/logging/diagnostic-liveness.ts)
- [src/logging/diagnostic-metric.ts](src/logging/diagnostic-metric.ts)
- [src/logging/diagnostic-phase.ts](src/logging/diagnostic-phase.ts)
- [src/logging/diagnostic-run-activity.test.ts](src/logging/diagnostic-run-activity.test.ts)
- [src/logging/state.ts](src/logging/state.ts)
- [src/media-understanding/runtime-types.ts](src/media-understanding/runtime-types.ts)
- [src/plugin-sdk/web-content-extractor.ts](src/plugin-sdk/web-content-extractor.ts)
- [src/plugins/plugin-lookup-table.test.ts](src/plugins/plugin-lookup-table.test.ts)
- [src/plugins/plugin-metadata-lifecycle.test.ts](src/plugins/plugin-metadata-lifecycle.test.ts)
- [src/process/command-queue.publish-transaction.test.ts](src/process/command-queue.publish-transaction.test.ts)
- [src/process/supervisor/service-child-relay-host.awaited-output.test.ts](src/process/supervisor/service-child-relay-host.awaited-output.test.ts)
- [src/utils/run-with-concurrency.test.ts](src/utils/run-with-concurrency.test.ts)
- [src/version.test.ts](src/version.test.ts)
- [src/version.ts](src/version.ts)
- [ui/src/lib/agents/roster-activity.test.ts](ui/src/lib/agents/roster-activity.test.ts)
- [ui/src/lib/agents/roster-activity.ts](ui/src/lib/agents/roster-activity.ts)

</details>



This section documents the implementation and integration of web search and fetch tools within the OpenClaw agent runtime. It covers supported web search providers (Brave, Perplexity, Tavily, xAI, MiniMax, DuckDuckGo, SearXNG, Exa, Firecrawl), the HTTP fetch transport with SSRF (Server-Side Request Forgery) protection via `net-policy`, and the integration of web capabilities into agent tool surfaces `[src/agents/openclaw-tools.ts:88-136]`.

---

## Overview

OpenClaw provides built-in web tools that extend agent capabilities with external web data access:

- **`web_search`**: Executes web queries across multiple providers offering structured search results or AI-grounded answers `[src/agents/openclaw-tools.ts:88-88]`.
- **`web_fetch`**: Fetches raw HTTP content and extracts readable markdown/text with safeguards against SSRF attacks and enforced resource limits `[docs/tools/web-fetch.md:11-16]` (implemented via utility modules like `[src/agents/tools/web-fetch-utils.ts:1-20]()` and `[packages/normalization-core/src/markdown-plain-text.ts:45-59]()`).

These tools are assembled into the agent's tool surface during run initialization by `createOpenClawTools`, which is invoked within broader agent tool factories like `createOpenClawCodingTools` `[src/agents/agent-tools.ts:83-83]`, `[src/agents/openclaw-tools.ts:92-136]`.

Sources:
- `[src/agents/agent-tools.ts:1-127]()`
- `[src/agents/openclaw-tools.ts:88-136]()`
- `[docs/tools/web-fetch.md:1-16]()`

---

## Web Search Provider Integrations

### Supported Providers & Runtime Resolution

OpenClaw supports various web search providers integrated as plugins or built-in model capabilities. The system selects the active provider based on available credentials stored in the `AuthProfileStore` `[src/agents/agent-tools.ts:52-52]()`.

| Provider | Implementation Details | Source |
|:---|:---|:---|
| **Brave** | Structured snippets from the Brave Search API. | `createWebSearchTool` |
| **xAI Grok** | Integrated search via the Grok model provider and `grok-search`. | `grok-search` |
| **Perplexity** | LLM-based search with real-time grounding. | `perplexity-search` |
| **Tavily** | AI-optimized search results. | `tavily-search` |
| **MiniMax** | Search integration for the MiniMax model family (`createMiniMaxWebSearchProvider`) `[extensions/minimax/index.test.ts:16-30]()`. | `minimax-search` |
| **DuckDuckGo** | Privacy-focused search. | `duckduckgo-search` |
| **SearXNG** | Metasearch engine. | `searxng-search` |
| **Exa** | AI-powered search API. | `exa-search` |
| **Firecrawl** | Deep web scraping and crawling API for structured markdown extraction. | `firecrawl-search` |

The `createWebSearchTool` function instantiates the search capability `[src/agents/openclaw-tools.ts:88-88]()`, while `shouldSuppressManagedWebSearchTool` determines if provider-native search should override the OpenClaw implementation to avoid redundancy `[src/agents/agent-tools.ts:57-57]()`, `[src/agents/agent-tools.ts:155-167]()`.

Title: "Natural Language Space to Code Entity Space: Search Provider Resolution"
```mermaid
flowchart TD
    AgentRun["AgentRuntime"] -->|Calls| CreateTools["createOpenClawTools()"]
    CreateTools -->|Inspects| AuthStore["AuthProfileStore"]
    AuthStore -->|Resolves Creds| SearchTool["createWebSearchTool()"]
    SearchTool -->|Evaluates Policy| SuppressCheck["shouldSuppressManagedWebSearchTool()"]
```

Sources:
- `[src/agents/agent-tools.ts:52-167]()`
- `[src/agents/openclaw-tools.ts:88-136]()`
- `[extensions/minimax/index.test.ts:16-30]()`

---

## Web Fetch & SSRF Protection

The `web_fetch` tool performs an HTTP GET request, decodes content based on character set headers or BOM, and extracts readable text or markdown `[docs/tools/web-fetch.md:11-29]()`. It includes comprehensive mechanisms for content sanitization and security enforcement `[docs/tools/web-fetch.md:80-110]()`.

### SSRF Guarding & Guarded Fetch
The fetch system enforces strict boundaries on network requests via the guarded fetch runtime (`src/infra/net/fetch-guard.ts`):

- **Protocol Restriction**: Only standard web protocols (`http` / `https`) are permitted `[docs/tools/web-fetch.md:34-34]()`.
- **Private Network Blocking**: Requests to private RFC1918 ranges, loopback addresses, and unauthorized hostnames are blocked via policy resolution and assertion checks `[docs/tools/web-fetch.md:83-86]()`, `[docs/tools/web-fetch.md:153-158]()`.
- **DNS Pinning**: `PinnedDispatcherPool` ensures that resolved IP addresses are pinned prior to execution, preventing DNS re-binding attacks.

Title: "Natural Language Space to Code Entity Space: Guarded Fetch & SSRF Pipeline"
```mermaid
flowchart TD
    WebFetch["web_fetch"] -->|Invokes| GuardedFetch["guardedFetch()"]
    GuardedFetch -->|Resolves Policy| SSRFCheck["resolveSsrFPolicyForUrl()"]
    SSRFCheck -->|Asserts Hostname| AssertHost["assertHostnameAllowedWithPolicy()"]
    AssertHost -->|Executes Dispatch| Dispatcher["PinnedDispatcherPool"]
```

Sources:
- `[docs/tools/web-fetch.md:1-164]()`
- `[src/agents/openclaw-tools.ts:88-136]()`

---

## Content Extraction & Normalization

When fetching HTML pages, `web_fetch` relies on transformation utilities to convert document structures into clean markdown or plain text (`[src/agents/tools/web-fetch-utils.ts:1-210]()`, `[packages/normalization-core/src/markdown-plain-text.ts:1-110]()`).

- **HTML Content Scanner**: `[src/agents/tools/web-fetch-utils.ts:1-210]()` parses structural elements, block boundaries, and invisible element stripping (such as hidden styles or zero-scale transforms like `scale(0, 0)`) `[docs/tools/web-fetch.md:18-21]()` to prevent prompt injection or payload bloating.
- **Markdown Flattening**: `flattenMarkdownToPlainText` in `[packages/normalization-core/src/markdown-plain-text.ts:45-59]()` strips code fences, processes nested lists and blockquotes, and normalizes spacing for single-line display surfaces `[packages/normalization-core/src/markdown-plain-text.ts:45-59]()`.

Sources:
- `[src/agents/tools/web-fetch-utils.ts:1-210]()`
- `[packages/normalization-core/src/markdown-plain-text.ts:1-110]()`
- `[docs/tools/web-fetch.md:11-45]()`

---

## Tool-Result Management & Capability Profiling

To prevent oversized web content from exhausting the LLM context window, OpenClaw implements structured result handling, truncation, and caching `[docs/tools/web-fetch.md:47-78]()`.

- **Caching**: Results are cached by default (with configurable TTL, e.g., 15 minutes) via `tools.web.fetch.cacheTtlMinutes` to avoid redundant network overhead `[docs/tools/web-fetch.md:94-103]()`.
- **Sender Policy & Profiles**: Web tool availability is governed by the `ResolvedConversationCapabilityProfile`, incorporating sender allowlists, owner-only restrictions, and provider suppression rules `[src/agents/agent-tools.ts:59-61]()`, `[src/agents/agent-tools.ts:130-167]()`.

Sources:
- `[src/agents/agent-tools.ts:59-167]()`
- `[docs/tools/web-fetch.md:47-144]()`

---

