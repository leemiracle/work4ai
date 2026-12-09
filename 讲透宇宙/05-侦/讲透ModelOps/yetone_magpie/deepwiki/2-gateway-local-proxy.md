<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 2 Gateway (Local Proxy) · fetched 2026-11-28 -->

# Gateway (Local Proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/aistudio_thinking_test.go](internal/gateway/aistudio_thinking_test.go)
- [internal/gateway/anthropic.go](internal/gateway/anthropic.go)
- [internal/gateway/chat.go](internal/gateway/chat.go)
- [internal/gateway/codeassist.go](internal/gateway/codeassist.go)
- [internal/gateway/codeassist_names_test.go](internal/gateway/codeassist_names_test.go)
- [internal/gateway/codeassist_test.go](internal/gateway/codeassist_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/gateway_test.go](internal/gateway/gateway_test.go)
- [internal/gateway/gemini.go](internal/gateway/gemini.go)
- [internal/gateway/gemini_first_turn_test.go](internal/gateway/gemini_first_turn_test.go)
- [internal/gateway/gemini_model_last_test.go](internal/gateway/gemini_model_last_test.go)
- [internal/gateway/gemini_tools_test.go](internal/gateway/gemini_tools_test.go)
- [internal/gateway/gemini_view_image_test.go](internal/gateway/gemini_view_image_test.go)
- [internal/gateway/grok_relay_think_test.go](internal/gateway/grok_relay_think_test.go)
- [internal/gateway/group_test.go](internal/gateway/group_test.go)
- [internal/gateway/ir.go](internal/gateway/ir.go)
- [internal/gateway/minimax_think_test.go](internal/gateway/minimax_think_test.go)
- [internal/gateway/plain_schema_test.go](internal/gateway/plain_schema_test.go)
- [internal/gateway/prefill.go](internal/gateway/prefill.go)
- [internal/gateway/prefill_test.go](internal/gateway/prefill_test.go)
- [internal/gateway/responses.go](internal/gateway/responses.go)
- [internal/gateway/responses_allowed_tools_test.go](internal/gateway/responses_allowed_tools_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/testdata/vertex_openai_thoughts.sse](internal/gateway/testdata/vertex_openai_thoughts.sse)
- [internal/gateway/think_code_test.go](internal/gateway/think_code_test.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gateway/translate_stream_test.go](internal/gateway/translate_stream_test.go)
- [internal/gateway/wire_effort_test.go](internal/gateway/wire_effort_test.go)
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
- [internal/provider/account_test.go](internal/provider/account_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)

</details>



## Purpose and Scope

The Gateway is the core local proxy engine of Magpie, implemented as a lightweight HTTP server listening on loopback (default `127.0.0.1:3425`) [internal/gateway/gateway.go:41-49]. It intercepts requests from AI coding agents (such as Claude Code, Codex, Gemini CLI, Zed, VS Code, etc.), translates provider protocols on-the-fly, manages automatic fallback and resilience across multiple LLM backends, tracks call telemetry, and bridges proprietary subscription endpoints and vendor-native backends [docs/subsystems/gateway-routing.md:1-8].

This is a parent page providing a high-level architectural overview of the gateway. Detailed technical documentation for each subsystem is available in the child pages:
- [Request Routing & Lifecycle](#2.1) — Server struct, endpoints, model resolution, passthrough vs translate, Call telemetry, token counting, limits, redaction.
- [Protocol Translation](#2.2) — chat.go, responses.go, anthropic.go, gemini.go, ir.go, sse.go, sniff.go, chattidy, textcalls — schema translation and streaming.
- [Fallback & Resilience](#2.3) — Candidate selection, quota/rate-limit handling, affinity, rest/backoff, fallback chains and tests.
- [Claude Subscription Bridge](#2.4) — Serving Claude Pro/Max subscriptions via the gateway, Claude Code subprocess, MCP bridge, warmup, workdirs, claude_cloak.
- [Codex Backend & ChatGPT Bridge](#2.5) — /backend-api/codex handler, codexcat models.json, codex request signing/normalization, compaction, sealed subagent tasks, luna reserve.
- [Vendor-Native Backends](#2.6) — cursor.go, devin.go, kiro.go, qoder.go, zed.go, commandcode.go, codeassist/antigravity, bedrock, desktop.go — vendor-specific wire shims.
- [Media, Search & Extras](#2.7) — Image generation/edits (draw.go, imagemcp), video, embeddings, web search API, title links, image input handling.
- [LAN Sharing & Gateway Keys](#2.8) — lan.go, access control, caller/gateway keys with per-key quotas and model restrictions, web_cli sharing, daemon/service mode.

---

### Diagram: Gateway Architecture to Code Entities (Natural Language to Code Space)

```mermaid
graph TD
    Client["ClientAgentRequest"] -->|HTTP /v1/...| Handler["gateway.Server.Handler() internal/gateway/gateway.go"]
    Handler -->|Chat Completions| ChatRoute["gateway.Server.handle() internal/gateway/gateway.go"]
    Handler -->|Anthropic Messages| AnthropicRoute["gateway.Server.handle() internal/gateway/gateway.go"]
    Handler -->|Gemini GenerateContent| GeminiRoute["gateway.Server.gemini() internal/gateway/gateway.go"]
    Handler -->|Token Count| CountRoute["gateway.Server.countTokens() internal/gateway/gateway.go"]
    Handler -->|MCP Bridge| McpRoute["gateway.subscription.mcpCall() internal/gateway/gateway.go"]
    
    ChatRoute --> Telemetry["gateway.Server.record() internal/gateway/gateway.go"]
    AnthropicRoute --> Telemetry
    GeminiRoute --> Telemetry
```
Sources: [internal/gateway/gateway.go:1-182]()

---

## High-Level Architecture

The gateway is encapsulated by the `Server` struct [internal/gateway/gateway.go:79-88], which maintains an HTTP client configured with network proxy support, a sliding window of recent telemetry calls, and state caches for fallback and response-only model handling.

### Diagram: Gateway Subsystem Overview

```mermaid
graph TD
    ClientAgent["ClientAgent"] -->|HTTP Loopback| ServerMux["gateway.Server Mux"]
    ServerMux -->|"/v1/chat/completions"| Routing["Request Routing & Lifecycle"]
    ServerMux -->|"/v1/messages"| Translation["Protocol Translation"]
    ServerMux -->|"/v1beta/models"| Resilience["Fallback & Resilience"]
    Routing --> ClaudeBridge["Claude Subscription Bridge"]
```
Sources: [internal/gateway/gateway.go:27-100](), [docs/subsystems/gateway-routing.md:1-15]()

---

## 2.1 Request Routing & Lifecycle

The gateway exposes standard AI provider routes (`/v1/chat/completions`, `/v1/messages`, `/v1beta/models`) via an `http.ServeMux` [docs/subsystems/gateway-routing.md:3-6]. Incoming requests are parsed, mapped to internal Intermediate Representations (IR), routed to the appropriate provider based on model catalog resolution, and recorded into a circular ring buffer of `Route` objects for inspection by the desktop GUI and CLI [docs/subsystems/gateway-routing.md:14-26].

For detailed information on the `Server` struct, endpoint bindings, passthrough vs translation logic, call telemetry, token counting, and limits, see [Request Routing & Lifecycle](#2.1).

Sources: [internal/gateway/gateway.go:1-180](), [docs/subsystems/gateway-routing.md:14-26]()

---

## 2.2 Protocol Translation

Because different agents speak different native protocols (OpenAI Chat Completions, Anthropic Messages API, Gemini generateContent), the gateway converts incoming requests into a unified internal representation (`ir.go`) and translates them outward to whichever protocol the destination provider expects. This handles streaming via Server-Sent Events (`sse.go`), format sniffing (`sniff.go`), and schema conversion (`chat.go`, `responses.go`, `anthropic.go`, `gemini.go`, `chattidy`, `textcalls`) [docs/subsystems/gateway-routing.md:6-8].

For detailed information on schema translation, intermediate representations, and streaming protocol adapters, see [Protocol Translation](#2.2).

Sources: [docs/subsystems/gateway-routing.md:6-8]()

---

## 2.3 Fallback & Resilience

When a provider returns a rate limit, quota exhaustion, or server error, the gateway automatically intercepts the failure, evaluates candidate provider chains (`candidate`), and retries the request transparently using fallback credentials or alternate providers [internal/gateway/fallback.go:3-14]. It manages candidate selection, quota handling, affinity rules, rest/backoff intervals (`fallbackCooldown`), and fallback testing [docs/subsystems/gateway-routing.md:7-8].

For detailed information on candidate selection, rate-limit triggers, affinity, and fallback chains, see [Fallback & Resilience](#2.3).

Sources: [internal/gateway/fallback.go:3-36](), [docs/subsystems/gateway-routing.md:7-8]()

---

## 2.4 Claude Subscription Bridge

The gateway includes specialized bridging logic to serve Claude Pro/Max subscription sessions, manage the Claude Code subprocess, facilitate MCP bridge integration, handle warmup routines, working directories, and request cloaking (`claude_cloak`) directly through the local proxy layer [internal/gateway/gateway.go:86-101].

For detailed information on proxying subscription sessions, MCP bridging, and request cloaking, see [Claude Subscription Bridge](#2.4).

Sources: [internal/gateway/gateway.go:80-110]()

---

## 2.5 Codex Backend & ChatGPT Bridge

The gateway supports a specialized `/backend-api/codex` handler (`CodexPath`) along with `codexcat` model mapping, codex request signing and normalization, compaction tasks (`codexCompactPrompt`), sealed subagent task management, and luna reserve handling for ChatGPT backend integration [internal/gateway/codex_backend.go:28-60].

For detailed information on the Codex backend handler and ChatGPT integration, see [Codex Backend & ChatGPT Bridge](#2.5).

Sources: [internal/gateway/codex_backend.go:28-60]()

---

## 2.6 Vendor-Native Backends

Magpie hosts vendor-specific wire shims (`cursor.go`, `devin.go`, `kiro.go`, `qoder.go`, `zed.go`, `commandcode.go`, `codeassist/antigravity`, `bedrock`, `desktop.go`) to normalize disparate vendor proprietary APIs into standard gateway routing channels [docs/subsystems/gateway-routing.md:19].

### Diagram: Vendor-Native Wire Shims to Code Entities (Natural Language to Code Space)

```mermaid
graph TD
    CursorReq["CursorAgentRequest"] --> CursorShim["gateway.cursorShim internal/gateway/cursor.go"]
    DevinReq["DevinAgentRequest"] --> DevinShim["gateway.devinShim internal/gateway/devin.go"]
    KiroReq["KiroAgentRequest"] --> KiroShim["gateway.kiroShim internal/gateway/kiro.go"]
    ZedReq["ZedEditorRequest"] --> ZedShim["gateway.zedShim internal/gateway/zed.go"]
    
    CursorShim --> CoreGateway["gateway.Server.serve() internal/gateway/gateway.go"]
    DevinShim --> CoreGateway
    KiroShim --> CoreGateway
    ZedShim --> CoreGateway
```
Sources: [docs/subsystems/gateway-routing.md:1-31]()

For detailed information on vendor wire shims and adapters, see [Vendor-Native Backends](#2.6).

Sources: [docs/subsystems/gateway-routing.md:1-31]()

---

## 2.7 Media, Search & Extras

Beyond standard chat completions, the gateway processes image generation and edits (`draw.go`, `imagemcp`), video processing, embeddings generation, web search APIs (`AlphaSearchPath`), title links, and multi-modal image input handling [internal/gateway/codex_backend.go:80-84].

For detailed information on media handling, embeddings, and web search integration, see [Media, Search & Extras](#2.7).

Sources: [internal/gateway/codex_backend.go:80-84]()

---

## 2.8 LAN Sharing & Gateway Keys

The gateway supports local area network sharing (`lan.go`), access control, and named caller/gateway keys (`callerKey`) with per-key quotas, model restrictions, and `web_cli` sharing capabilities [docs/subsystems/gateway-routing.md:18].

For detailed information on LAN sharing, access control, and gateway keys with quotas, see [LAN Sharing & Gateway Keys](#2.8).

Sources: [docs/subsystems/gateway-routing.md:1-31]()

---

