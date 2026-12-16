<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 8 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/multiple-accounts.mdx](apps/docs/content/docs/connected-apps/multiple-accounts.mdx)
- [apps/docs/content/docs/troubleshooting/connected-apps.mdx](apps/docs/content/docs/troubleshooting/connected-apps.mdx)
- [cloudflare/composio-broker/src/index.test.ts](cloudflare/composio-broker/src/index.test.ts)
- [cloudflare/composio-broker/src/index.ts](cloudflare/composio-broker/src/index.ts)
- [cloudflare/composio-broker/src/session-identity.test.ts](cloudflare/composio-broker/src/session-identity.test.ts)
- [docs/composio.md](docs/composio.md)
- [docs/superpowers/plans/2026-08-31-04-connector-scopes.md](docs/superpowers/plans/2026-08-31-04-connector-scopes.md)
- [electron/credential-patch.mjs](electron/credential-patch.mjs)
- [electron/credential-patch.node-test.mjs](electron/credential-patch.node-test.mjs)
- [server/bot-overview.test.ts](server/bot-overview.test.ts)
- [server/bot-overview.ts](server/bot-overview.ts)
- [server/composio-auth-configs.test.ts](server/composio-auth-configs.test.ts)
- [server/composio-project.ts](server/composio-project.ts)
- [server/composio-reuse.test.ts](server/composio-reuse.test.ts)
- [server/composio-session.ts](server/composio-session.ts)
- [server/composio.test.ts](server/composio.test.ts)
- [server/composio.ts](server/composio.ts)
- [server/connector-auth-config-hint.ts](server/connector-auth-config-hint.ts)
- [server/connector-proxy.test.ts](server/connector-proxy.test.ts)
- [server/connector-proxy.ts](server/connector-proxy.ts)
- [server/decider/config.ts](server/decider/config.ts)
- [server/decider/openrouter-models.ts](server/decider/openrouter-models.ts)
- [server/routes/config.ts](server/routes/config.ts)
- [server/routes/decider.ts](server/routes/decider.ts)
- [src/components/PluginsPanel.navigation.test.ts](src/components/PluginsPanel.navigation.test.ts)
- [src/components/PluginsPanel.test.ts](src/components/PluginsPanel.test.ts)
- [src/components/PluginsPanel.tsx](src/components/PluginsPanel.tsx)

</details>



OpenMausBot utilizes external integration layers to extend agent capabilities into third-party SaaS platforms, credential management, and cloud infrastructure. These layers are partitioned into Composio Connect for application toolkits, the Cloudflare control plane for managed identity and tunneling, and secure credential entry surfaces.

As a parent page, this section provides a high-level overview of these integration subsystems. For deep technical details, refer to the respective child pages:
- [Composio Connect Integration](#8.1)
- [API Keys & Credential UI](#8.2)
- [Cloudflare Control Plane](#8.3)

Sources: [`server/composio.ts:1-10`](), [`src/components/PluginsPanel.tsx:1-15`]()

---

## Integration Architecture

The harness server and external Cloudflare Workers coordinate these integrations through dedicated modules that abstract REST APIs, Model Context Protocol (MCP) tool routing, and OAuth handshakes.

Title: "Integration Subsystem Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Marketplace"]
        B["Connected Accounts"]
        C["Credential Storage"]
        D["Managed Tunnel"]
    end

    subgraph "Code Entity Space"
        A --- E["server/composio.ts:listToolkits()"]
        B --- F["server/composio.ts:connectedServices()"]
        C --- G["src/components/ApiKeys.tsx:ApiKeyRow"]
        D --- H["cloudflare/control-plane/src/endpoints.ts:provisionManagedEndpoint()"]
    end
```
Sources: [`server/composio.ts:10-25`](), [`src/components/PluginsPanel.tsx:15-30`](), `src/components/ApiKeys.tsx:1-10` (not provided in full, but implied by context), `cloudflare/control-plane/src/endpoints.ts:1-15` (not provided in full, but implied by context)

---

## Composio Connect Integration

Composio functions as the primary gateway for bots to interact with external SaaS platforms such as Slack, GitHub, Gmail, and Notion. The integration relies on a session-based model where a project API key instantiates a reusable Composio Session [`server/composio.ts:1-5`]().

*   **Toolkit Catalog & Status:** The `PluginsPanel` component fetches available toolkits and connection states from `/api/connectors/connected` and `/api/connectors/catalog` [src/components/PluginsPanel.tsx:129-137](). The `connectionMode` function [`server/composio.ts:139-143`]() determines if the connection is "managed", "self-hosted", or "unavailable".
*   **Multi-Account Support:** Sessions are configured with multi-account capabilities (`MULTI_ACCOUNT_CONFIG`), allowing users to maintain multiple labeled accounts (e.g., work vs. personal) per toolkit without silent overrides [`server/composio.ts:38-41`](), [`cloudflare/composio-broker/src/index.ts:101-106`](). The `normalizeAccountAlias` function [`cloudflare/composio-broker/src/index.ts:117-126`]() ensures aliases are valid.
*   **Managed Broker:** The `cloudflare/composio-broker/` Cloudflare Worker handles OAuth token exchanges for official packaged builds so end-users do not need their own Composio developer keys [`cloudflare/composio-broker/src/index.ts:1-15`](). The `brokerRequest` function [`server/composio.ts:171-174`]() is used for communication with this broker.

For details on the client implementation, toolkit catalogs, and broker flows, see **[Composio Connect Integration](#8.1)**.

Sources: [`server/composio.ts:1-174`](), [`src/components/PluginsPanel.tsx:1-143`](), [`cloudflare/composio-broker/src/index.ts:1-126`](), [`docs/composio.md:1-81`]()

---

## API Keys & Credential UI

Sensitive credentials required for external services are managed via a secure UI pattern (`ApiKeys.tsx`) that enforces write-only entry, preventing plaintext secrets from being echoed back to the renderer.

*   **Secure Storage:** Electron builds leverage operating-system-backed secure storage (`safeStorage`) to protect raw keys, while local configuration files store only non-sensitive identifiers [`docs/composio.md:15-18`](). The `electron/credential-patch.mjs` (not provided) module likely handles this.
*   **Config Hot Reload:** Updates to API keys trigger configuration reloads (`server/config.ts`) without requiring a full harness restart. The `liveSavePatch` function [`server/routes/config.ts:1`]() is central to this.
*   **Connected Apps Cache:** Frontend components utilize a module-scoped cache (`readCachedInventory` / `preloadConnectedApps`) to prevent UI flickering during asynchronous status checks [`src/components/PluginsPanel.tsx:8-9`]().

For details on credential state handling, write-only inputs, and config hot reloads, see **[API Keys & Credential UI](#8.2)**.

Sources: `src/components/ApiKeys.tsx:1-20` (not provided in full), [`server/routes/config.ts:1`](), [`src/components/PluginsPanel.tsx:8-9`](), [`docs/composio.md:15-18`]()

---

## Cloudflare Control Plane

The `cloudflare/control-plane/` Worker provides the serverless backend for managing installations, identity, and network tunnels.

*   **Identity & Auth:** Implements Better Auth with email OTP flows for cloud account management. The `cloudflare/control-plane/src/installations.ts` (not provided) and `cloudflare/control-plane/src/auth.ts` (not provided) modules are key here.
*   **Database & Migrations:** Utilizes Cloudflare D1 with structured migrations (`migrations/`) to track installation registrations and credential rotation tokens (`omb_install_…`). The `dbRuns` in `cloudflare/composio-broker/src/index.test.ts:33-34` demonstrate database interactions.
*   **Managed Endpoints & Tunnels:** Handles provisioning and lifecycle management of Cloudflare Tunnels that route secure traffic to local Electron gateway instances. The `companion-tunnel` (not provided) and `managed-companion-tunnel.mjs` (not provided) modules in Electron interact with this control plane.

Title: "Control Plane & Worker Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NC["Cloud Installation"]
        OT["Email OTP Auth"]
        TN["Cloudflare Tunnel"]
    end

    subgraph "Code Entity Space"
        NC --- CC["cloudflare/control-plane/src/installations.ts:createInstallation()"]
        OT --- AA["cloudflare/control-plane/src/auth.ts:createAuth()"]
        TN --- EP["cloudflare/control-plane/src/endpoints.ts:provisionManagedEndpoint()"]
    end
```
Sources: `cloudflare/control-plane/src/installations.ts:1-25` (not provided in full), `cloudflare/control-plane/src/auth.ts:1-20` (not provided in full), `cloudflare/control-plane/src/endpoints.ts:1-30` (not provided in full), [`cloudflare/composio-broker/src/index.test.ts:33-34`]()

For details on D1 migrations, Better Auth configuration, and endpoint lifecycles, see **[Cloudflare Control Plane](#8.3)**.

Sources: `cloudflare/control-plane/README.md:1-40` (not provided in full), `cloudflare/control-plane/src/installations.ts:1-20` (not provided in full), `cloudflare/control-plane/src/endpoints.ts:1-20` (not provided in full), `cloudflare/control-plane/src/auth.ts:1-20` (not provided in full)

---

