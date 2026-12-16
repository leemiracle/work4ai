<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 6 MITM Proxy System · fetched 2026-11-22 -->

# MITM Proxy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/cli/menus/providers.js](cli/src/cli/menus/providers.js)
- [src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js](src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js)
- [src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js](src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js)
- [src/app/(dashboard)/dashboard/mitm/MitmPageClient.js](src/app/(dashboard)/dashboard/mitm/MitmPageClient.js)
- [src/app/api/cli-tools/antigravity-mitm/route.js](src/app/api/cli-tools/antigravity-mitm/route.js)
- [src/mitm/cert/install.js](src/mitm/cert/install.js)
- [src/mitm/config.js](src/mitm/config.js)
- [src/mitm/dns/dnsConfig.js](src/mitm/dns/dnsConfig.js)
- [src/mitm/manager.js](src/mitm/manager.js)
- [src/mitm/server.js](src/mitm/server.js)
- [src/shared/constants/cliTools.js](src/shared/constants/cliTools.js)

</details>



## Purpose and Scope

The MITM proxy lets supported AI coding tools send traffic through 9Router when they use provider endpoints directly. The dashboard describes the flow as tool request → DNS redirect to `localhost:443` → MITM proxy → 9Router → tool response [src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js:165-171](). The proxy has separate controls for server status, certificate trust, and per-tool DNS status [src/app/api/cli-tools/antigravity-mitm/route.js:67-86]().

This parent page gives an overview of the system and links to its detail pages:

- [MITM Architecture & Use Cases](#6.1) — Design, SNI/ALPN, passthrough, and tool coverage.
- [Certificate Generation & Installation](#6.2) — Root CA, leaf certificates, and OS trust.
- [DNS Configuration](#6.3) — Hosts file entries and DNS cache handling.
- [Intercepted Tool Integration](#6.4) — Tool handlers and model mapping.

Sources: `[src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js:165-171]`, `[src/app/api/cli-tools/antigravity-mitm/route.js:67-86]`

---

## Architecture & Overview

The system separates management from request handling. `manager.js` coordinates the server, certificates, and per-tool DNS operations; `server.js` terminates local TLS, classifies tool traffic, and either intercepts or forwards requests. The server config identifies target hosts and request patterns, while tool handlers are registered for Antigravity, Copilot, Kiro, and Cursor [src/mitm/manager.js:8-16](), [src/mitm/server.js:29-34](), [src/mitm/config.js:16-33]().

### System Overview Diagram

```mermaid
graph TB
    Dashboard["MitmPageClient"]
    ServerCard["MitmServerCard"]
    ToolCard["MitmToolCard"]
    Route["/api/cli-tools/antigravity-mitm"]
    Manager["src/mitm/manager.js"]
    DNS["src/mitm/dns/dnsConfig.js"]
    Cert["src/mitm/cert/generate.js"]
    Install["src/mitm/cert/install.js"]
    Proxy["src/mitm/server.js"]
    Config["src/mitm/config.js"]
    Handlers["handlers/antigravity.js copilot.js kiro.js cursor.js"]
    Router["9Router API"]

    Dashboard --> ServerCard
    Dashboard --> ToolCard
    ServerCard --> Route
    ToolCard --> Route
    Route --> Manager
    Manager --> DNS
    Manager --> Cert
    Manager --> Install
    Manager --> Proxy
    Proxy --> Config
    Proxy --> Handlers
    Handlers --> Router
```

Sources: `[src/app/(dashboard)/dashboard/mitm/MitmPageClient.js:4-16]`, `[src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js:8-12]`, `[src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js:8-14]`, `[src/app/api/cli-tools/antigravity-mitm/route.js:1-17]`, `[src/mitm/manager.js:8-16]`, `[src/mitm/server.js:10-14,29-34]`

### Request Path: Tool Names to Code Entities

The tool identifiers connect UI configuration to request classification and handling. `MITM_TOOLS` declares Antigravity and Kiro as MITM-configured tools; `config.js` defines targets and request patterns, and `server.js` registers the handler modules [src/shared/constants/cliTools.js:1-46](), [src/mitm/config.js:16-33](), [src/mitm/server.js:29-34]().

```mermaid
flowchart LR
    Antigravity["Antigravity"]
    Copilot["GitHub Copilot"]
    Kiro["Kiro"]
    Cursor["Cursor"]
    ToolConfig["MITM_TOOLS"]
    Targets["TARGET_HOSTS"]
    Patterns["URL_PATTERNS"]
    Classifier["getToolForHost isChatRequest"]
    HandlerMap["handlers"]
    AGHandler["handlers/antigravity"]
    CopilotHandler["handlers/copilot"]
    KiroHandler["handlers/kiro"]
    CursorHandler["handlers/cursor"]

    Antigravity --> ToolConfig
    Kiro --> ToolConfig
    Antigravity --> Targets
    Copilot --> Targets
    Kiro --> Targets
    Cursor --> Targets
    Targets --> Classifier
    Patterns --> Classifier
    Classifier --> HandlerMap
    HandlerMap --> AGHandler
    HandlerMap --> CopilotHandler
    HandlerMap --> KiroHandler
    HandlerMap --> CursorHandler
```

Sources: `[src/shared/constants/cliTools.js:1-46]`, `[src/mitm/config.js:16-49,140-142]`, `[src/mitm/server.js:29-34]`

For design choices, routing modes, and tool-specific use cases, see [MITM Architecture & Use Cases](#6.1).

---

## Certificate Generation & Installation

When `server.js` starts, it checks for `rootCA.key` and `rootCA.crt` in `MITM_DIR`; if either is missing, it calls `generateCert()`. Its SNI callback obtains a domain certificate through `getCertForDomain()` and caches the resulting TLS context [src/mitm/server.js:11-13,36-71](). The installer supports platform-specific trust-store operations for Windows, macOS, and Linux [src/mitm/cert/install.js:8-18,83-104]().

For root CA generation, leaf certificate behavior, and trust-store details, see [Certificate Generation & Installation](#6.2).

Sources: `[src/mitm/server.js:11-13,36-71]`, `[src/mitm/cert/install.js:8-18,83-104]`

---

## DNS Configuration

`dnsConfig.js` imports `TOOL_HOSTS` and provides per-tool operations to add or remove entries in the system hosts file. It also includes platform-specific DNS cache flushing and checks whether entries are active [src/mitm/dns/dnsConfig.js:6-7,34-38,93-111,113-180,182-198]().

The API route exposes `PATCH` actions for enabling or disabling DNS for a tool, while `MitmToolCard` presents per-tool status and controls [src/app/api/cli-tools/antigravity-mitm/route.js:162-197](), [src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js:87-122](). For host mappings, file modification, and cache flushing details, see [DNS Configuration](#6.3).

Sources: `[src/mitm/dns/dnsConfig.js:6-7,34-38,93-111,113-180,182-198]`, `[src/app/api/cli-tools/antigravity-mitm/route.js:162-197]`, `[src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js:87-122]`

---

## Intercepted Tool Integration

The server registers handlers for Antigravity, Copilot, Kiro, and Cursor. `config.js` defines host targets and request patterns used to identify tool traffic; `isChatRequest()` also recognizes Kiro requests through the `x-amz-target` header [src/mitm/server.js:29-34](), [src/mitm/config.js:16-49]().

The model mapping path reads aliases with `getMitmAlias()` and applies synonym, prefix, and pattern matching before a mapped model is selected [src/mitm/server.js:99-117](). Tool-specific handler behavior and configuration are covered in [Intercepted Tool Integration](#6.4).

Sources: `[src/mitm/server.js:29-34,99-117]`, `[src/mitm/config.js:16-49]`

---

