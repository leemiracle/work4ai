<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 14 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/assets/app.css](internal/gui/assets/app.css)
- [internal/gui/assets/app.js](internal/gui/assets/app.js)
- [internal/gui/assets/i18n.js](internal/gui/assets/i18n.js)
- [internal/gui/assets/index.html](internal/gui/assets/index.html)
- [internal/gui/assets/plugins/routing/client.js](internal/gui/assets/plugins/routing/client.js)
- [internal/gui/assets/plugins/routing/i18n.js](internal/gui/assets/plugins/routing/i18n.js)
- [internal/gui/assets/plugins/routing/routing.css](internal/gui/assets/plugins/routing/routing.css)
- [internal/gui/assets/plugins/usage/client.js](internal/gui/assets/plugins/usage/client.js)
- [internal/gui/assets/plugins/usage/i18n.js](internal/gui/assets/plugins/usage/i18n.js)
- [internal/gui/assets/plugins/usage/page.js](internal/gui/assets/plugins/usage/page.js)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)
- [site/i18n.js](site/i18n.js)
- [site/public/docs/ja/privacy.html](site/public/docs/ja/privacy.html)
- [site/public/docs/ja/start.html](site/public/docs/ja/start.html)
- [site/public/docs/privacy.html](site/public/docs/privacy.html)
- [site/public/docs/start.html](site/public/docs/start.html)
- [site/public/docs/zh/privacy.html](site/public/docs/zh/privacy.html)
- [site/public/docs/zh/start.html](site/public/docs/zh/start.html)
- [site/public/index.html](site/public/index.html)
- [site/stable.test.mjs](site/stable.test.mjs)
- [site/worker.js](site/worker.js)
- [site/worker.test.mjs](site/worker.test.mjs)
- [site/wrangler.jsonc](site/wrangler.jsonc)

</details>



## Purpose and Scope
This page defines core domain concepts, architectural terms, and specialized features specific to `magpie`. Each entry includes its technical definition, role in the system, and primary code pointers to facilitate navigation through the codebase.

---

## 1. Core Domain Entities

### Agent
An AI coding assistant (e.g., Claude Code, Codex CLI, Gemini CLI, OpenCode) that runs locally on the user's machine and expects a standard LLM backend API. Magpie detects these agents, intercepts or rewrites their configuration files, and routes their requests through the local proxy [internal/agent/agents.go:28-77]().

### Provider
A configured model vendor or endpoint (such as DeepSeek, Anthropic, or a custom relay) defined by a base URL, API key, and exposed model lists. Providers are stored persistently in providers configuration files [docs/reference.md:56-61]().

### Preset
A built-in template representing a known vendor, relay, or local server (e.g., Ollama, DeepSeek, OpenRouter) containing default endpoints, documentation links, and model pick heuristics [docs/reference.md:56-61]().

### Protocol
An API wire format that magpie can speak or translate between. Supported values include OpenAI Chat Completions (`chat`), OpenAI Responses (`responses`), Anthropic Messages (`anthropic`), and Google Gemini (`gemini`) [docs/subsystems/gateway-routing.md:3-6]().

### Catalog
The unified model database synchronized from `models.dev` and vendor APIs, which defines available models, display names, pricing, and reasoning effort levels across all connected providers [docs/reference.md:62-72]().

### Group
User-made routing groups from the Routing view or derived auto-groups, combining multiple provider models into a single virtual endpoint (`group/<id>`) that distributes load and provides resilience [docs/subsystems/gateway-routing.md:1-8]().

### Profile
A named snapshot of agent configurations and settings that allows users to save and restore complete setup states with a single click [docs/reference.md:81-84]().

Title: Core Domain Entities Mapping
```mermaid
graph TD
  AgentNode["agent.Clients" / "internal/agent/agents.go"] -->|"HTTP Request"| ServerNode["Server.ServeHTTP" / "internal/gateway/gateway.go"]
  ServerNode -->|"Catalog Lookup"| CatalogNode["catalog.Get" / "internal/catalog/catalog.go"]
  ServerNode -->|"Resolves Provider"| ProviderNode["provider.Provider" / "internal/provider/provider.go"]
  ProviderNode -->|"Applies Preset"| PresetNode["Preset" / "internal/provider/preset.go"]
  ProviderNode -->|"Target Protocol"| ProtocolNode["Protocol" / "internal/provider/provider.go"]
  ServerNode -->|"Routing Group"| GroupNode["GroupFor" / "internal/provider/group.go"]
```
Sources: internal/agent/agents.go:28-70, internal/gateway/gateway.go:56-88, internal/catalog/catalog.go:1-60, internal/provider/provider.go:19-85, internal/provider/group.go:1-40

Sources: internal/agent/agents.go:28-77, internal/gateway/gateway.go:56-88, internal/catalog/catalog.go:1-60, internal/provider/provider.go:19-85, internal/provider/group.go:1-40, docs/reference.md:56-84, docs/subsystems/gateway-routing.md:1-8

---

## 2. Authentication & Sessions

### Account
An authenticated session linked to an agent subscription (such as a Claude Pro/Max or ChatGPT Plus subscription). Magpie reads these native credentials directly from disk or the OS Keychain so other agents can utilize the subscription models through the gateway [docs/reference.md:52-55]().

### Login
A remembered subscription account stored in `logins.json`, enabling users to switch between multiple credentials for the same agent without re-running the browser OAuth flow [README.md:71-72]().

### Exclusion
An agent sign-in detected on the machine that the user has explicitly chosen to remove or hide from magpie’s provider list [docs/reference.md:71-72]().

### PKCE
Proof Key for Code Exchange (RFC 7636), utilized during OAuth sign-in flows to securely authenticate users against vendor authorization servers like Anthropic and OpenAI without exposing client secrets [docs/subsystems/gateway-routing.md:1-25]().

Title: Authentication Data Flow
```mermaid
graph TD
  OAuthNode["OAuthCallback" / "internal/provider/signin.go"] -->|"Persists"| LoginNode["LoginRecord" / "internal/provider/logins.go"]
  LoginNode -->|"Hydrates"| AccountNode["Account Struct" / "internal/provider/account.go"]
  AccountNode -->|"Filters Exclusion"| ExclusionNode["Exclusion Check" / "internal/provider/account.go"]
```
Sources: internal/provider/signin.go:80-124, internal/provider/logins.go:25-32, internal/provider/account.go:35-86

Sources: internal/provider/signin.go:80-124, internal/provider/logins.go:25-32, internal/provider/account.go:35-86, docs/reference.md:52-55, docs/subsystems/gateway-routing.md:1-25

---

## 3. Gateway, Routing & Resilience

### Gateway
The local HTTP proxy running on a loopback address (`127.0.0.1:3425`) that accepts agent requests, performs protocol translation, handles fallbacks, and records telemetry [internal/gateway/gateway.go:41-48]().

### Call
A data structure representing an individual request handled by the gateway, storing execution timing, status codes, token usage statistics, and request/response payloads for debugging views [internal/gateway/gateway.go:56-74]().

### Passthrough
A routing mode where requests are forwarded directly to the upstream vendor without schema transformation because the client and upstream speak the exact same protocol [docs/subsystems/gateway-routing.md:4-8]().

### Translate
The process of converting wire formats between different vendor schemas on the fly (e.g., transforming an Anthropic Messages request into OpenAI Chat Completions when routing through a non-Anthropic compatible backend) [docs/subsystems/gateway-routing.md:4-8]().

### Candidate
An eligible upstream key, account, or fallback model evaluated during request planning for a provider or routing group [internal/gateway/fallback.go:38-61]().

### Weighed
The process of evaluating candidates using allowance metrics, rate-limit state, and weighting modes (`smart`, `order`, `rotate`, `usage`, `pace`) to determine dispatch order [docs/subsystems/gateway-routing.md:1-15]().

### Affinity
A conversation stickiness mechanism ensuring subsequent turns stay with the key or account that answered previously, preserving vendor prompt caches [internal/gateway/fallback.go:54-60]().

### Sink
A resilience behavior where a key or account returning 429 despite available quota is temporarily moved to the back of the candidate queue [internal/gateway/fallback.go:36-36]().

### Fallback
An automated resilience mechanism where, if a primary provider fails due to rate limits, quota exhaustion, or server errors before any response bytes are sent, magpie automatically retries the request against an ordered list of backup models [internal/gateway/fallback.go:3-15]().

### Intent Routing
A small decider model mechanism that classifies each incoming turn to route complex requests to powerful models and quick queries to fast, cheap models [docs/subsystems/gateway-routing.md:1-25]().

### Gateway Key
An access key managed via `magpie gateway-key` that allows external clients or shared gateway instances to authenticate against magpie with per-key quotas and model restrictions [docs/subsystems/gateway-routing.md:18-18]().

### Sub2API
An integration pattern for API relays offering windowed token usage limits (e.g., 5-hour, daily, weekly windows) where allowances are read via usage endpoints [docs/reference.md:57-59]().

### Luna Reserve
Internal backend resource management and state handling for Codex / ChatGPT bridge interactions [internal/gateway/codex_backend.go:28-40]().

### Cloak
Specialized request proxying (`claude_cloak`) managing MCP bridging and header injections required to serve Claude Pro/Max subscriptions correctly via the local gateway [docs/subsystems/gateway-routing.md:1-25]().

Title: Gateway Routing and Fallback Pipeline
```mermaid
graph TD
  ServerNode["gateway.Server.ServeHTTP" / "internal/gateway/gateway.go"] -->|"Match Route"| ProtocolCheck{"Compatible Protocol?"}
  ProtocolCheck -->|"Yes"| PassthroughNode["gateway.PassthroughHandler" / "internal/gateway/gateway.go"]
  ProtocolCheck -->|"No"| TranslateNode["gateway.TranslateSchema" / "internal/gateway/gateway.go"]
  PassthroughNode --> CandidateNode["fallback.Candidate" / "internal/gateway/fallback.go"]
  TranslateNode --> CandidateNode
  CandidateNode -->|"Weighed Selection"| AffinityNode["fallback.AffinityCheck" / "internal/gateway/fallback.go"]
  AffinityNode -->|"Rate Limit / 429"| FallbackNode["fallback.Chain" / "internal/gateway/fallback.go"]
  AffinityNode -->|"Success"| VendorNode["Upstream Vendor"]
  FallbackNode --> VendorNode
```
Sources: internal/gateway/gateway.go:41-74, internal/gateway/fallback.go:3-149, docs/subsystems/gateway-routing.md:4-8

Sources: internal/gateway/gateway.go:38-74, internal/gateway/fallback.go:3-61, internal/gateway/codex_backend.go:28-40, docs/subsystems/gateway-routing.md:1-25, docs/reference.md:57-59

---

## 4. Configuration, Storage & System Operations

### Surgical Edit
Precise file modification logic (`internal/edit`) capable of updating JSON, TOML, environment files, or text configurations while strictly preserving existing comments, whitespace, and formatting [docs/reference.md:43-45]().

### Stash
A temporary storage mechanism used by agent adapters to back up original configuration files before performing modifications or legacy migrations [docs/subsystems/agent-wiring.md:20-20]().

### Drift
The state where an agent's underlying configuration file has been modified externally or drifted from magpie's applied state ledger (`applied.json`) [docs/subsystems/agent-wiring.md:8-19]().

### Wired / Joined
The status of an agent whose configuration has been successfully integrated or linked to magpie's local gateway endpoint and managed model pointer [docs/subsystems/agent-wiring.md:3-9]().

### Tier / Flavor
Configuration parameters representing reasoning effort levels (e.g., minimal, low, medium, high, max) passed to advanced reasoning models [docs/reference.md:80-90]().

### Mover / Retired Built-in
Built-in vendor endpoints or model definitions that have been deprecated, migrated, or marked as retired (`provider.Unretire`) by upstream changes, tracked dynamically to clean up routing catalogs [internal/gateway/routing.go:89-91]().

### Mask Record
Persistent audit logs and storage entries (`internal/maskrec`, `gateway/masked.go`) that record PII redaction and masking events applied to outbound prompts before transmission [internal/gateway/gateway.go:43-46]().

Title: Configuration Drift and Surgical Editing Flow
```mermaid
graph TD
  ConfigFile["agent.Config" / "internal/agent/applied.go"] -->|"Drift Check"| AppliedLedger["agent.AppliedLedger" / "internal/agent/applied.go"]
  AppliedLedger -->|"External Modification"| DriftState["Drift State" / "docs/subsystems/agent-wiring.md"]
  DriftState -->|"Reapply / Surgical Edit"| EditEngine["edit.SetJSON" / "internal/edit"]
  EditEngine -->|"Preserves Formatting"| ConfigFile
  StashBackup["agent.Stash" / "internal/agent/stash.go"] -->|"Snapshots"| ConfigFile
```
Sources: docs/reference.md:43-45, docs/subsystems/agent-wiring.md:3-21, internal/agent/applied.go:1-50, internal/gateway/routing.go:89-91, internal/gateway/gateway.go:43-46

Sources: docs/reference.md:43-45, docs/subsystems/agent-wiring.md:3-20, internal/agent/applied.go:1-50, internal/gateway/routing.go:89-91, internal/gateway/gateway.go:43-46

---

## 5. Library, Plugins & Extensions

### RTK
Token-saver tool integration hooks installed per agent to reduce context overhead [docs/subsystems/library.md:1-25]().

### Skill
Sharable capability bundles containing `SKILL.md` definitions synced across agent environments from the shared library plane [docs/subsystems/library.md:1-25]().

### MCP Server
Model Context Protocol servers (stdio, HTTP, SSE) distributed via the library and integrated into agents for tool execution [docs/subsystems/library.md:1-25]().

### Plugin
JavaScript-based runtimes (`internal/plugin`) supporting community provider packages and custom gateway middleware [internal/gateway/gateway.go:34-39]().

### Middleware
Gateway interceptors implemented through plugins or internal hooks that inspect, rewrite, or log every incoming request and outgoing response [docs/subsystems/gateway-routing.md:10-12]().

### Quick Panel
A compact desktop GUI component or tray menu panel designed for rapid switching of default models, checking usage limits, and managing active agents [docs/reference.md:15-18]().

### Usage Ledger
Persistent accounting ledger tracking token counts, cache hits, cost estimates, and rate-limit windows across sessions and providers [internal/gateway/gateway.go:38-38]().

Title: Library and Plugin Integration Architecture
```mermaid
graph TD
  LibrarySync["library.Sync" / "internal/library/sync.go"] -->|"Installs"| RTKHook["RTK Hook" / "docs/subsystems/library.md"]
  LibrarySync -->|"Syncs"| SkillMarkdown["Skill SKILL.md" / "internal/library/skills.go"]
  LibrarySync -->|"Deploys"| MCPServer["MCP Server" / "internal/library/mcp.go"]
  PluginHost["plugin.Host" / "internal/plugin/host.go"] -->|"Executes"| MiddlewareInterceptor["gwmw.Middleware" / "docs/subsystems/gateway-routing.md"]
  PluginHost -->|"Reports"| UsageLedger["usage.Ledger" / "internal/usage/ledger.go"]
```
Sources: internal/gateway/gateway.go:34-39, internal/library/sync.go:1-30, internal/library/skills.go:1-20, internal/library/mcp.go:1-20, docs/subsystems/library.md:1-25, docs/reference.md:15-18

Sources: internal/gateway/gateway.go:34-39, docs/subsystems/library.md:1-25, docs/subsystems/gateway-routing.md:10-12, docs/reference.md:15-18