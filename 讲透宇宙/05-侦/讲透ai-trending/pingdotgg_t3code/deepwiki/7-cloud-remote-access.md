<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 7 Cloud & Remote Access · fetched 2026-11-19 -->

# Cloud & Remote Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-relay.yml](.github/workflows/deploy-relay.yml)
- [apps/server/src/binCli.ts](apps/server/src/binCli.ts)
- [apps/server/src/cli/browser.test.ts](apps/server/src/cli/browser.test.ts)
- [apps/server/src/cli/browser.ts](apps/server/src/cli/browser.ts)
- [apps/server/src/outboundHttp.test.ts](apps/server/src/outboundHttp.test.ts)
- [apps/server/src/outboundHttp.ts](apps/server/src/outboundHttp.ts)
- [apps/server/src/preview/PreviewBrowserHost.test.ts](apps/server/src/preview/PreviewBrowserHost.test.ts)
- [apps/server/src/preview/PreviewBrowserHost.ts](apps/server/src/preview/PreviewBrowserHost.ts)
- [apps/web/src/cloud/cloudLinkState.ts](apps/web/src/cloud/cloudLinkState.ts)
- [apps/web/src/components/settings/AuthorizedClientsSettings.browser.test.tsx](apps/web/src/components/settings/AuthorizedClientsSettings.browser.test.tsx)
- [apps/web/src/components/settings/ConnectionsSettings.logic.test.ts](apps/web/src/components/settings/ConnectionsSettings.logic.test.ts)
- [apps/web/src/components/settings/ConnectionsSettings.logic.ts](apps/web/src/components/settings/ConnectionsSettings.logic.ts)
- [apps/web/src/components/settings/ConnectionsSettings.tsx](apps/web/src/components/settings/ConnectionsSettings.tsx)
- [apps/web/src/components/settings/SourceControlSettings.tsx](apps/web/src/components/settings/SourceControlSettings.tsx)
- [docs/internals/remote.md](docs/internals/remote.md)
- [docs/operations/connect-setup.md](docs/operations/connect-setup.md)
- [docs/user/faq.md](docs/user/faq.md)
- [docs/user/remote-access.md](docs/user/remote-access.md)
- [infra/relay/.env.example](infra/relay/.env.example)
- [infra/relay/README.md](infra/relay/README.md)
- [infra/relay/src/Config.ts](infra/relay/src/Config.ts)
- [infra/relay/src/clientConfig.test.ts](infra/relay/src/clientConfig.test.ts)
- [infra/relay/src/clientConfig.ts](infra/relay/src/clientConfig.ts)
- [packages/client-runtime/src/state/auth.ts](packages/client-runtime/src/state/auth.ts)

</details>



T3 Connect provides the cloud infrastructure and authentication layer required to link local development environments with remote clients, such as the T3 Code mobile application or remote browser clients [docs/user/remote-access.md:1-12](). This system enables secure, remote access to workspace runtimes, real-time agent awareness notifications, and managed endpoint allocation [infra/relay/README.md:6-26]().

For detailed deep-dives into each subsystem, see the child pages:
- [Relay Infrastructure](#7.1) — `infra/relay` service, worker runtime entrypoint, database migrations, and managed endpoints.
- [T3 Connect Authentication](#7.2) — Clerk-based authentication, OAuth PKCE flow, and token/DPoP management.
- [SSH & Tailscale Remote Environments](#7.3) — `packages/ssh` and `packages/tailscale` tunnel setup and command execution.

Sources:
[docs/user/remote-access.md:1-12](), [infra/relay/README.md:6-26]()

---

## Relay Infrastructure

The relay service forms the backbone of T3 Connect’s cloud linking capabilities. It brokers and routes traffic securely between remote clients and local environments using managed tunnels via `infra/relay/src/worker.ts` [infra/relay/README.md:6-13](). The relay acts as a trusted authorization broker for environment linking, minting short-lived bootstrap credentials bound to client keys [infra/relay/README.md:15-26]().

Server-side HTTP routing for cloud connect endpoints is implemented in `infra/relay/src/http/Api.ts`, handling operations such as health checks, client APIs, token validation, and managed endpoint provisioning [infra/relay/README.md:31-41](). Agent activity and mobile notifications are coordinated through background queues and publishers in the relay worker runtime [infra/relay/README.md:39-40]().

### Relay & Managed Endpoint Architecture

```mermaid
graph TD
    subgraph "CloudRelayInfrastructure"
        RelayWorker["WorkerEntryPoint (\"infra/relay/src/worker.ts\")"]
        ApiHandler["RelayApiGroup (\"infra/relay/src/http/Api.ts\")"]
    end

    subgraph "EnvironmentManagement"
        ManagedProvider["ManagedEndpointProvider (\"infra/relay/src/environments/ManagedEndpointProvider.ts\")"]
        EnvironmentConnector["EnvironmentConnector (\"infra/relay/src/environments/EnvironmentConnector.ts\")"]
    end

    RelayWorker -->|"Routes"| ApiHandler
    ApiHandler -->|"Provisions"| ManagedProvider
    ApiHandler -->|"Verifies"| EnvironmentConnector

    style CloudRelayInfrastructure fill:none,stroke:#333,stroke-width:2px
    style EnvironmentManagement fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Relay and Managed Endpoint Architecture Binding Cloud Infrastructure to Code Entities*

Sources:  
[infra/relay/README.md:31-41](), [infra/relay/README.md:6-13]()

For comprehensive details on the relay service, database migrations, deployment workflows (`.github/workflows/deploy-relay.yml`), agent activity delivery (APNs/Live Activities), and managed endpoint lifecycle, see [Relay Infrastructure](#7.1).

Sources:
[.github/workflows/deploy-relay.yml:1-52](), [infra/relay/README.md:1-49]()

---

## T3 Connect Authentication

T3 Connect’s authentication system uses Clerk for cloud identity management combined with OAuth PKCE flows and token verification to enable secure CLI authentication across standard environments and headless servers [docs/user/remote-access.md:6-36]().

- **Token & DPoP Management:** The relay verifies client bearer tokens and DPoP proofs via `RelayTokens` and `DpopProofs` modules (`infra/relay/src/auth/RelayTokens.ts`, `infra/relay/src/auth/DpopProofs.ts`) [infra/relay/README.md:41-41]().
- **Environment Authorization:** Client session management and settings are configured in the frontend via components like `ConnectionsSettings` (`apps/web/src/components/settings/ConnectionsSettings.tsx`) [apps/web/src/components/settings/ConnectionsSettings.tsx:170-176]().

### Authentication Flow Architecture

```mermaid
graph LR
    subgraph "AuthenticationAndConnection"
        Connector["EnvironmentConnector (\"infra/relay/src/environments/EnvironmentConnector.ts\")"]
        HttpApi["RelayHttpApi (\"infra/relay/src/http/Api.ts\")"]
        Tokens["RelayTokens (\"infra/relay/src/auth/RelayTokens.ts\")"]
    end

    Connector -->|"Mint/Connect"| HttpApi
    HttpApi -->|"Verify DPoP/Bearer"| Tokens

    style AuthenticationAndConnection fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Authentication and Environment Connection Flow in Relay Service*

Sources:  
[infra/relay/README.md:35-42]()

For full details on JWT templates for relay authorization, desktop redirect allowlists, environment authorization scopes, login/unlink flows, and secret stores, see [T3 Connect Authentication](#7.2).

Sources:
[apps/web/src/components/settings/ConnectionsSettings.tsx:1-176](), [docs/user/remote-access.md:6-36]()

---

## SSH & Tailscale Remote Environments

Beyond managed cloud relay tunnels, T3 Code supports accessing remote environments using native SSH and Tailscale networking [docs/internals/remote.md:1-8]():

- **SSH Integration:** Implemented in `packages/ssh`, handling configuration parsing, tunnel setup, authentication, and remote command execution. Manual targets can be parsed and configured using helpers such as `parseManualDesktopSshTarget` (`apps/web/src/components/settings/ConnectionsSettings.logic.ts`) [apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183]().
- **Tailscale Support:** Implemented in `packages/tailscale`, allowing server environments to expose services over secure private Tailscale endpoints without manual VPN or firewall configuration.

This multi-option remote access system gives users flexibility when connecting to development environments behind corporate firewalls, NATs, or on remote servers [docs/user/remote-access.md:67-119]().

For technical details about tunnel management, SSH config parsing, authentication flow, desktop SSH/WSL environments, and server exposure protocols, see [SSH & Tailscale Remote Environments](#7.3).

Sources:  
[docs/user/remote-access.md:67-119](), [apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183](), [docs/internals/remote.md:1-8]()

---

## Connection Management Summary

Remote connection states and authorization scopes can be controlled via the CLI (`apps/server/src/binCli.ts`), frontend UI, or mobile applications. Key components include:

| Feature                  | Description                                              | Code Module/Location                              |
|--------------------------|----------------------------------------------------------|---------------------------------------------------|
| **Relay Worker Entrypoint**| Cloudflare Worker runtime entrypoint for relay service  | `infra/relay/README.md:34-34`()                   |
| **Relay HTTP API**       | HTTP API group for linking, config, and credential minting | `infra/relay/README.md:35-36`()                 |
| **CLI Remote Commands**  | Command definitions for `t3 up`, `t3 auth`, and `t3 pair`  | `apps/server/src/binCli.ts:42-95`()               |
| **SSH Target Parsing**   | Parses manual SSH targets and aliases in settings logic  | `apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183`() |

Sources:  
[infra/relay/README.md:34-36](), [apps/server/src/binCli.ts:42-95](), [apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183]()

---

This overview page introduces the main Cloud & Remote Access subsystems in T3 Code. For implementation specifics, reference the child pages:

- [Relay Infrastructure](#7.1)
- [T3 Connect Authentication](#7.2)
- [SSH & Tailscale Remote Environments](#7.3)

---

