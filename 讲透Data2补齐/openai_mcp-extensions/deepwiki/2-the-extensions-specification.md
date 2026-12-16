<!-- source: DeepWiki mcp.deepwiki.com · repo openai/mcp-extensions · page 2 The Extensions Specification · fetched 2026-11-22 -->

# The Extensions Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/spec.md](docs/spec.md)

</details>



The Extensions Specification defines the set of extensions built atop the foundational Model Context Protocol (MCP) and MCP Apps specifications. These extensions enable deeper integration with ChatGPT platforms, including ChatGPT Work, Desktop, and mobile clients, allowing developers to create richer, more interactive plugins and features that extend beyond baseline MCP capabilities.

This specification is captured primarily in the repository’s `docs/spec.md` file and details how extensions leverage `_meta` namespaces within MCP data structures to layer new functionality [docs/spec.md:1-9](). Most developers engage with these extensions through the provided TypeScript and Python SDKs, which encapsulate and simplify adherence to the specification.

Sources: `docs/spec.md:1-9`()

## Platform Support

Web refers to the Work browser, excluding classic ChatGPT. Platform support varies by client environment and feature family, as outlined below from `docs/spec.md`:

| Feature | Desktop | Web | iOS | Android |
| --- | --- | --- | --- | --- |
| Global entrypoint | Supported | Supported | Supported | Supported |
| Deep links | Supported | Supported | Supported | Not supported |
| Thread entrypoint | Supported | Supported | Supported | Supported |
| File entrypoint | Supported | Not supported | Not supported | Not supported |
| Resource display modes | Supported | Supported | Supported | Supported |
| Plugin onboarding | Supported | Supported | Supported | Supported |
| Structured settings | Supported | Supported | Supported | Supported |
| Extended model context | Supported | Supported | Supported | Supported |
| WebMCP | Supported | Not supported | Not supported | Not supported |
| Composer at-mentions | Supported | Supported | Not supported | Not supported |
| Extended message sending | Supported | Supported | Supported | Supported |
| Extended forms | Supported | Supported | Not supported | Not supported |
| File resources | Supported | Not supported | Not supported | Not supported |
| File opening | Supported | Not supported | Not supported | Not supported |

Sources: `docs/spec.md:10-30`()

---

## Core Extension Feature Families

The extensions specification encompasses several functional areas. As a parent documentation page, this section provides a high-level overview. For detailed implementation guides and specifications, refer to the dedicated child pages below.

### 2.1 App Entrypoints & Display Modes

MCP Apps can be opened directly via static entrypoints rather than relying solely on model calls. Servers register entrypoints such as global sidebar apps, conversation thread tabs, or file extension handlers using `_meta["openai/ui"]["entrypoints"]`. Titles, custom icons, deep links, and plugin onboarding flows integrate these apps into the host navigation.

For detailed descriptions of entrypoints, icon priority resolution, display modes, deep links, and the platform support matrix, see [App Entrypoints & Display Modes](#2.1).

Sources: `docs/spec.md:40-131`()

### 2.2 Resources, Mentions & Model Context

This domain covers how MCP extensions support rich resource interactions, including composer at-mentions, resource search and display modes, filesystem access, local file opening requests, and dynamic updates to the AI model context (`ui/update-model-context`) with thumbnails and named context groups.

For comprehensive protocol and integration details, see [Resources, Mentions & Model Context](#2.2).

Sources: `docs/spec.md:10-30`()

### 2.3 Forms & Elicitation

OpenAI’s form elicitation protocol defines a standardized schema and messaging framework to collect structured multi-round-trip user inputs. It includes advanced input types, resource pickers, thumbnail selections (`x-openai-thumbnail`), and suggested values to streamline data collection.

For schema specifications and elicitation flows, see [Forms & Elicitation](#2.3).

Sources: `CHANGELOG.md:13-13`, `CHANGELOG.md:27-27`()

### 2.4 Structured Settings

Structured settings allow plugins to expose user-configurable settings via structured schemas defined in `openai/settings`. This replaces legacy setting entrypoints with robust data validation and declarative UI layout hints.

For details on the settings schema and layout options, see [Structured Settings](#2.4).

Sources: `CHANGELOG.md:36-36`()

### 2.5 Implementation Patterns & Best Practices

Guidance from `docs/patterns.md` covers architectural patterns such as explicit vs. background context management, WebMCP app tools, client-side caching (stale-while-revalidate), host styling alignment, safe-area insets, and version gating for robust extension deployment.

For architectural patterns and best practices, see [Implementation Patterns & Best Practices](#2.5).

Sources: `docs/spec.md:1-9`()

---

# Bridging Natural Language Descriptions to Code Entities

The following diagrams map abstract user-facing extension behaviors and metadata namespaces to concrete code entities within the repository.

### Diagram 1: From User Actions to Server Code Entities

```mermaid
graph TD
  User["UserAction"]
  UI["ChatGPTHostUI"]
  SDKApp["AppSdkTransport\n(typescript/src/app)"]
  SDKServer["ServerSdkRouter\n(typescript/src/server)"]
  MCPServer["McpServerLogic\n(plugins/bits-and-bolts/src/server)"]
  ExtensionsTs["ExtensionsHandler\n(typescript/src/server/extensions.ts)"]
  MentionsTs["MentionsHandler\n(typescript/src/server/mentions.ts)"]
  ResourcesTs["ResourcesHandler\n(typescript/src/server/resources.ts)"]

  User -->|Trigger| UI
  UI -->|RpcMessage| SDKApp
  SDKApp -->|HttpTransport| SDKServer
  SDKServer --> MCPServer
  SDKServer --> ExtensionsTs
  SDKServer --> MentionsTs
  SDKServer --> ResourcesTs
```

This diagram illustrates how user-driven events in the host UI flow through app-side transports to server-side router helpers and specific extension modules.

Sources: `docs/spec.md:31-65`(), `typescript/src/server/extensions.ts:1-50`(), `typescript/src/server/mentions.ts:1-50`(), `typescript/src/server/resources.ts:1-50`()

### Diagram 2: Metadata Namespaces to Feature Code Mapping

```mermaid
graph LR
  MetaRoot["_metaNamespace"]
  UIExt["openai/ui"]
  ResExt["openai/resources"]
  FormsExt["openai/elicitation"]
  SettingsExt["openai/settings"]

  UIExt --> EntryPoints["EntrypointMeta\n(Global, Thread, File)"]
  ResExt --> Mentions["MentionsAndFiles\n(Search & Thumbnails)"]
  FormsExt --> Forms["FormProtocol\n(Schemas & Pickers)"]
  SettingsExt --> Settings["StructuredSettings\n(Schemas & Layouts)"]

  EntryPoints --> HostRuntime["ChatGPTHostRuntime"]
  Mentions --> HostRuntime
  Forms --> HostRuntime
  Settings --> HostRuntime
```

This figure maps core `_meta` namespaces in MCP extensions to their respective functional module definitions and how they are parsed by the host runtime.

Sources: `docs/spec.md:31-65`(), `CHANGELOG.md:1-37`()

---

# References

- `docs/spec.md` — Full specification overview and platform support matrix.
- `CHANGELOG.md` — Recent protocol changes and deprecations.
- `typescript/src/server/` — Server-side TypeScript SDK extension modules.
- `plugins/bits-and-bolts/src/server` — Example reference plugin server implementation.

Sources: `docs/spec.md:1-40`(), `CHANGELOG.md:1-37`()

---

