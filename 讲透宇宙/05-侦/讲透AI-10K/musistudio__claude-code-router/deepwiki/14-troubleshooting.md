<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 14 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides a high-level overview of common issues encountered when using Claude Code Router (CCR) Desktop and general approaches to diagnose and resolve them. With the transition to a desktop application, troubleshooting involves inspecting the Electron main process, local SQLite stores, and the integrated gateway runtime.

For detailed solutions to specific problem categories, see:
- [Agent Not Going Through CCR](#14.1) — Debug bypassed requests: service status, profile application/effect scope, env overrides, wrapper scripts, and verifying via request logs.
- [Provider and Authentication Errors](#14.2) — Troubleshoot 401/403 errors, model not found, connectivity failures, credential saturation, protocol mismatch, and probe diagnostics.
- [Routing and Fusion Issues](#14.3) — Debug wrong model selection, fallback not triggering, subagent routing failures, fusion vision/search errors, and MCP tool timeouts.
- [Bot and IM Delivery Issues](#14.4) — Troubleshoot bot messages not arriving: switch state, forwarding settings, token validity, callback URLs, and QR login expiry.

## Diagnostic Workflow

The following diagram illustrates the high-level diagnostic sequence bridging natural language problem states to specific gateway code entities and subsystems.

```mermaid
graph TB
    Start["IssueDetected"] --> CheckGateway["CheckGatewayService<br/>packages/core/src/server.ts"]
    CheckGateway --> GatewayRunning{"GatewayRunning"}
    GatewayRunning -->|No| CheckAppLogs["InspectAppLogs<br/>main-app.ts"]
    GatewayRunning -->|Yes| CheckLogs["QueryRequestLogStore<br/>packages/core/src/storage/"]
    
    CheckLogs --> RequestFound{"RequestLogged"}
    RequestFound -->|No| CheckConfig["ValidateProfileConfig<br/>packages/core/src/config/"]
    RequestFound -->|Yes| CheckProvider["ExecuteProviderProbe<br/>packages/core/src/providers/"]
    
    CheckConfig --> AgentIssue["Agent Connection Issue<br/>See 14.1"]
    CheckProvider --> ProviderOK{"ProviderResponds"}
    ProviderOK -->|No| ProviderIssue["Provider Error<br/>See 14.2"]
    ProviderOK -->|Yes| RoutingIssue["Routing/Fusion Problem<br/>See 14.3"]
```

**Diagnostic Workflow and Code Entity Mapping**

Sources: [package.json:22-28](), [packages/core/package.json:6-9]()

## Core Diagnostic Entities

Troubleshooting CCR operations relies on understanding how configuration data, runtime services, and request logs interact across storage boundaries.

```mermaid
graph LR
    subgraph "Data Persistence Space"
        ConfigDB[("config.sqlite")]
        LogDB[("request-logs.sqlite")]
        UsageDB[("usage.sqlite")]
    end

    subgraph "Gateway Logic Space"
        GatewayService["GatewayService"]
        RequestLogStore["RequestLogStore"]
        ProfileConfig["ProfileConfig"]
    end

    GatewayService -->|Reads| ConfigDB
    GatewayService -->|Writes| LogDB
    ProfileConfig -->|Applied via| GatewayService
    RequestLogStore -->|Persists| LogDB
```

**Bridge: System Logic to Code Entity Space**

Sources: [package.json:78-87](), [packages/core/package.json:18-25]()

## Observability and Logging

CCR provides built-in observability mechanisms to inspect HTTP flows, token usage, and execution traces.

| Tool | Purpose | Key Code Symbols |
|----------|----------|---------------|
| **Request Logs** | Inspecting HTTP request/response flows. | `RequestLogStore`, `RAW_TRACE_SPOOL_DIR` |
| **Agent Analysis** | Visualizing tool calls and execution steps. | `AgentSession`, `x-codex-session-id` |
| **Usage Stats** | Tracking token consumption and cost. | `UsageStore`, `ProviderAccountMeter` |
| **Server Status** | Monitoring the health of the gateway service. | `GatewayService`, `/health` |

### Enabling Advanced Observability
If the **Agent Analysis** panel is empty, ensure that both **Request Logs** and **Agent Observation** are active in application settings.

Sources: [README.md:110-113](), [package.json:33-77]()

## Common Issues Overview

| Issue Category | Symptoms | Common Causes |
|----------------|----------|---------------|
| **Agent Bypass** | Requests go directly to Anthropic/OpenAI | `ANTHROPIC_BASE_URL` not set, Profile not enabled |
| **Auth Errors** | 401 Unauthorized or 403 Forbidden | Expired keys, incorrect `baseUrl`, credential saturation |
| **Routing Failure** | "Model not found" or wrong model used | Incorrect `RouterRule` order, missing model in catalog |
| **Fusion Failure** | Vision/Search tools not appearing | Fusion profile disabled, MCP timeout, or missing keys |
| **Bot Silence** | Messages not relayed to Slack/WeChat | Bot switch disabled, platform token invalid, callback mismatch |

For detailed diagnostic procedures and fixes, proceed to the child sections:
- [Agent Not Going Through CCR](#14.1)
- [Provider and Authentication Errors](#14.2)
- [Routing and Fusion Issues](#14.3)
- [Bot and IM Delivery Issues](#14.4)

Sources: [README.md:60-73](), [package.json:1-32]()

---

