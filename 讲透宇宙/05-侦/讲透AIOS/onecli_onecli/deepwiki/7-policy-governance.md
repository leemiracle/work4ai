<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 7 Policy & Governance · fetched 2026-11-16 -->

# Policy & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gateway/Cargo.lock](apps/gateway/Cargo.lock)
- [apps/gateway/Cargo.toml](apps/gateway/Cargo.toml)
- [packages/api/src/routes/gateway.ts](packages/api/src/routes/gateway.ts)

</details>



Traffic policy rules provide a governance layer for the OneCLI gateway, allowing administrators to control traffic patterns for AI agents. Rules can be used to prevent agents from accessing sensitive endpoints (Block), set up manual review workflows (Manual Approval), or protect upstream APIs from excessive usage (Rate Limit). Rules are evaluated in real-time by the Rust gateway and can be scoped to specific agents or applied globally across an account.

This is a parent page. For detailed authoring guides, see [Creating and Managing Rules](#7.1). For runtime execution details, see [Gateway Policy Enforcement](#7.2).

## Overview of Policy Logic

The policy system operates by matching incoming request metadata against a set of defined rules. Each rule consists of a matching pattern (Host, Path, and Method) and an associated action.

| Action | Behavior | Gateway Response |
| :--- | :--- | :--- |
| **Block** | Immediately terminates the request if patterns match. | `403 Forbidden` |
| **Manual Approval** | Suspends the request until an administrator approves it via the dashboard. | `202 Accepted` (Pending) |
| **Rate Limit** | Tracks request volume in fixed time windows (minute, hour, day). | `429 Too Many Requests` |

The gateway evaluates rules sequentially. The `PolicyDecision` enum represents the final outcome of this evaluation [apps/gateway/src/policy.rs:57-74](). In a deny-by-default posture, the gateway specifically checks for `BlockedByDefaultPolicy` if no explicit allow rule is found [apps/gateway/src/policy.rs:72-73](). Enforcement happens both for standard HTTP requests in `forward.rs` and for WebSocket upgrades in `websocket.rs` [apps/gateway/src/gateway/websocket.rs:154-192]().

### Policy Data Flow

This diagram illustrates how a policy rule bridges the Natural Language Space (Dashboard UI) to the Code Entity Space in the Rust gateway.

**Rule Configuration to Enforcement**
```mermaid
graph TD
    subgraph "Next.js Dashboard (Natural Language Space)"
        A["RuleDialog"] -- "updateRule()" --> B["ServerAction"]
        B -- "Prisma" --> C[("PostgreSQL")]
    end

    subgraph "Rust Gateway (Code Entity Space)"
        D["db.rs::PolicyV2Rules"] -- "Loaded into" --> E["PolicyEngine"]
        E -- "evaluate()" --> F["PolicyDecision"]
        F -- "If RateLimit" --> G["check_rate_limit()"]
        G -- "incr(key)" --> H["CacheStore"]
    end

    C -.-> D
```
Sources: [apps/gateway/src/connect.rs:106-106](), [apps/gateway/src/gateway/mitm.rs:92-110](), [apps/gateway/src/policy_engine.rs:1-20](), [apps/gateway/src/policy.rs:16-39]()

## Creating and Managing Rules

Rules are managed through the dashboard interface and persisted in the database. Administrators can configure host patterns, path patterns, and specific HTTP methods to target precise API endpoints. In the modern attach-model, agent permissions are compiled into these policy rules to determine which credentials (`Secret` or app connections) an agent may use [apps/gateway/src/connect.rs:31-60]().

For detailed instructions on authoring policy rules, per-agent scoping, block vs rate-limit vs ask actions, and org-level policy, see [Creating and Managing Rules](#7.1).

### Key Components
- **`PolicyEngine`**: The central component in the gateway that evaluates requests against cached policy rules [apps/gateway/src/policy_engine.rs:44]().
- **Injection Rules**: Credentials matched during the `CONNECT` phase are converted into `InjectionRule` structs, which are then applied during the MITM phase [apps/gateway/src/connect.rs:77-80]().
- **`ResolvedRules`**: A container for all context needed for a request, including `policy_rules_v2` and `available_apps` [apps/gateway/src/gateway/mitm.rs:27-28]().

Sources: [apps/gateway/src/connect.rs:77-113](), [apps/gateway/src/gateway/mitm.rs:99-112]()

## Gateway Policy Enforcement

The Rust gateway performs policy enforcement at the request level. It re-resolves rules from the cache for every individual HTTP request within a MITM session to ensure that dashboard changes take effect immediately without requiring the agent to reconnect [apps/gateway/src/gateway/mitm.rs:99-101]().

For a technical deep dive into first-match semantics, rate-limit windows, block responses, cache invalidation, and enforcement test fixtures, see [Gateway Policy Enforcement](#7.2).

### Enforcement Mechanism

During the request lifecycle, the gateway calls `policy_engine::evaluate` to determine if a request should proceed. This evaluation considers the agent context (`ProxyContext`), the target host/path, and whether the request contains injected credentials [apps/gateway/src/gateway/forward.rs:24-25]().

**Gateway Evaluation Logic**
```mermaid
graph TD
    subgraph "gateway::mitm.rs"
        H["resolve_rules()"] --> I["CacheStoreLookup"]
    end

    subgraph "policy_engine.rs"
        I -- "Rules" --> J["evaluate()"]
        J --> K{"PolicyDecision"}
        K -- "Allow" --> L["forward_request()"]
        K -- "Blocked" --> M["json_error()"]
    end

    subgraph "gateway::forward.rs"
        L --> O["hooks::pre_forward()"]
        O -- "BudgetQuotaCheck" --> P["UpstreamDispatch"]
    end
```
Sources: [apps/gateway/src/gateway/mitm.rs:99-112](), [apps/gateway/src/gateway/forward.rs:144-156](), [apps/gateway/src/gateway/hooks.rs:147-158]()

### Special Bypasses and Hooks
- **LLM Host Detection**: The gateway uses `is_llm_host` to identify traffic to providers like OpenAI or Anthropic, which may be treated differently by the policy engine [apps/gateway/src/policy.rs:174-184]().
- **Cloud Hooks**: In the Cloud edition, the gateway executes additional hooks for `granular_access` (e.g., scoping specific resources) and `budget` (checking spend caps) during the `pre_forward` stage [apps/gateway/src/gateway/hooks.rs:163-192]().

Sources: [apps/gateway/src/policy.rs:174-184](), [apps/gateway/src/gateway/hooks.rs:1-20]()

---

