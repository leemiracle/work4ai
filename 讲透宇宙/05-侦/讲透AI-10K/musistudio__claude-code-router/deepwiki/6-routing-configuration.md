<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 6 Routing Configuration · fetched 2026-11-19 -->

# Routing Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/routing.md](docs/src/content/docs/en/configuration/routing.md)
- [docs/src/content/docs/zh/configuration/routing.md](docs/src/content/docs/zh/configuration/routing.md)
- [packages/core/src/gateway/claude-code-router-plugin.ts](packages/core/src/gateway/claude-code-router-plugin.ts)
- [packages/core/test/unit/gateway/codex-patch-bridge.test.mjs](packages/core/test/unit/gateway/codex-patch-bridge.test.mjs)
- [packages/core/test/unit/gateway/router-builtins.test.mjs](packages/core/test/unit/gateway/router-builtins.test.mjs)
- [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs](packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs)
- [packages/core/test/unit/routing/route-script-runtime.test.mjs](packages/core/test/unit/routing/route-script-runtime.test.mjs)

</details>



The routing system in Claude Code Router (CCR) acts as a local orchestration and decision-making layer that determines which upstream provider, credential pool, and model serves an incoming request `[packages/core/src/gateway/claude-code-router-plugin.ts:52-70]()`. Unlike static API gateways, CCR evaluates request content, built-in agent headers, subagent tags, and user-defined rules to dynamically select or rewrite target models and route configurations `[docs/src/content/docs/en/configuration/routing.md:12-32]()`.

This page provides a high-level overview of the routing subsystem. For detailed technical specifications, refer to the child pages linked below.

## Routing Rules and Policy Engine

Custom routing in CCR is driven by sequential `RouterRule` definitions evaluated by the policy engine `[docs/src/content/docs/en/configuration/routing.md:66-68]()`. Each rule defines match conditions against `request.header` or `request.body`, and a set of rewrite operations that transform parameters before they reach upstream providers `[docs/src/content/docs/en/configuration/routing.md:74-80]`. When standard condition operators are insufficient, Node.js route scripts executed via a secure worker runtime provide programmatic control over model selection and request transformation `[docs/src/content/docs/en/configuration/routing.md:84-113]()`.

For condition operators, rewrite actions, rule evaluation order, and script testing utilities, see [Routing Rules](#6.1).

### Gateway Routing Logic

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Req["ClientRequestPayload"]
    end

    subgraph "CodeEntitySpace"
        Plugin["ClaudeCodeRouterPlugin"]
        Compiler["compileRouterConfig()"]
        RuleEngine["resolveConfiguredRouteDecision()"]
        ScriptRuntime["RouteScriptRuntime"]
    end

    Req --> Plugin
    Plugin --> Compiler
    Compiler --> RuleEngine
    RuleEngine -->|"Script Evaluation"| ScriptRuntime
```

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:52-121](), [docs/src/content/docs/en/configuration/routing.md:66-85]()

## Subagent and Workflow Routing

For coding agents that spawn child tasks (such as Claude Code subagents, tasks, and workflows), CCR injects model descriptions into tool definitions and extracts `<CCR-SUBAGENT-MODEL>` tags from prompt streams `[docs/src/content/docs/en/configuration/routing.md:16-32]()`. This allows parent agents to dynamically direct subagents to cost-effective, specialized, or long-context models without manual configuration changes in the underlying CLI tool `[docs/src/content/docs/en/configuration/routing.md:46-54]()`.

For details on tag mechanics, tool description injection, and virtual suffix handling, see [Subagent and Workflow Routing](#6.2).

## Fallback, Credential Pools and Model Chains

To ensure high availability and resilience against upstream rate limits (`429`) or provider outages (`5xx`), CCR supports multi-tier failover mechanisms `[docs/src/content/docs/en/configuration/routing.md:5-5]()`. When a model request fails, the upstream executor classifies the failure, rotates credentials across pools, applies exponential backoff, and sequences through fallback targets defined in the router configuration `[docs/src/content/docs/en/configuration/routing.md:144-165]()`.

For failure classification, retry behavior, and credential rotation strategies, see [Fallback, Credential Pools and Model Chains](#6.3).

## Model Discovery and Catalog

The model registry and catalog handle dynamic model enumeration, synchronization with upstream endpoints (`/v1/models`), Claude CLI bootstrapping, context window resolution, and capability overrides `[packages/core/src/gateway/claude-code-router-plugin.ts:12-12]()`. Descriptions assigned to models in the catalog serve as the enablement switch for subagent auto-routing prompts `[docs/src/content/docs/en/configuration/routing.md:35-37]()`.

For details on registry caching, catalog generation, and context window mapping, see [Model Discovery and Catalog](#6.4).

### Configuration Entity Mapping

```mermaid
classDiagram
    class AppConfig {
        +RouterConfig Router
        +GatewayProviderConfig[] Providers
    }
    class RouterConfig {
        +RouterRule[] rules
        +RouterFallbackConfig fallback
        +RouterBuiltInRulesConfig builtInRules
    }
    class RouterRule {
        +string name
        +RouterRuleCondition condition
        +RouterRuleRewrite[] rewrites
        +boolean enabled
    }
    class CompiledRouterConfig {
        +ModelRegistry modelRegistry
        +CompiledRouterRule[] rules
    }

    AppConfig *-- RouterConfig
    RouterConfig *-- RouterRule
    CompiledRouterConfig --> RouterConfig : "compiles via compileRouterConfig"
```

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:52-60](), [docs/src/content/docs/en/configuration/routing.md:66-80]()

---

