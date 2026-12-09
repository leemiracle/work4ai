<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 4 Routing Groups & Intent Routing · fetched 2026-11-28 -->

# Routing Groups & Intent Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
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

</details>



This page provides a high-level overview of magpie's routing groups, multi-provider load balancing, intent-based classification rules, and live telemetry trace visualization. Magpie unifies multiple provider endpoints and keys into logical routing groups (`[internal/provider/group.go:1-22]()`), evaluates conversational intent via small decider models (`[internal/gateway/rules.go:1-20]()`), and records routing decisions for real-time inspection in the desktop GUI (`[internal/gui/assets/plugins/routing/client.js:1-17]()`).

For deep technical details, see the child pages:
- [Group Model & Routing Modes](#4.1) — provider/group.go, routing.go — smart/order/rotate/usage/pace weighing, affinity, sink, fast mode, auto groups, groups CLI and GUI API.
- [Rules & Intent Deciders](#4.2) — gateway/rules.go, classify.go, decide.go, group rules parsing, intent routing with a small decider model, TUI routing view.
- [Routing Trace & Telemetry UI](#4.3) — gateway/trace.go ring buffer, history.go, Weighed records, routing.js SVG stage, routing GUI tests.

---

## 1. Group Model & Routing Groups

Routing groups allow agents to target a single logical identifier (`group/<id>`) that abstracts over multiple providers, models, or accounts (`[internal/provider/group.go:1-22]()`). Groups can be explicitly defined by the user or automatically created by magpie whenever two or more providers serve a model under the same name (`[internal/provider/group.go:9-11]()`). 

Each group manages its member ordering, matching patterns, fallback behaviors, and routing algorithms (`[internal/provider/group.go:101-108]()`). Members can also include nested groups up to a depth limit (`[internal/provider/group.go:17-21]()`).

```mermaid
graph TD
    AgentRequest["AgentRequest"] --> gatewayServe["gateway.serve"]
    gatewayServe --> GroupFor["provider.GroupFor"]
    GroupFor --> planGroup["gateway.planGroup"]
    planGroup --> candidate["fallback.go:candidate"]
```
*Diagram 1: Bridging natural language routing group definitions to underlying code functions like `provider.GroupFor` and `gateway.planGroup`.*

Sources: `[internal/provider/group.go:1-22]()`, `[internal/gateway/fallback.go:39-75]()`, `[internal/provider/group.go:17-21]()`

For details, see [Group Model & Routing Modes](#4.1).

---

## 2. Routing Modes, Weighing & Sink

Magpie distributes requests across a provider's or group's keys and accounts using several selectable strategies: smart selection, strict ordering, round-robin rotation, least-used balancing (`usage`), pace-based balancing (`pace`), or weighted distribution (`[internal/provider/routing.go:21-30]()`, `[internal/gateway/routing.go:3-12]()`).

Additionally, features like **Sink** push rate-limited keys with remaining quota to the back of the candidate queue (`[internal/provider/routing.go:61-71]()`), while **Affinity** ensures conversational continuity by sticking subsequent turns to the account or key that previously answered, preserving upstream prompt caches (`[internal/provider/group.go:49-66]()`).

```mermaid
graph TD
    CandidatePool["CandidatePool"] --> perKey["routing.go:perKey"]
    perKey --> AllowanceFor["routing.go:Allowance.For"]
    AllowanceFor --> attempt["gateway.attempt"]
    attempt --> RouteTrace["trace.go:Route"]
```
*Diagram 2: Flow of candidate weighing and attempt execution through routing code modules.*

Sources: `[internal/provider/routing.go:21-30]()`, `[internal/gateway/routing.go:3-12]()`, `[internal/provider/routing.go:61-71]()`

For details, see [Group Model & Routing Modes](#4.1).

---

## 3. Rules & Intent Deciders

Groups can evaluate incoming prompts dynamically using structured rules (`[internal/gateway/rules.go:3-7]()`). Rules match on prompt attributes such as length, presence of images, requested reasoning effort, or specific agents (`[internal/gateway/rules.go:26-81]()`). 

When a group has an automated intent classifier configured (`[internal/gateway/rules.go:57-59]()`), magpie queries a lightweight model at the start of a turn to determine conversational intent and route the request to the appropriate member model (`[internal/gateway/rules.go:83-101]()`).

Sources: `[internal/gateway/rules.go:3-7]()`, `[internal/gateway/rules.go:26-81]()`, `[internal/gateway/rules.go:83-101]()`

For details, see [Rules & Intent Deciders](#4.2).

---

## 4. Routing Trace & Telemetry UI

Every gateway request records a comprehensive telemetry trace (`[internal/gateway/trace.go:3-9]()`) containing candidate weighing metrics, allowance windows, token counts, error states, and final selection results (`[internal/gateway/trace.go:34-131]()`). 

The desktop frontend consumes these records via the live routing stage (`[internal/gui/assets/plugins/routing/client.js:1-17]()`), rendering an interactive SVG pipeline view that displays requests moving from agents through magpie to the chosen provider accounts (`[internal/gui/assets/plugins/routing/client.js:43-85]()`, `[internal/gui/assets/plugins/routing/routing.css:1-12]()`).

Sources: `[internal/gateway/trace.go:3-9]()`, `[internal/gateway/trace.go:34-131]()`, `[internal/gui/assets/plugins/routing/client.js:1-17]()`, `[internal/gui/assets/plugins/routing/routing.css:1-12]()`

For details, see [Routing Trace & Telemetry UI](#4.3).

---

