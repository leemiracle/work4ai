<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · page 5 Extend and Integrate · fetched 2026-11-16 -->

# Extend and Integrate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/adapters/registry.ts](cli/src/adapters/registry.ts)
- [doc/connections/CONNECTOR-PLAYBOOK.md](doc/connections/CONNECTOR-PLAYBOOK.md)
- [doc/plugins/PLUGIN_AUTHORING_GUIDE.md](doc/plugins/PLUGIN_AUTHORING_GUIDE.md)
- [doc/plugins/PLUGIN_SPEC.md](doc/plugins/PLUGIN_SPEC.md)
- [doc/plugins/ideas-from-opencode.md](doc/plugins/ideas-from-opencode.md)
- [maps/feature-map/task-coordination.md](maps/feature-map/task-coordination.md)
- [packages/adapter-utils/src/index.ts](packages/adapter-utils/src/index.ts)
- [packages/adapter-utils/src/types.ts](packages/adapter-utils/src/types.ts)
- [packages/adapters/claude-local/src/server/index.ts](packages/adapters/claude-local/src/server/index.ts)
- [packages/adapters/claude-local/src/server/parse.test.ts](packages/adapters/claude-local/src/server/parse.test.ts)
- [packages/adapters/claude-local/src/server/parse.ts](packages/adapters/claude-local/src/server/parse.ts)
- [packages/adapters/codex-local/src/server/index.ts](packages/adapters/codex-local/src/server/index.ts)
- [packages/plugins/sdk/README.md](packages/plugins/sdk/README.md)
- [packages/plugins/sdk/src/ui/hooks.ts](packages/plugins/sdk/src/ui/hooks.ts)
- [packages/plugins/sdk/src/ui/index.ts](packages/plugins/sdk/src/ui/index.ts)
- [packages/plugins/sdk/src/ui/types.ts](packages/plugins/sdk/src/ui/types.ts)
- [server/src/__tests__/adapter-registry.test.ts](server/src/__tests__/adapter-registry.test.ts)
- [server/src/__tests__/adapter-routes.test.ts](server/src/__tests__/adapter-routes.test.ts)
- [server/src/__tests__/agent-connection-catalog.integration.test.ts](server/src/__tests__/agent-connection-catalog.integration.test.ts)
- [server/src/__tests__/agent-refusal-finality.test.ts](server/src/__tests__/agent-refusal-finality.test.ts)
- [server/src/__tests__/github-health-recovery.test.ts](server/src/__tests__/github-health-recovery.test.ts)
- [server/src/__tests__/issue-access-grants-routes.test.ts](server/src/__tests__/issue-access-grants-routes.test.ts)
- [server/src/__tests__/mcp-tasks-demo-server.test.ts](server/src/__tests__/mcp-tasks-demo-server.test.ts)
- [server/src/__tests__/plugin-organization-switcher.test.ts](server/src/__tests__/plugin-organization-switcher.test.ts)
- [server/src/adapters/index.ts](server/src/adapters/index.ts)
- [server/src/adapters/registry.ts](server/src/adapters/registry.ts)
- [server/src/adapters/types.ts](server/src/adapters/types.ts)
- [server/src/routes/adapters.ts](server/src/routes/adapters.ts)
- [server/src/services/mcp-connection-failure.ts](server/src/services/mcp-connection-failure.ts)
- [server/src/services/plugin-capability-validator.ts](server/src/services/plugin-capability-validator.ts)
- [server/src/services/tool-access/catalog/discovery.ts](server/src/services/tool-access/catalog/discovery.ts)
- [server/src/services/tool-access/catalog/failures.ts](server/src/services/tool-access/catalog/failures.ts)
- [server/src/services/tool-access/catalog/health.ts](server/src/services/tool-access/catalog/health.ts)
- [server/src/services/tool-access/catalog/publication.ts](server/src/services/tool-access/catalog/publication.ts)
- [server/src/services/tool-access/credential-access.ts](server/src/services/tool-access/credential-access.ts)
- [ui/src/adapters/dynamic-loader.ts](ui/src/adapters/dynamic-loader.ts)
- [ui/src/adapters/registry.ts](ui/src/adapters/registry.ts)
- [ui/src/adapters/sandboxed-parser-worker.test.ts](ui/src/adapters/sandboxed-parser-worker.test.ts)
- [ui/src/adapters/sandboxed-parser-worker.ts](ui/src/adapters/sandboxed-parser-worker.ts)
- [ui/src/adapters/use-adapter-capabilities.ts](ui/src/adapters/use-adapter-capabilities.ts)
- [ui/src/api/adapters.ts](ui/src/api/adapters.ts)
- [ui/src/components/PluginOrganizationSwitcher.test.tsx](ui/src/components/PluginOrganizationSwitcher.test.tsx)
- [ui/src/components/PluginOrganizationSwitcher.tsx](ui/src/components/PluginOrganizationSwitcher.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.test.tsx](ui/src/components/task-side-panel/TaskSidePanel.test.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.tsx](ui/src/components/task-side-panel/TaskSidePanel.tsx)
- [ui/src/hooks/useTaskPluginPanels.test.tsx](ui/src/hooks/useTaskPluginPanels.test.tsx)
- [ui/src/hooks/useTaskPluginPanels.ts](ui/src/hooks/useTaskPluginPanels.ts)
- [ui/src/pages/AdapterManager.tsx](ui/src/pages/AdapterManager.tsx)
- [ui/src/pages/PluginPage.tsx](ui/src/pages/PluginPage.tsx)
- [ui/src/plugins/bridge-init.ts](ui/src/plugins/bridge-init.ts)
- [ui/src/plugins/bridge.ts](ui/src/plugins/bridge.ts)
- [ui/src/plugins/slots.tsx](ui/src/plugins/slots.tsx)
- [ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx](ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx)

</details>



## Purpose and Scope

This chapter guides contributors in choosing the correct extension mechanism when customizing Paperclip or integrating external tools, platforms, and services. Paperclip provides multiple modular expansion surfaces—ranging from Model Context Protocol (MCP) tool integrations and chat channel adapters to portable team bundles, custom plugins, and assistant integrations.

Because Paperclip enforces strict company isolation, checkout atomicity, governed approvals, and budget controls, extensions must adhere to established production contracts. This parent page provides a high-level overview of the ecosystem's integration boundaries. For deep implementation details, authoring workflows, and test suites, refer to the dedicated child pages below.

```mermaid
graph TD
    subgraph "Paperclip Extension Mechanisms"
        A[""External Tools & MCP""] -->|5.1| B[""Connections, Credentials, and MCP""]
        C[""Messaging & Chat""] -->|5.2| D[""Channels and Task-Backed Conversations""]
        E[""Instructions & Bundles""] -->|5.3| F[""Skills, Teams, and Company Portability""]
        G[""Modular Workers & UI""] -->|5.4| H[""Plugins""]
        I[""Assistant & IDE Plugins""] -->|5.5| J[""Assistant and IDE Plugin Integrations""]
    end

    classDef default stroke:#333,fill:#fff;
```
Sources: [server/src/adapters/registry.ts:1-170](), [packages/adapter-utils/src/types.ts:1-163]()

---

## 5.1 Connections, Credentials, and MCP

External tools and model capabilities are connected securely through governed identity grants, credential resolvers, and Model Context Protocol (MCP) integrations. Paperclip handles tool invocations by isolating client calls, validating user or agent authorization policies, enforcing review workflows, and recording execution traces. This includes managing various adapter types like `claude_local`, `codex_local`, `gemini_local`, and `paperclip_runner` [server/src/adapters/registry.ts:29-151]().

For details, see [Connections, Credentials, and MCP](#5.1).

Sources: [server/src/adapters/registry.ts:1-170](), [packages/adapter-utils/src/types.ts:1-163]()

---

## 5.2 Channels and Task-Backed Conversations

External communication channels integrate with Paperclip by mapping incoming messages directly to persistent task identities, interactive threads, live execution runs, and deliverable artifacts. This ensures that conversations occurring outside the web board maintain full contextual continuity and access control within the target company workspace.

For details, see [Channels and Task-Backed Conversations](#5.2).

Sources: [doc/connections/CONNECTOR-PLAYBOOK.md:1-45]()

---

## 5.3 Skills, Teams, and Company Portability

Reusable instructions, specialized agent behaviors, team hierarchies, and company-wide configurations can be packaged, governed, versioned, and exported or imported across instances. This modular portability allows organizations to share standard operating procedures and agent roster templates reliably. Adapters can list and sync skills, as seen with `listClaudeSkills` and `syncClaudeSkills` [server/src/adapters/registry.ts:18-19]().

For details, see [Skills, Teams, and Company Portability](#5.3).

Sources: [server/src/adapters/registry.ts:18-19]()

---

## 5.4 Plugins

Paperclip features a robust plugin architecture defined by `@paperclipai/plugin-sdk`, supporting custom worker logic, manifest discovery, sandboxed execution boundaries, host service integrations, and embedded UI extensions rendered directly inside the board. Plugins declare capabilities such as agent tools and scheduled jobs or webhooks [packages/adapter-utils/src/index.ts:1-165](). The UI provides an Adapter Manager page to install, view, and manage external adapters [ui/src/pages/AdapterManager.tsx:1-6]().

```mermaid
graph TD
    subgraph "Plugin Architecture"
        P[/"Plugin Manifest"/] -->|Declares| PJ[""Scheduled Jobs""]
        P -->|Declares| PW[""Webhooks""]
        P -->|Declares| PT[""Agent Tools""]
        
        PJ -- "Background Tasks" --> HostServices[/"Host Services"/]
        PW -- "Ingress Events" --> HostServices
        PT -- "Tool Execution" --> AgentRuntime[/"Agent Runtime"/]
        
        UI[/"Plugin UI Components"/] -- "Renders via" --> HostUI[/"Host Extension Slots"/]
    end

    classDef default stroke:#333,fill:#fff;
```
Sources: [ui/src/pages/AdapterManager.tsx:1-6](), [doc/plugins/PLUGIN_SPEC.md:1-50]()

For details, see [Plugins](#5.4).

---

## 5.5 Assistant and IDE Plugin Integrations

The `integrations/assistant-plugins` packages (Claude, OpenAI, and shared utilities) bridge external AI assistant clients and IDE environments with Paperclip's control plane. They expose standardized command specifications, context serialization layers, and secure transport handlers that allow assistant extensions to interact with tasks, project workspaces, and runtime servers without breaking instance isolation rules.

For details, see [Assistant and IDE Plugin Integrations](#5.5).

Sources: [packages/adapter-utils/src/index.ts:1-48]()

---

