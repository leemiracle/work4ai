<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 14 Messaging Connectors · fetched 2026-11-19 -->

# Messaging Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/testhost/testhost.go](addons/testhost/testhost.go)
- [core/services/studio/attachfile.go](core/services/studio/attachfile.go)
- [core/services/studio/connectorfiles.go](core/services/studio/connectorfiles.go)
- [core/services/studio/connectorlimits.go](core/services/studio/connectorlimits.go)
- [core/services/studio/connectorlimits_guard_test.go](core/services/studio/connectorlimits_guard_test.go)
- [core/services/studio/connectorlimits_internal_test.go](core/services/studio/connectorlimits_internal_test.go)
- [core/services/studio/connectorpromise.go](core/services/studio/connectorpromise.go)
- [core/services/studio/connectorpromise_internal_test.go](core/services/studio/connectorpromise_internal_test.go)
- [core/services/studio/connectors.go](core/services/studio/connectors.go)
- [core/services/studio/connectors_attach_test.go](core/services/studio/connectors_attach_test.go)
- [core/services/studio/connectors_filelimits_test.go](core/services/studio/connectors_filelimits_test.go)
- [core/services/studio/connectors_slack_test.go](core/services/studio/connectors_slack_test.go)
- [core/services/studio/connectors_thread_test.go](core/services/studio/connectors_thread_test.go)
- [core/services/studio/connectors_xfer_test.go](core/services/studio/connectors_xfer_test.go)
- [core/services/studio/connectorthread.go](core/services/studio/connectorthread.go)
- [core/services/studio/connectorthread_internal_test.go](core/services/studio/connectorthread_internal_test.go)
- [core/services/studio/connectorturn.go](core/services/studio/connectorturn.go)
- [core/services/studio/connectorturn_internal_test.go](core/services/studio/connectorturn_internal_test.go)
- [core/services/studio/connectorxfer.go](core/services/studio/connectorxfer.go)
- [core/services/studio/files/versions.go](core/services/studio/files/versions.go)

</details>



## Purpose and Scope

The Messaging Connectors subsystem binds external chat platforms—such as Telegram, Slack, and Discord—to saved LocalAI Studio agents [docs/content/features/chats-connectors.md:3-10](). This allows users to converse directly with their agents from external messaging interfaces while leveraging LocalAI's core model inference, token quotas, and access control models. 

This page serves as a high-level parent overview of the messaging connector architecture. For comprehensive technical details, implementation specifics, and API contracts, refer to the designated child pages:
- [Connector Backend Services](#14.1)
- [Connector API Endpoints](#14.2)
- [Connector UI](#14.3)
- [Connector Permissions and E2E Tests](#14.4)

---

## High-Level Architecture

Core services manage platform-agnostic components such as token sealing, sender allowlists, audit logs, and turn execution [docs/content/features/chats-connectors.md:15-18](). Platform-specific APIs are handled by external or bundled connector add-ons implementing the `connector` capability [docs/content/features/chats-connectors.md:18-20](). As defined in `core/services/studio/connectors.go`, the `Connectors` manager coordinates bindings, persistent stores, and transport mechanisms to route messages to chat sessions [core/services/studio/connectors.go:123-142]().

### Diagram: Natural Language Space to Code Entity Space
The following diagram maps high-level platform concepts to the concrete code entities that implement them within the codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Messaging Connector"] --> B["Saved Agent"]
        B --> C["Connector Add-on"]
        C --> D["Sender Allowlist"]
    end

    subgraph CodeEntity["Code Entity Space"]
        E["connectors.Binding\n(core/services/studio/connectors/types.go)"] --> F["studio.Agent\n(core/services/studio/agents.go)"]
        E --> G["contract.ConnectorKind\n(pkg/addons/contract/manifest.go)"]
        E --> H["Binding.Allow / AllowTrust\n(core/services/studio/connectors/types.go)"]
    end

    A ==> E
    B ==> F
    C ==> G
    D ==> H
```
Sources: [docs/content/features/chats-connectors.md:8-20](), [core/services/studio/connectors/types.go:127-154]()

---

## Delivery Mechanisms: Pull and Push

Messaging connectors support two distinct architectural patterns for inbound message ingestion, declared via the `delivery` property in the add-on manifest [docs/content/features/chats-connectors.md:37-39]():

1. **Pull Delivery (`pull`)**: Used by Slack, Discord, and Telegram [docs/content/features/chats-connectors.md:41-44](). The LocalAI host polls the add-on service. A single elected leader process in a cluster manages the polling offsets stored alongside the binding state [docs/content/features/chats-connectors.md:41-44]().
2. **Push Delivery (`push`)**: The add-on actively invokes the host operation `connector.inbound` for each incoming message payload [docs/content/features/chats-connectors.md:45-48]().

### Diagram: Connector Message Ingestion Flow
```mermaid
sequenceDiagram
    participant Platform as "ChatPlatform"
    participant Addon as "ConnectorAddon"
    participant Host as "ConnectorsService\n(core/services/studio/connectors)"
    participant Store as "gormStore\n(core/services/studio/connectors/gorm.go)"

    alt Pull Delivery Mode
        Host->>Addon: "ConnectorOpPoll"
        Addon-->>Host: "Inbound Messages & Offset"
        Host->>Store: "PutBindingState / Update Offset"
    else Push Delivery Mode
        Platform->>Addon: "Webhook / Event"
        Addon->>Host: "connector.inbound()"
    end
    Host->>Host: "AuthorizeConnector()\n(core/services/studio/connectorscope.go)"
    Host->>Host: "Execute Turn & Route to Agent"
```
Sources: [docs/content/features/chats-connectors.md:37-48](), [core/services/studio/connectorscope.go:36-94](), [core/services/studio/connectors/gorm.go:127-138]()

---

## Connector Integration Features

Messaging connectors handle several advanced messaging features such as thread history context, file attachments via `attach_file`, and file size limits.

- **Thread Context**: Handled in `core/services/studio/connectorthread.go`, which reads earlier messages of a thread to construct an untrusted content context block for the first turn [core/services/studio/connectorthread.go:42-71]().
- **File Limits and Transfers**: Managed via `core/services/studio/connectorlimits.go` (`EffectiveFileLimit`) and `core/services/studio/connectorfiles.go` (`turnFiles`, `sendFiles`), respecting owner settings, add-on declarations, and host ceilings [core/services/studio/connectorlimits.go:36-53](), [core/services/studio/connectorfiles.go:48-69]().
- **Tool Integration**: The `attachTools` function in `core/services/studio/attachfile.go` injects the `attach_file` tool into connector chats that support file sending [core/services/studio/attachfile.go:32-47]().

### Diagram: Connector Turn and File Processing
```mermaid
graph TD
    subgraph TurnExecution["Turn & Context Processing"]
        A["connector.inbound()"] --> B["studio.connectorBlock()\n(core/services/studio/connectorturn.go)"]
        B --> C["threadDirective()\n(core/services/studio/connectorthread.go)"]
        C --> D["attachTools()\n(core/services/studio/attachfile.go)"]
    end

    subgraph FileManagement["File & Limit Resolution"]
        E["EffectiveFileLimit()\n(core/services/studio/connectorlimits.go)"] --> F["turnFiles()\n(core/services/studio/connectorfiles.go)"]
        F --> G["sendFiles()\n(core/services/studio/connectorfiles.go)"]
    end

    D ==> E
```
Sources: [core/services/studio/connectorturn.go:20-55](), [core/services/studio/connectorthread.go:42-71](), [core/services/studio/attachfile.go:32-47](), [core/services/studio/connectorlimits.go:36-53](), [core/services/studio/connectorfiles.go:48-69]()

---

## Child Pages

For deeper technical implementation details, consult the following child pages:

- **14.1 [Connector Backend Services](#14.1)**: Covers `core/services/studio/connectors` bindings, scopes, cryptographic grants, credentials management, owner routing, pairing protocols, and messaging subject rules.
- **14.2 [Connector API Endpoints](#14.2)**: Documents `/api/chats/connectors` HTTP handlers, covering CRUD workflows, enable/disable states, connectivity testing, sender resolution, pairing, and error mapping [core/http/endpoints/studio/errmap_test.go:61-63]().
- **14.3 [Connector UI](#14.3)**: Explores `addons/internal/connector-ui`, including `ConnectorPage`, `ConnectionSheet`, `AccessView`, refusal rendering, and localization dictionaries.
- **14.4 [Connector Permissions and E2E Tests](#14.4)**: Details permission matrix presets, trigger approvals, verified senders/allowlists, and Playwright end-to-end test suites.

Sources: [docs/content/features/chats-connectors.md:1-91](), [core/services/studio/connectors/types.go:1-125]()

---

