<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 6 Channels & Ecosystem Integrations · fetched 2026-11-16 -->

# Channels & Ecosystem Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/add.md](apps/docs/src/content/docs/cli/add.md)
- [apps/docs/src/content/docs/ecosystem/channels/slack.md](apps/docs/src/content/docs/ecosystem/channels/slack.md)
- [apps/docs/src/content/docs/guide/channels.md](apps/docs/src/content/docs/guide/channels.md)
- [packages/discord/package.json](packages/discord/package.json)
- [packages/github/package.json](packages/github/package.json)
- [packages/google-chat/package.json](packages/google-chat/package.json)
- [packages/intercom/package.json](packages/intercom/package.json)
- [packages/linear/package.json](packages/linear/package.json)
- [packages/messenger/package.json](packages/messenger/package.json)
- [packages/notion/package.json](packages/notion/package.json)
- [packages/resend/package.json](packages/resend/package.json)
- [packages/salesforce-marketing-cloud/package.json](packages/salesforce-marketing-cloud/package.json)
- [packages/shopify/package.json](packages/shopify/package.json)
- [packages/slack/package.json](packages/slack/package.json)

</details>



Flue provides a modular ecosystem for extending autonomous agents through verified provider ingress (`Channels`), automated implementation guides (`Blueprints`), and flexible data persistence (`Persistence Adapters`). These subsystems decouple core agent execution from external transport protocols, storage backends, and deployment targets while maintaining strict type safety.

For detailed technical references, refer to the child pages:
- For channel protocols and first-party packages, see [Channels](#6.1).
- For data storage contracts and adapter implementations, see [Persistence Adapters](#6.2).
- For the AI coding agent blueprint specification, see [Blueprint System](#6.3).

---

## Channels

Channels manage the ingress boundary between external platforms (such as Slack, GitHub, or Discord) and Flue agent instances [apps/docs/src/content/docs/guide/channels.md:7-9](). They handle provider protocols, including HMAC signature verification, replay window checks, and native protocol handshakes, before invoking application callbacks [apps/docs/src/content/docs/guide/channels.md:28-29](). First-party packages like `@flue/slack` [packages/slack/package.json:2-3](), `@flue/github` [packages/github/package.json:2-3](), `@flue/discord` [packages/discord/package.json:2-3](), and `@flue/linear` [packages/linear/package.json:2-3]() provide ready-to-use integrations.

| Feature | Description | Code Entity / Mechanism |
| :--- | :--- | :--- |
| **Verification** | Enforces signature checks against raw request bytes and replay windows [apps/docs/src/content/docs/guide/channels.md:28-29](). | `createSlackChannel()` [apps/docs/src/content/docs/guide/channels.md:28-29]() |
| **Protocol Handshakes** | Automatically responds to provider challenges (e.g., URL verification) [apps/docs/src/content/docs/guide/channels.md:28-29](). | `createSlackChannel({ events })` [apps/docs/src/content/docs/guide/channels.md:35-69]() |
| **Identity Binding** | Maps provider thread identifiers to durable agent instances [apps/docs/src/content/docs/guide/channels.md:99-103](). | `channel.instanceId(thread)` [apps/docs/src/content/docs/guide/channels.md:51-51]() |
| **Mounting** | Serves HTTP routes relative to the mount point in `app.ts` [apps/docs/src/content/docs/guide/channels.md:80-87](). | `channel.route()` [apps/docs/src/content/docs/guide/channels.md:88-88]() |

### Channel Ingress Architecture

The following diagram illustrates how external provider requests are authenticated and transformed into runtime signal messages via `dispatch()` [apps/docs/src/content/docs/guide/channels.md:50-64]().

**Channel Ingress Flow**
```mermaid
graph TD
    subgraph "ExternalProviderSpace"
        P["ExternalProvider"] -- "POST /channels/slack/events" --> H["HonoFetchRequest"]
    end

    subgraph "ChannelPackageLogic"
        H --> SV["SignatureVerification"]
        SV -- "Valid" --> CB["createSlackChannelCallback"]
        SV -- "Invalid" --> R401["UnauthorizedResponse"]
    end

    subgraph "ApplicationCodeSpace"
        CB --> CK["channelInstanceIdThread"]
        CK --> DM["DeliveredMessageSignal"]
        DM --> DP["dispatchAssistantIdMessage"]
    end

    subgraph "FlueRuntimeEntities"
        DP --> AH["FlueHarness"]
        AH --> FS["Session"]
    end
```
**Sources:** [apps/docs/src/content/docs/guide/channels.md:30-67](), [packages/slack/package.json:1-46]()

For complete documentation on typed payloads, conversation binding, and supported providers, see [Channels](#6.1).

**Sources:**
- `apps/docs/src/content/docs/guide/channels.md:7-107`
- `packages/slack/package.json:1-46`
- `packages/github/package.json:1-46`

---

## Persistence Adapters

Flue isolates durable state behind the `PersistenceAdapter` contract, supporting submission queues, conversation stream stores, and binary attachment stores. While Cloudflare deployments utilize built-in Durable Object SQLite, Node.js applications configure their database via `src/db.ts`.

### Supported Storage Backends
First-party persistence adapters are provisioned via blueprints:
- **SQLite**: Built-in `sqlite()` from `@flue/runtime/node`.
- **Postgres**: Provided by `@flue/postgres`, utilizing `PgEventStreamStore` and `PgRunner`.
- **libSQL / Turso**: High-performance edge SQL via `@flue/libsql`.
- **Other Backends**: MySQL, MongoDB, Redis, and Valkey adapters for custom storage topologies.

Adapters implement a strict migration contract; incompatible schema versions raise a schema version error.

For detailed storage contracts, store interfaces, and testing suites, see [Persistence Adapters](#6.2).

**Sources:**
- `apps/docs/src/content/docs/guide/channels.md:7-107`

---

## Blueprint System

Blueprints are Markdown-based implementation guides interpreted by AI coding agents to integrate channels, databases, sandboxes, and tooling into a Flue project [apps/docs/src/content/docs/cli/add.md:15-17]().

### Blueprint Categories
1. **`channel`**: Configures verified provider ingress and outbound clients [apps/docs/src/content/docs/cli/add.md:25-26]().
2. **`database`**: Sets up persistence adapters and migration runners [apps/docs/src/content/docs/cli/add.md:25-26]().
3. **`sandbox`**: Provisions isolated execution runtimes [apps/docs/src/content/docs/cli/add.md:25-26]().
4. **`tooling`**: Integrates observability and evaluation packages [apps/docs/src/content/docs/cli/add.md:25-26]().

### Blueprint Discovery Workflow

The CLI fetches blueprints dynamically from the registry URL to generate integration files [apps/docs/src/content/docs/cli/add.md:15-19]().

**CLI Blueprint Discovery**
```mermaid
graph LR
    subgraph "CLICommandSpace"
        CLI["flueAddChannelSlack"]
    end

    subgraph "RegistryInfrastructure"
        REG["FLUE_REGISTRY_URL"] -- "Fetches" --> MD["channelSlackMarkdown"]
    end

    subgraph "AgentApplicationSpace"
        MD -- "StdoutPipe" --> AI["AICodingAgent"]
        AI -- "AppliesGuide" --> SRC["srcChannelsSlackTs"]
    end
```
**Sources:** [apps/docs/src/content/docs/cli/add.md:10-48]()

For specifications on writing custom blueprints, frontmatter schemas, and upgrade contracts, see [Blueprint System](#6.3).

**Sources:**
- `apps/docs/src/content/docs/cli/add.md:10-48`

---

