<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 6 AI Gateway (aibridge) · fetched 2026-11-13 -->

# AI Gateway (aibridge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aibridge/bridge.go](aibridge/bridge.go)
- [aibridge/bridge_internal_test.go](aibridge/bridge_internal_test.go)
- [aibridge/bridge_test.go](aibridge/bridge_test.go)
- [aibridge/config/config.go](aibridge/config/config.go)
- [aibridge/inflight.go](aibridge/inflight.go)
- [aibridge/inflight_internal_test.go](aibridge/inflight_internal_test.go)
- [aibridge/intercept/keyfailover_test.go](aibridge/intercept/keyfailover_test.go)
- [aibridge/intercept/openai_errors.go](aibridge/intercept/openai_errors.go)
- [aibridge/intercept/openai_errors_test.go](aibridge/intercept/openai_errors_test.go)
- [aibridge/internal/integrationtest/agent_firewall_internal_test.go](aibridge/internal/integrationtest/agent_firewall_internal_test.go)
- [aibridge/internal/integrationtest/keypool_failover_internal_test.go](aibridge/internal/integrationtest/keypool_failover_internal_test.go)
- [aibridge/internal/testutil/mockprovider.go](aibridge/internal/testutil/mockprovider.go)
- [aibridge/passthrough.go](aibridge/passthrough.go)
- [aibridge/passthrough_internal_test.go](aibridge/passthrough_internal_test.go)
- [aibridge/provider/anthropic.go](aibridge/provider/anthropic.go)
- [aibridge/provider/anthropic_internal_test.go](aibridge/provider/anthropic_internal_test.go)
- [aibridge/provider/copilot.go](aibridge/provider/copilot.go)
- [aibridge/provider/copilot_internal_test.go](aibridge/provider/copilot_internal_test.go)
- [aibridge/provider/disabled.go](aibridge/provider/disabled.go)
- [aibridge/provider/openai.go](aibridge/provider/openai.go)
- [aibridge/provider/openai_internal_test.go](aibridge/provider/openai_internal_test.go)
- [aibridge/provider/provider.go](aibridge/provider/provider.go)
- [aibridge/recorder/async_recorder.go](aibridge/recorder/async_recorder.go)
- [aibridge/routing/limits.go](aibridge/routing/limits.go)
- [aibridge/routing/routes.go](aibridge/routing/routes.go)
- [coderd/aibridged/export_test.go](coderd/aibridged/export_test.go)
- [coderd/aibridged/pool.go](coderd/aibridged/pool.go)
- [coderd/aibridged/pool_drain_test.go](coderd/aibridged/pool_drain_test.go)
- [coderd/aibridged/pool_test.go](coderd/aibridged/pool_test.go)
- [coderd/x/chatd/chattool/skill.go](coderd/x/chatd/chattool/skill.go)
- [coderd/x/chatd/chattool/skill_test.go](coderd/x/chatd/chattool/skill_test.go)
- [docs/admin/integrations/nix.md](docs/admin/integrations/nix.md)
- [docs/ai-coder/agent-relay/claude-code.md](docs/ai-coder/agent-relay/claude-code.md)
- [docs/ai-coder/agent-relay/cursor.md](docs/ai-coder/agent-relay/cursor.md)
- [docs/ai-coder/agent-relay/index.md](docs/ai-coder/agent-relay/index.md)
- [docs/ai-coder/agents/acp-subagents.md](docs/ai-coder/agents/acp-subagents.md)
- [docs/ai-coder/agents/bring-your-own-mcp-servers.md](docs/ai-coder/agents/bring-your-own-mcp-servers.md)
- [docs/ai-coder/agents/extending-agents.md](docs/ai-coder/agents/extending-agents.md)
- [docs/ai-coder/agents/projects.md](docs/ai-coder/agents/projects.md)
- [docs/ai-coder/ai-governance.md](docs/ai-coder/ai-governance.md)
- [docs/ai-coder/best-practices.md](docs/ai-coder/best-practices.md)
- [docs/ai-coder/index.md](docs/ai-coder/index.md)
- [docs/images/guides/ai-agents/acp-context-popup.png](docs/images/guides/ai-agents/acp-context-popup.png)
- [docs/images/guides/ai-agents/acp-delegation.png](docs/images/guides/ai-agents/acp-delegation.png)
- [docs/images/guides/ai-agents/agent-relay-stack.png](docs/images/guides/ai-agents/agent-relay-stack.png)
- [docs/images/guides/ai-agents/agent-relay-workflow.png](docs/images/guides/ai-agents/agent-relay-workflow.png)
- [docs/manifest/ai-coder/agents.yml](docs/manifest/ai-coder/agents.yml)
- [docs/reference/glossary.md](docs/reference/glossary.md)

</details>



## Purpose and scope

The **AI Gateway**, known in the codebase as `aibridge`, provides a governed path for AI client requests to reach configured providers. It supports embedded operation in `coderd` and an optional standalone deployment; this parent page summarizes how interception, deployment, provider configuration, and usage governance fit together. [docs/ai-coder/ai-governance.md:11]()

For implementation and operational details, see [Interception Pipeline](#6.1), [aibridged Service and Deployment](#6.2), and [Providers, Pricing and Spend](#6.3).

Sources: [docs/ai-coder/ai-governance.md:11]()

## 6.1 Interception Pipeline

The gateway accepts requests in OpenAI-compatible formats, including Chat Completions and Responses, and the Anthropic Messages format. Provider adapters create interceptors for supported routes; the Anthropic adapter, for example, selects a streaming or blocking Messages interceptor based on the request. [aibridge/provider/anthropic.go:147-190]()

Interceptors mediate upstream calls and can record prompts, token usage, and tool invocations. They also support centralized provider credentials and BYOK flows; key-pool failover is one part of centralized credential handling. [aibridge/provider/anthropic.go:193-203]()

**Diagram: Client request to provider interception**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Client["AI client"]
    Endpoint["Coder AI Gateway endpoint"]
    Upstream["Configured AI provider"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    ProviderI["provider.Provider interface"]
    AnthropicP["provider.Anthropic"]
    CreateInterceptorM["Anthropic.CreateInterceptor()"]
    StreamingI["messages.NewStreamingInterceptor()"]
    BlockingI["messages.NewBlockingInterceptor()"]
    RecorderI["recorder.Recorder interface"]
    KeyPoolS["keypool.Pool"]
  end

  Client --> Endpoint
  Endpoint --> AnthropicP
  AnthropicP -- "implements" --> ProviderI
  AnthropicP --> CreateInterceptorM
  CreateInterceptorM -- "if stream" --> StreamingI
  CreateInterceptorM -- "if not stream" --> BlockingI
  StreamingI --> Upstream
  BlockingI --> Upstream
  StreamingI --> RecorderI
  BlockingI --> RecorderI
  StreamingI --> KeyPoolS
  BlockingI --> KeyPoolS
```

Sources: [aibridge/provider/anthropic.go:28-37](), [aibridge/provider/anthropic.go:147-190](), [aibridge/provider/anthropic.go:193-203](), [aibridge/provider/provider.go:70-129]()

For details, see [Interception Pipeline](#6.1).

Sources: [aibridge/provider/anthropic.go:147-203]()

## 6.2 aibridged Service and Deployment

By default, the gateway runs inside `coderd` and brokers requests to configured providers. A standalone gateway is an alternative when AI traffic needs dedicated compute, independent scaling, or a separate network endpoint. Both embedded and standalone instances fetch provider configuration from Coder. [docs/ai-coder/ai-governance.md:11]()

The `aibridge.RequestBridge` is the core HTTP handler for the AI Gateway. It is responsible for masquerading as AI providers' APIs, intercepting requests and responses to provide a centralized governance layer. [aibridge/bridge.go:34-37]() It uses an `InflightGate` to manage concurrent requests and graceful shutdown. [aibridge/bridge.go:51-52](), [aibridge/inflight.go:19-20]()

The `coderd/aibridged` package manages a pool of `aibridge.RequestBridge` instances, caching them by session key and initiator ID. [coderd/aibridged/pool.go:38-40]() This pool allows for efficient reuse of gateway instances and supports dynamic updates to provider configurations via `ReplaceProviders`. [coderd/aibridged/pool.go:45-46]()

Client tools can connect by configuring an API base URL, or through an AI Gateway Proxy when a tool does not support base URL configuration. The standalone endpoint uses a different path prefix from the `coderd` endpoint. [docs/reference/glossary.md:52-57]()

**Diagram: Deployment choices and client routing**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Tool["AI coding tool"]
    Embedded["Embedded gateway"]
    Standalone["Standalone gateway"]
    ControlPlane["Coder control plane"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CoderdProcess["coderd process"]
    AIGatewayRoute["/api/v2/ai-gateway"]
    AibridgeproxydProcess["aibridgeproxyd process"]
    ProviderConfigAPI["AI Provider Configuration API"]
    RequestBridgeS["aibridge.RequestBridge struct"]
    CachedBridgePoolS["aibridged.CachedBridgePool struct"]
  end

  Tool -- "HTTP request" --> AIGatewayRoute
  AIGatewayRoute --> CoderdProcess
  CoderdProcess --> CachedBridgePoolS
  CachedBridgePoolS --> RequestBridgeS
  Tool -- "HTTP request (proxy)" --> AibridgeproxydProcess
  AibridgeproxydProcess --> CoderdProcess
  CoderdProcess --> ProviderConfigAPI
  AibridgeproxydProcess --> ProviderConfigAPI
```

Sources: [docs/ai-coder/ai-governance.md:11](), [docs/reference/glossary.md:52-57](), [aibridge/bridge.go:34-37](), [aibridge/bridge.go:51-52](), [aibridge/inflight.go:19-20](), [coderd/aibridged/pool.go:38-40](), [coderd/aibridged/pool.go:45-46]()

For details, see [aibridged Service and Deployment](#6.2).

Sources: [docs/ai-coder/ai-governance.md:11](), [docs/reference/glossary.md:52-57]()

## 6.3 Providers, Pricing and Spend

Administrators manage deployment-scoped providers through the dashboard or AI Providers API. Supported provider types map to either the OpenAI API format or the Anthropic API format; provider configuration changes take effect without restarting `coderd`.

The `provider.Provider` interface defines the contract for AI providers, including methods for `Type()`, `Name()`, `BaseURL()`, `BridgedRoutes()`, `PassthroughRoutes()`, and `CreateInterceptor()`. [aibridge/provider/provider.go:70-129]() Implementations like `provider.OpenAI`, `provider.Anthropic`, and `provider.Copilot` handle specific API interactions and credential resolution. [aibridge/provider/openai.go:38-60](), [aibridge/provider/anthropic.go:31-35](), [aibridge/provider/copilot.go:41-65]()

The gateway records prompts, token usage, tool invocations, and model reasoning for monitoring and auditing. Its metrics include interception counts, prompt and token totals, and key-pool state; provider pricing and spend reporting are covered in the child page. [docs/ai-coder/ai-governance.md:37-40](), [docs/ai-coder/ai-governance.md:55-58]()

| Area | Overview |
|---|---|
| Provider management | Deployment-scoped configuration through the dashboard or API. |
| API formats | OpenAI-compatible Chat Completions and Responses, and Anthropic Messages. |
| Usage records | Prompts, token usage, tool invocations, and model reasoning. [docs/ai-coder/ai-governance.md:37-40]() |
| Monitoring | Metrics for interceptions, prompts, tokens, providers, and key pools. [docs/ai-coder/ai-governance.md:55-58]() |
| Spend and budgets | See the child page for pricing, budgets, and spend-reporting details. |

Sources: [docs/ai-coder/ai-governance.md:37-40](), [docs/ai-coder/ai-governance.md:55-58](), [aibridge/provider/provider.go:70-129](), [aibridge/provider/openai.go:38-60](), [aibridge/provider/anthropic.go:31-35](), [aibridge/provider/copilot.go:41-65]()

For details, see [Providers, Pricing and Spend](#6.3).

Sources: [docs/ai-coder/ai-governance.md:37-40](), [docs/ai-coder/ai-governance.md:55-58]()

## Links to Child Pages for Detailed Technical Information

- [Interception Pipeline](#6.1) — `aibridge` routing, provider adapters, interceptors, recording, and key pools.
- [aibridged Service and Deployment](#6.2) — embedded and standalone deployment, service operation, and gateway keys.
- [Providers, Pricing and Spend](#6.3) — provider APIs, pricing, budgets, and usage and spend reporting.

Sources: [docs/ai-coder/ai-governance.md:11]()

---

