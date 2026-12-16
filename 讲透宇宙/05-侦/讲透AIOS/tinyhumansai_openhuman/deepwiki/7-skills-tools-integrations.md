<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 7 Skills, Tools & Integrations · fetched 2026-11-16 -->

# Skills, Tools & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/composio/ComposioConnectModal.test.tsx](app/src/components/composio/ComposioConnectModal.test.tsx)
- [app/src/components/composio/ComposioConnectModal.tsx](app/src/components/composio/ComposioConnectModal.tsx)
- [app/src/components/composio/toolkitMeta.test.tsx](app/src/components/composio/toolkitMeta.test.tsx)
- [app/src/components/composio/toolkitMeta.tsx](app/src/components/composio/toolkitMeta.tsx)
- [app/src/components/skills/skillCategories.ts](app/src/components/skills/skillCategories.ts)
- [app/src/components/skills/skillIcons.tsx](app/src/components/skills/skillIcons.tsx)
- [app/src/lib/composio/catalogCache.test.ts](app/src/lib/composio/catalogCache.test.ts)
- [app/src/lib/composio/catalogCache.ts](app/src/lib/composio/catalogCache.ts)
- [app/src/lib/composio/hooks.test.ts](app/src/lib/composio/hooks.test.ts)
- [app/src/lib/composio/hooks.ts](app/src/lib/composio/hooks.ts)
- [app/src/lib/composio/oauthHandoff.test.ts](app/src/lib/composio/oauthHandoff.test.ts)
- [app/src/lib/composio/oauthHandoff.ts](app/src/lib/composio/oauthHandoff.ts)
- [app/src/lib/composio/types.ts](app/src/lib/composio/types.ts)
- [app/src/pages/Skills.tsx](app/src/pages/Skills.tsx)
- [app/src/pages/__tests__/Skills.composio-catalog.test.tsx](app/src/pages/__tests__/Skills.composio-catalog.test.tsx)
- [app/src/pages/__tests__/Skills.third-party-gmail-sync.test.tsx](app/src/pages/__tests__/Skills.third-party-gmail-sync.test.tsx)
- [app/src/pages/__tests__/Skills.third-party-notion-debug-tools.test.tsx](app/src/pages/__tests__/Skills.third-party-notion-debug-tools.test.tsx)
- [crates/openhuman-app/README.md](crates/openhuman-app/README.md)
- [crates/openhuman-core/README.md](crates/openhuman-core/README.md)
- [crates/openhuman-core/src/core/README.md](crates/openhuman-core/src/core/README.md)
- [crates/openhuman-core/src/cron/tools/README.md](crates/openhuman-core/src/cron/tools/README.md)
- [crates/openhuman-core/src/hooks/README.md](crates/openhuman-core/src/hooks/README.md)
- [crates/openhuman-core/src/http_host/README.md](crates/openhuman-core/src/http_host/README.md)
- [crates/openhuman-core/src/inference/provider/README.md](crates/openhuman-core/src/inference/provider/README.md)
- [crates/openhuman-core/src/memory/guard/README.md](crates/openhuman-core/src/memory/guard/README.md)
- [crates/openhuman-core/src/memory/ops/README.md](crates/openhuman-core/src/memory/ops/README.md)
- [crates/openhuman-core/src/security/egress/README.md](crates/openhuman-core/src/security/egress/README.md)
- [crates/openhuman-core/src/skills/README.md](crates/openhuman-core/src/skills/README.md)
- [crates/openhuman-core/src/skills/runtime/README.md](crates/openhuman-core/src/skills/runtime/README.md)
- [crates/openhuman-core/src/skills/webhooks/README.md](crates/openhuman-core/src/skills/webhooks/README.md)
- [crates/openhuman-core/src/threads/goals/README.md](crates/openhuman-core/src/threads/goals/README.md)
- [crates/openhuman-core/src/tools/README.md](crates/openhuman-core/src/tools/README.md)
- [crates/openhuman-core/src/tools/impl/README.md](crates/openhuman-core/src/tools/impl/README.md)

</details>



This page provides a high-level overview of OpenHuman's extensibility layer, which enables the agent to interact with the external world. This layer encompasses built-in tools, sandboxed skill runtimes, third-party integrations via Composio, various messaging channels, and external tool servers through the Model Context Protocol (MCP). Each of these components contributes to OpenHuman's ability to perform diverse tasks and connect with a wide array of services.

The following child pages delve into the technical details of each sub-topic:
- [Tool Registry, Toolpacks & Agent Tool Policy](#7.1)
- [Skills Runtime & Skill Registry](#7.2)
- [Composio Connectors & OAuth Integrations](#7.3)
- [Messaging Channels](#7.4)
- [MCP Client, Server & Registry](#7.5)
- [Web Search & Research Tools](#7.6)

### Architectural Overview

The integration layer is structured around several key components, each handling a specific aspect of external interaction or capability provision.

#### Integration Logic Flow

The following diagram illustrates how an incoming request, whether from a messaging channel or the UI, is processed through the integration layer to execute tools.

**Diagram: Integration Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ChannelProvider"] -->|"Incoming Message"| B["channels::runtime::dispatch"]
        U["WebChatUI"] -->|"Socket.IO"| B
    end

    subgraph "Core Agent Space"
        B --> C["Agent::turn()"]
        C --> D["tools::registry::ToolRegistry"]
        D --> E{"Tool Type?"}
    end

    subgraph "Code Entity Space"
        E -->|"Built-in Tool"| F["tools::impl::*"]
        E -->|"Composio Connector"| G["tinyconnectors::ComposioActionTool"]
        E -->|"Skill (JS/Python)"| H["skills::runtime::SkillRuntime"]
        E -->|"MCP External Tool"| I["tinymcp::McpClient"]
    end

    G -->|"RPC/HTTP"| J["tinyconnectors::ComposioClient"]
    J -->|"Proxy"| K["integrations::client::IntegrationClient"]
    K -->|"Auth Header"| L["Backend API (/agent-integrations/composio/*)"]

    H -->|"Sandboxed Runtime"| M["tinyruntime::*"]
    I -->|"MCP Protocol"| N["External Tool Server"]
```
Sources: [crates/openhuman-core/src/tools/README.md:1-3](), [crates/openhuman-core/src/skills/README.md:1-3](), [app/src/pages/Skills.tsx:4-6](), [crates/openhuman-core/src/skills/runtime/README.md:1-3](), [crates/openhuman-core/src/security/egress/README.md:16-22]()

---

### Tool Registry, Toolpacks & Agent Tool Policy

The core of OpenHuman's extensibility lies in its `Tool` trait, which every agent-callable capability implements [crates/openhuman-core/src/tools/README.md:6-7](). The system maintains a comprehensive tool registry, which can be dynamically extended. Tool registration can be feature-gated, allowing for conditional availability based on configuration. Tools are defined with schemas, enabling the agent to understand their capabilities and usage. The `agent_policy` mechanism [crates/openhuman-core/src/tools/README.md:36-37]() governs tool visibility and execution permissions, ensuring secure and controlled access. Timeouts are enforced for tool execution, and a `tools-generator` script aids in creating new tool definitions.

For details, see [Tool Registry, Toolpacks & Agent Tool Policy](#7.1).

Sources: [crates/openhuman-core/src/tools/README.md:6-37]()

---

### Skills Runtime & Skill Registry

OpenHuman supports sandboxed execution environments for custom skills, primarily through JavaScript and Python runtimes [crates/openhuman-core/src/skills/runtime/README.md:1-3](). Skills are discovered by scanning for `SKILL.md` files, which contain YAML frontmatter for metadata and instructions [crates/openhuman-core/src/skills/README.md:3](). These skills are then cataloged and made available through a skill registry. The system handles skill installation, operational aspects, and provides webhook capabilities for external triggers [crates/openhuman-core/src/skills/webhooks/README.md:1-5](). The Skills Explorer in the UI provides an interface for managing and interacting with these skills.

For details, see [Skills Runtime & Skill Registry](#7.2).

Sources: [crates/openhuman-core/src/skills/README.md:1-3](), [crates/openhuman-core/src/skills/runtime/README.md:1-3](), [crates/openhuman-core/src/skills/webhooks/README.md:1-5]()

---

### Composio Connectors & OAuth Integrations

OpenHuman integrates with Composio to provide a wide range of third-party connectors and OAuth integrations. The `tinyconnectors` module facilitates the discovery of available toolkits and manages the connection lifecycle, including OAuth flows [app/src/lib/composio/hooks.ts:1-3](). Users can enable or disable triggers for these integrations. The `ComposioConnectModal` in the UI provides a user-friendly interface for connecting and managing these integrations, handling aspects like required fields and connection status [app/src/components/composio/ComposioConnectModal.tsx:1-30]().

For details, see [Composio Connectors & OAuth Integrations](#7.3).

Sources: [app/src/components/composio/ComposioConnectModal.tsx:1-30](), [app/src/lib/composio/hooks.ts:1-3](), [app/src/pages/Skills.tsx:48-50]()

---

### Messaging Channels

The channels runtime is responsible for managing OpenHuman's interactions across various messaging platforms. It handles the startup, supervision, and dispatch of messages. OpenHuman supports a variety of providers, including Telegram, Discord, Slack, WhatsApp, iMessage, email (IMAP-SMTP), IRC, and Matrix [app/src/components/skills/skillIcons.tsx:46-89](). Channel controllers and connection operations are managed, and a catalog of available channels is presented in the UI. The `web_chat` channel provides a direct web-based interface for interaction.

For details, see [Messaging Channels](#7.4).

Sources: [app/src/components/skills/skillIcons.tsx:46-89](), [app/src/pages/Skills.tsx:4-5]()

---

### MCP Client, Server & Registry

OpenHuman implements the Model Context Protocol (MCP) to enable communication with external tool servers and to expose its own tools to other agents. The MCP client allows OpenHuman to connect to and utilize tools hosted on external MCP servers. Conversely, an MCP server component within OpenHuman can expose its internal tools, making OpenHuman a capability provider. The `mcp/registry` handles the setup and secret flows for these connections. The UI provides components like `McpServerPanel` and `McpToolPlayground` for managing and testing MCP connections.

For details, see [MCP Client, Server & Registry](#7.5).

Sources: [app/src/pages/Skills.tsx:5-6]()

---

### Web Search & Research Tools

The search domain in OpenHuman provides powerful capabilities for web search and research. It integrates with clients like Tavily and Parallel for search, extraction, enrichment, and dataset creation. Exa-backed managed web search is also supported. The system utilizes scraping schemas and can interact with services like Apify for data collection. Search settings are configurable through the UI, allowing users to tailor their search experience.

For details, see [Web Search & Research Tools](#7.6).

Sources: [crates/openhuman-core/src/security/egress/README.md:70-72](), [crates/openhuman-core/src/inference/provider/README.md:34-37]()

---

