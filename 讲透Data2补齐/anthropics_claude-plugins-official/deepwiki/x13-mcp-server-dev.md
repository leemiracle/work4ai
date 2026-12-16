<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page mcp-server-dev · fetched 2026-11-22 -->

# mcp-server-dev

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mcp-server-dev/.claude-plugin/plugin.json](plugins/mcp-server-dev/.claude-plugin/plugin.json)
- [plugins/mcp-server-dev/LICENSE](plugins/mcp-server-dev/LICENSE)
- [plugins/mcp-server-dev/README.md](plugins/mcp-server-dev/README.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md](plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/references/abuse-protection.md](plugins/mcp-server-dev/skills/build-mcp-app/references/abuse-protection.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md](plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/references/directory-checklist.md](plugins/mcp-server-dev/skills/build-mcp-app/references/directory-checklist.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md](plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/references/payload-budgeting.md](plugins/mcp-server-dev/skills/build-mcp-app/references/payload-budgeting.md)
- [plugins/mcp-server-dev/skills/build-mcp-app/references/widget-templates.md](plugins/mcp-server-dev/skills/build-mcp-app/references/widget-templates.md)
- [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md](plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md)
- [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md](plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md)
- [plugins/mcp-server-dev/skills/build-mcp-server/references/deploy-cloudflare-workers.md](plugins/mcp-server-dev/skills/build-mcp-server/references/deploy-cloudflare-workers.md)
- [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md](plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md)
- [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md](plugins/mcp-server-dev/skills/build-mcpb/SKILL.md)

</details>



## Purpose and scope

The `mcp-server-dev` plugin provides three skills for designing and building MCP servers: `build-mcp-server` guides use-case discovery and architecture selection; `build-mcp-app` adds interactive UI widgets; and `build-mcpb` packages local stdio servers with their runtime. Together, they cover deployment models, tool design, authentication considerations, MCP apps, and local packaging. [plugins/mcp-server-dev/README.md:1-24]()

Sources: [plugins/mcp-server-dev/README.md:1-24]()

## Overview of Skills

The three skills form a build path: start with `build-mcp-server` to select an architecture, then use `build-mcp-app` or `build-mcpb` when the requirements call for an interactive UI or a packaged local server. The skills also provide references for authentication, tool descriptions, widget templates, manifests, and local security. [plugins/mcp-server-dev/README.md:7-24]()

| Skill | Purpose | Main implementation concepts |
|---|---|---|
| `build-mcp-server` | Entry point for discovery, deployment selection, tool-design pattern selection, and routing to specialized skills. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:7-13]() | Discovery questions, remote HTTP, MCPB, local stdio, elicitation, tool patterns. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:17-52]() |
| `build-mcp-app` | Adds interactive UI resources to an MCP server; the widget renders inline in a host iframe. [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:7-13]() | `registerAppTool`, `registerAppResource`, `App`, `ontoolresult`. [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-143]() |
| `build-mcpb` | Packages a local stdio server and runtime as an installable MCPB bundle. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:7-13]() | `manifest.json`, `server.mcp_config`, `user_config`, stdio launch. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:17-29] |

Sources: [plugins/mcp-server-dev/README.md:7-24](), [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:7-13](), [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:7-13](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:7-29]()

## Deployment Model Selection

`build-mcp-server` treats discovery as the first step: it asks what the server connects to, who will use it, how many actions it exposes, whether tools need user input or rich display, and what authentication the upstream service requires. It recommends a deployment model before scaffolding, because choosing the wrong shape can force later rewrites. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:9-13](), [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:17-52]()

| Requirement | Suggested direction |
|---|---|
| Cloud API, SaaS, REST, or GraphQL | Remote streamable-HTTP server; this is the default recommendation for cloud APIs. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:21-28](), [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:60-73]() |
| Local files, desktop apps, localhost services, or OS access | MCPB when the server must run on the user’s machine; local stdio is suitable for prototyping. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:21-34](), [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:93-105]() |
| In-chat rich or visual UI | MCP app widgets, with a remote server or an MCPB bundle if the UI must control a local application. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:43-47](), [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:83-91]() |
| Simple confirmation, enum choice, or short form | Elicitation, subject to client capability checks and a fallback. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:43-47](), [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:75-81]() |
| Personal tool or prototype | Local stdio via `npx` or `uvx`; the skill cautions against treating it as the default distribution path. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:101-105]() |

### Natural Language to Code Entity Mapping: Deployment Models

The discovery questions map user requirements to the plugin’s named skill paths and implementation entities: `build-mcp-server` selects a direction; MCP apps use `registerAppTool`; MCPB uses `manifest.json` and a stdio launch configuration. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:17-52](), [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-137](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:17-29]()

**Diagram: From discovery questions to implementation entities**

```mermaid
flowchart TD
    intent["User asks to build an MCP"] --> entry["build-mcp-server"]
    entry --> connect["What does it connect to?"]
    connect -->| "Cloud API" | remote["Remote streamable-HTTP"]
    connect -->| "Local files or OS" | mcpb["build-mcpb"]
    entry --> ui["Need rich or visual UI?"]
    ui -->| "Yes" | app["build-mcp-app"]
    remote --> scaffold["remote-http-scaffold.md"]
    mcpb --> manifest["manifest.json"]
    manifest --> launch["server.mcp_config.command"]
    app --> tool["registerAppTool"]
    app --> resource["registerAppResource"]
    tool --> uri["_meta.ui.resourceUri"]
    resource --> mime["RESOURCE_MIME_TYPE"]
```

Sources: [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:17-105](), [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-137](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:17-29]()

## Tool Design Patterns

The tool-design reference treats names, descriptions, schemas, and return values as part of the model-facing interface: tool schemas enter Claude’s context, so vague descriptions and loose parameter constraints can lead to incorrect calls. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:1-4]()

### Selecting a pattern

Use one tool per action for a small surface (roughly fewer than 15 operations). For dozens to hundreds of actions, the entry skill recommends a search-and-execute pattern. The reference characterizes tool counts of 1–15 as a good fit for dedicated tools, 15–30 as workable but worth auditing for duplicates, and 30+ as a point to consider search plus execute. [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:109-126](), [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:94-102]()

### Descriptions, schemas, and results

- **Descriptions:** State what the tool does, what it returns, and what it does not do. For similar tools, clarify when to use the sibling tool instead. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:17-48]()
- **Parameters:** Prefer constrained schemas over unconstrained strings and numbers, and describe each parameter so Claude can interpret its purpose and defaults. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:52-73]()
- **Return values:** Return parseable JSON for structured data, useful identifiers after mutations, and clear truncation notices for oversized results; avoid raw HTML, excessively large payloads, and uninformative success strings. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:77-90]()
- **Errors:** Return MCP tool errors with recovery guidance rather than allowing an exception to crash the transport. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:106-122]()
- **Structured output:** Use `outputSchema` and `structuredContent` where appropriate, with a text fallback for hosts that do not consume structured content. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:155-173]()

### Annotations and directory review

The tool-design reference describes `readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint` as host-facing hints. For Anthropic Directory submission, it specifies `readOnlyHint`, `destructiveHint`, and `title` on every tool; separate read and write operations; tool names no longer than 64 characters; and descriptions that do not instruct Claude how to behave. [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:5-13](), [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:126-152]()

Sources: [plugins/mcp-server-dev/skills/build-mcp-server/SKILL.md:109-126](), [plugins/mcp-server-dev/skills/build-mcp-server/references/tool-design.md:1-173]()

## Authentication (OAuth 2.0)

Authentication requirements can affect deployment choice: OAuth redirects, token storage, and refresh are easier to handle with a hosted endpoint, so the auth reference recommends remote HTTP when OAuth is required. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:1-3](), [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:71-79]()

### Supported authentication choices

Claude’s supported authentication types listed by the reference are `oauth_dcr`, `oauth_cimd`, `oauth_anthropic_creds`, `custom_connection`, and `none`. It identifies user-pasted `static_bearer` tokens and pure machine-to-machine `client_credentials` without user consent as unsupported. The callback URL shown is `https://claude.ai/api/mcp/auth_callback`. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:5-19]()

| Situation | Approach |
|---|---|
| No auth or a static upstream API key | Read the key from an environment variable; this can be used with local stdio, MCPB, or remote servers. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:23-34]() |
| OAuth, preferred metadata approach | CIMD: the host uses an HTTPS metadata URL as its `client_id`; the authorization server fetches and validates the client metadata. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:36-48]() |
| OAuth, compatibility fallback | DCR: the host registers at the server’s `registration_endpoint` and receives a client ID before the authorization-code flow. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:55-61]() |

### CIMD and DCR responsibilities

For CIMD, the server responsibilities include serving OAuth Authorization Server Metadata at `/.well-known/oauth-authorization-server`, advertising `client_id_metadata_document_supported: true`, serving protected-resource metadata, validating client metadata during authorization, and validating bearer tokens on `/mcp` requests. DCR follows the same general OAuth responsibilities but adds a registration endpoint and stored client records. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:36-60]()

**Diagram: OAuth client discovery and protected MCP requests**

```mermaid
sequenceDiagram
    participant Host as "MCP host"
    participant Server as "Your MCP server"
    participant AS as "Upstream authorization server"
    Host->>Server: "Discover OAuth metadata"
    Server-->>Host: "CIMD support or registration_endpoint"
    alt "CIMD"
        Host->>AS: "Authorize with client_id metadata URL"
        AS->>AS: "Fetch and validate client metadata"
    else "DCR"
        Host->>Server: "POST client metadata to registration_endpoint"
        Server-->>Host: "client_id"
        Host->>AS: "Authorize-code flow"
    end
    AS-->>Host: "User-consent-gated authorization"
    Host->>Server: "Bearer token on /mcp request"
    Server->>Server: "Validate token and RFC 8707 audience"
```

Sources: [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:36-61](), [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:93-108]()

### Token handling and SDK helpers

The server must validate token audience, not only token validity; the reference states that token passthrough to an upstream service is explicitly forbidden. It recommends storing remote stateful tokens against an MCP session ID and storing local tokens in an OS keychain rather than plaintext on disk. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:83-97]()

The SDK auth helpers listed are `mcpAuthRouter()` for an Express OAuth authorization-server surface, `bearerAuth` middleware for bearer-token validation, and `proxyProvider` for forwarding authentication to an upstream identity provider. [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:101-108]()

Sources: [plugins/mcp-server-dev/skills/build-mcp-server/references/auth.md:1-108]()

## MCP Apps (Interactive UI)

An MCP app remains an MCP server: its UI layer is additive, using tools, resources, and the same wire protocol. The host fetches a UI resource and renders it in an iframe; tool results provide data to the widget rather than returning the HTML as the tool result. [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:7-13](), [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:63-99]()

### When to use a widget

The skill recommends adding a widget when a tool needs structured input that Claude cannot reliably infer, a user must choose from a large or difficult-to-rank list, an action needs explicit confirmation, output is visual or spatial, or the user needs to monitor a long-running job. It recommends plain text or JSON when these needs do not apply. [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:29-41]()

Before building a widget, check whether elicitation is sufficient: the skill describes elicitation as a fit for yes/no confirmation, short enums, and flat forms, while widgets are appropriate for searchable lists, previews, charts, maps, diffs, and live progress. [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:45-59]()

### Registration and data flow

A widget-enabled tool and its UI resource are registered separately. The tool declares `_meta.ui.resourceUri` and returns ordinary text or JSON; the resource returns HTML using `RESOURCE_MIME_TYPE`, whose value is `"text/html;profile=mcp-app"`. The host uses the resource URI to retrieve and render the widget and passes the tool result to it through `ontoolresult`. [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-137]()

**Diagram: Natural-language widget request mapped to app entities**

```mermaid
flowchart LR
    request["User requests an interactive picker"] --> skill["build-mcp-app"]
    skill --> server["McpServer"]
    server --> registration["registerAppTool"]
    registration --> metadata["_meta.ui.resourceUri"]
    metadata --> uri["ui://widgets/contact-picker.html"]
    server --> resource["registerAppResource"]
    resource --> mime["RESOURCE_MIME_TYPE"]
    host["Claude host"] --> call["tools/call"]
    call --> handler["Tool handler returns JSON"]
    host --> read["resources/read"]
    read --> html["HTML resource"]
    html --> iframe["Widget iframe"]
    handler --> result["ontoolresult"]
    result --> app["App"]
```

Sources: [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-143](), [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:100-125]()

### Widget runtime and messaging

The browser-side `App` class provides a persistent bidirectional connection between the widget and host. The messaging reference describes `app.sendMessage({ role, content })` for adding a visible conversation message, `app.updateModelContext({ content })` for silent context updates, and `app.callServerTool({ name, arguments })` for widget-initiated server-tool calls that bypass Claude. [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:1-3](), [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:19-55]()

The host sends tool data through `app.ontoolresult`; the widget should set this handler before `await app.connect()` because the result may arrive soon after connection. The widget can also receive tool arguments, partial input, cancellation events, and host-context updates. [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:100-125]()

For long-running operations, the server can read a `progressToken` from request metadata and send `notifications/progress` with `extra.sendNotification`. [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:149-170]()

**Diagram: Widget, host, and server message flow**

```mermaid
sequenceDiagram
    participant Host as "Claude host"
    participant Server as "McpServer"
    participant Widget as "App in iframe"
    Host->>Server: "tools/call"
    Server-->>Host: "Tool result"
    Host->>Server: "resources/read for ui:// resource"
    Server-->>Host: "HTML with RESOURCE_MIME_TYPE"
    Host->>Widget: "Mount iframe and deliver ontoolresult"
    Widget->>Host: "app.sendMessage or app.updateModelContext"
    Widget->>Host: "app.callServerTool"
    Host->>Server: "Call helper tool"
    Server-->>Host: "Tool result"
    Server-->>Host: "notifications/progress"
    Host-->>Widget: "Host-mediated updates"
```

Sources: [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-137](), [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:19-55](), [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:100-170]()

### Host context and iframe constraints

Widgets can read host context after connecting and subscribe to `onhostcontextchanged`. The documented fields include theme, host style variables, display mode, container dimensions, touch capability, and safe-area insets. `autoResize: true` uses a `ResizeObserver` to notify the host when widget height changes. [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:5-15](), [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:123-145]()

The sandbox reference documents common constraints and remedies: inline the `ext-apps/app-with-deps` bundle because iframe CSP can block CDN imports; use `app.openLink({ url })` for outbound navigation; and account for host caching when testing resource changes. It also notes that iframe errors may appear in the iframe’s own developer console rather than the host’s main console. [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md:1-20](), [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md:24-66](), [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md:159-164]()

### Payload budgeting and directory readiness

The payload reference reports that hosts may truncate large tool-result text, which can replace JSON with a file-pointer string and cause parsing failures in `ontoolresult`. It recommends keeping payloads around 130 KB, pruning unused columns before truncating rows, and using a separate helper tool via `callServerTool` for heavy assets. [plugins/mcp-server-dev/skills/build-mcp-app/references/payload-budgeting.md:1-8](), [plugins/mcp-server-dev/skills/build-mcp-app/references/payload-budgeting.md:18-54]()

The directory checklist requires OAuth or `none` authentication for listing; tool annotations and names within its stated limits; widget layout and accessibility considerations; host-compatible theming; `app.openLink` for external links; app-only visibility for widget helper tools; and 3–5 PNG screenshots. [plugins/mcp-server-dev/skills/build-mcp-app/references/directory-checklist.md:1-18]()

Sources: [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:7-13](), [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:29-59](), [plugins/mcp-server-dev/skills/build-mcp-app/SKILL.md:92-143](), [plugins/mcp-server-dev/skills/build-mcp-app/references/apps-sdk-messages.md:1-170](), [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md:1-20](), [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md:24-66](), [plugins/mcp-server-dev/skills/build-mcp-app/references/iframe-sandbox.md:159-164](), [plugins/mcp-server-dev/skills/build-mcp-app/references/payload-budgeting.md:1-54](), [plugins/mcp-server-dev/skills/build-mcp-app/references/directory-checklist.md:1-18]()

## MCPB Bundling

MCPB packages a local MCP server together with its runtime so users can install one file without separately installing Node, Python, or a toolchain. The skill positions it for servers that must access local files, desktop applications, localhost services, or OS-level APIs, and identifies remote servers as the preferred directory-distribution path. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:7-13]()

### Bundle structure and manifest

An MCPB is a ZIP archive containing `manifest.json`, server code and dependencies, and optionally an icon. The host reads the manifest, launches `server.mcp_config.command` as a stdio MCP server, and pipes messages; the server tool logic remains ordinary stdio MCP code. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:17-29](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:77-79]()

The manifest describes identity, server type and entry point, launch command and arguments, environment variables, user configuration, and compatibility. `${__dirname}` can reference bundle-relative paths; `${user_config.<key>}` substitutes install-time configuration. The skill notes that environment variable names must be set explicitly in `server.mcp_config.env`. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:32-73]()

### Build and security

For Node, the documented build flow bundles code with `esbuild` or includes dependencies, then runs `npx @anthropic-ai/mcpb pack`; the pack command zips the directory and validates the manifest against the schema. For Python, dependencies are vendored into a subdirectory before packing. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:131-151]()

MCPB does not enforce a manifest-level sandbox: the process runs with the user’s privileges. The skill therefore requires tool handlers to validate paths and allowlist process spawns, and suggests checking host support for `roots/list` before hardcoding a configured root. [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:121-127](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:155-161]()

Sources: [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:7-29](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:32-73](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:77-79](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:121-151](), [plugins/mcp-server-dev/skills/build-mcpb/SKILL.md:155-161]()

---

