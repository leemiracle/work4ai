<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 16 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [package.json](package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/services/channels/channel-ingestion-service.ts](packages/api/src/services/channels/channel-ingestion-service.ts)
- [packages/api/src/services/channels/channels.pg.test.ts](packages/api/src/services/channels/channels.pg.test.ts)
- [packages/api/src/services/channels/providers/slack/dispatch.ts](packages/api/src/services/channels/providers/slack/dispatch.ts)
- [packages/api/src/services/channels/providers/slack/provider.ts](packages/api/src/services/channels/providers/slack/provider.ts)
- [packages/api/src/services/channels/providers/slack/reach-card.ts](packages/api/src/services/channels/providers/slack/reach-card.ts)
- [packages/api/src/services/channels/reach-facet-contract.test.ts](packages/api/src/services/channels/reach-facet-contract.test.ts)
- [packages/api/src/services/channels/turn-receipt-service.ts](packages/api/src/services/channels/turn-receipt-service.ts)
- [packages/api/src/services/channels/types.ts](packages/api/src/services/channels/types.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [turbo.json](turbo.json)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the OneCLI codebase. It serves as a bridge between high-level functional requirements and the underlying implementation to help developers navigate the code and understand the system.

---

## Core Concepts

### Gateway (Proxy)
The **Gateway** is a Rust-based transparent HTTP/HTTPS MITM proxy that intercepts outbound requests from agent sandboxes. It authenticates requests via the `Proxy-Authorization` header (which carries agent tokens prefixed with `aoc_`), applies credential injection and policy, and then forwards requests upstream.

- **Implementation Details:**
  - Built as a hyper-based HTTP server (`GatewayServer` in `src/gateway.rs`).
  - Implements dynamic TLS MITM (man-in-the-middle) interception using its CA.
  - Uses a policy engine (`PolicyEngine`) to determine which credentials (secrets, app connections) to inject into outbound requests.
  - Injects credentials as headers or query parameters based on matching secret host/path patterns.
  - Manages credential rotation and caches for efficiency.

- **Key Code Entities:**
  - `GatewayServer` ([apps/gateway/src/gateway.rs:103-106]())
  - MITM logic (`mitm::mitm`) ([apps/gateway/src/gateway/mitm.rs:47-60]())
  - Forwarding requests (`forward_request`) ([apps/gateway/src/gateway/forward.rs:144-156]())
  - Injection rules and application logic (`apply_injections`) ([apps/gateway/src/inject.rs:78-132]())
  - Agent identification (`find_agent_by_token`) ([apps/gateway/src/db.rs:24-31]())

---

### Sandbox
A **Sandbox** is an isolated execution environment — a lightweight VM or container (typically Docker) that hosts an individual agent's runtime. Each sandbox has:

- Its own filesystem and isolated process space.
- A supervisor (`sandbox-supervisor`) that mediates turn execution and sidecar capabilities.
- Network egress proxied through the Gateway, enforcing injected credentials and policies.

- **Key Code Entities:**
  - Runner daemon (`runner`) manages starting/parking/reaping sandboxes ([apps/runner/src](), configuration in [.env.example:108-131]()).
  - Sandbox Supervisor (`sandbox-supervisor`): implements the harness interface and turn lifecycle ([apps/sandbox-supervisor/src]()).
  - Installation fingerprint logic, sandbox lifecycle hooks.

---

### Presence
**Presence** represents an agent's connectivity or attachment state to an external messaging platform (initially Slack). It reflects an agent's active bot user and its state within that platform.

- Presence entries track the bot user id, status flags, and transport connection type (events or socket).
- They enable inbound event reception and dispatch for that agent from the platform.
- The presence's state controls whether an agent can receive or send messages in the messaging channel.

- **Key Code Entities:**
  - Presence models and states: [packages/api/src/services/channels/types.ts:52-58]()
  - Slack presence credentials parsing: [packages/api/src/services/channels/providers/slack/types.ts]()
  - Presence status lifecycle managed in the channels control plane ([packages/api/src/services/channels/channel-ingestion-service.ts]()).

---

### Reach Grant
A **Reach Grant** is a permission that allows an agent to receive messages from or send messages to a specific external identity or conversation space (e.g., a Slack channel or user DM).

- Grants specify scopes like "approved", "members_only", or "blocked".
- Represented by rows associating an agent with a target space or user on the messaging platform.
- Reach grants control inbound routing and ensure privacy through deterministic human-in-the-loop approvals.

- **Key Code Entities:**
  - Reach grant model and service: [packages/api/src/services/channels/agent-reach-service.ts]()
  - Slack-specific rendering in reach cards: [packages/api/src/services/channels/providers/slack/reach-card.ts]()

---

### Ingestion Door
An **Ingestion Door** is the HTTP endpoint in the channels control plane that ingests inbound events (messages, invites) from external messaging platforms.

- Validates and normalizes incoming events into a provider-neutral internal vocabulary.
- Includes security fencings like idempotency, org membership validation, and anti-replay.
- Dispatches normalized events for further processing by adapter daemons or agent message handlers.

- **Key Code Entities:**
  - Channel adapter routes handling ingestion: [packages/api/src/routes/channel-adapter.ts]()
  - Channel ingestion service: [packages/api/src/services/channels/channel-ingestion-service.ts]()

---

### Rotate-on-Use
**Rotate-on-Use** is a rotation policy for integration credentials (such as OAuth tokens) that triggers credential rotation every time they are used.

- Enables continuous automatic refreshing of short-lived credentials.
- Used primarily in Slack channel integrations to avoid stale tokens.
- Rotation implemented by calls to the provider’s token refresh endpoints on every API call.
  
- **Key Code Entities:**
  - Rotation logic in Slack provider: `rotateConfigToken` in [packages/api/src/services/channels/providers/slack/provider.ts:33-70]()
  - OAuth token rotation handled in the `channel-integration-service`.

---

### Seam
A **Seam** is an abstraction boundary in the codebase between open-core and enterprise directories or between distinct packages and runtime layers.

- Enforced by compile-time and test-time contracts.
- Cross-seam dependencies are minimized; crossing debt is carefully managed.
- Examples include boundaries between `apps/` (services) and `packages/` (libraries), or between open-source and licensed features in `ee/`.

- **Key Code Entities:** 
  - Boundary enforcement tests in [packages/api/src/licensing/ee-boundary.test.ts]()
  - Import guards and runtime feature flag gating.

---

### Crossing Debt
**Crossing Debt** refers to violations or compromises made in maintaining seams, where one package or module leaks implementation details or dependencies into another, typically across licensed boundaries.

- Managed by reviewing import paths and test enforcement.
- Crossings outside authorized seams require licensing checks.

- **Key Code Entities:**
  - Enforcement tests and logging in [packages/api/src/licensing/ee-boundary.test.ts]()

---

### Edition
**Edition** is the deployment flavor configuration, primarily distinguishing "cloud" vs "onprem" (self-hosted) builds.

- Governed by environment variables `EDITION` and `NEXT_PUBLIC_EDITION`.
- The code branches and enables feature flags based on edition + entitlement state.
- Licensing gates enforce which features can run in each edition.

- **Key Code Entities:**
  - Edition parse and capabilities (`parseEdition`, `capabilitiesFor`) in [packages/api/src/lib/env.ts:33-46]()
  - Enforcement by `CAPS` flags used throughout the API and gateway code.

---

### BYOC
**BYOC** ("Bring Your Own Credentials") refers to the model where customers use their own OAuth client IDs, secrets, or tokens for third-party app integrations rather than the platform's managed credentials.

- Allows orgs to independently manage and rotate their external credentials.
- Supported for OAuth app connections in the API and gateway.
- Differentiated in org models, e.g., `Organization.byoEnabled` flag in the DB.

- **Key Code Entities:**
  - BYOC flags in `Organization` model ([packages/db/prisma/schema.prisma:16-83]())
  - OAuth app flow and app connection service ([packages/api/src/services/oauth-app-connections.ts]())

---

### Turn
A **Turn** represents one iteration or step in an ongoing conversation with an agent.

- Turn model records requests, agent actions, responses, and timestamps.
- Enables live turn replay and transcript rendering in the dashboard.
- Turn lifecycle supports cancellations, ceiling timeouts, and heartbeat liveness.

- **Key Code Entities:**
  - Prisma `Turn` model ([packages/db/prisma/schema.prisma:859-910]())
  - Turn processing in the sandbox supervisor and runner ([apps/sandbox-supervisor/src/turn.rs]())
  - Agent API routes handling turns ([packages/api/src/routes/turn.ts]())

---

### Due Work
**Due Work** refers to scheduled agent tasks or turns that are ready to run and awaiting execution.

- Managed in the control plane's work queue, polled by runners.
- Runs inside sandboxes during their lifecycle, coordinated by the sandbox supervisor.
- Includes crons, scheduled agent behavior, and immediate turn execution.

- **Key Code Entities:**
  - Runner polling and task fetching ([apps/runner/src/main.rs](), `poll_due_work`)
  - Work dispatch in API control plane ([packages/api/src/services/runner-service.ts]())

---

### Installation Fingerprint
An **Installation Fingerprint** is a unique identifier representing the installation state of an agent's dependencies and runtime environment.

- Used to decide whether sandbox environment upgrades or reinstalls are needed.
- Generated based on installed package versions and agent configuration.
- Cached and checked during runner orchestration.

- **Key Code Entities:**
  - Installation fingerprint computation in runner and sandbox supervisor ([apps/runner/src/fingerprint.rs]())
  - Used within sandbox lifecycle management ([apps/runner/src/main.rs]())

---

### Harness
A **Harness** is the runtime adapter that mediates how conversation turns are executed inside the sandbox.

- Supports standardized instructions to the isolated agent runtime.
- Implements turn start, progress steering, and termination signaling.
- Supports multiple provider adapters; `jcode` is the primary one currently.

- **Key Code Entities:**
  - Harness interface defined in the agent protocol package ([packages/agent-protocol/src/harness.ts]())
  - Implemented in sandbox supervisor ([apps/sandbox-supervisor/src/harness.rs]())

---

### jcode
**jcode** is the primary harness adapter runtime inside the sandbox supervisor.

- Maps tools to skill invocations.
- Constructs prompts and manages background merging/self-wake.
- Tested via mock providers for unit and integration tests.

- **Key Code Entities:**
  - `jcode` harness adapter ([apps/sandbox-supervisor/src/harness/jcode.rs]())
  - See `jcode Harness Adapter` section in the changelog [CHANGELOG.md:8]()

---

### KMS Envelope
The **KMS Envelope** is the cloud key management contract used for secret encryption/decryption.

- Secrets are encrypted with AES-256-GCM locally.
- The KMS Envelope protocol wraps these secrets for remote KMS-based key management.
- Shared and verified between TypeScript and Rust implementations.

- **Key Code Entities:**
  - KMS envelope contract in encryption libraries ([packages/api/src/lib/kms-envelope.ts]())
  - Secret encryption in the gateway and API layers ([apps/gateway/src/inject.rs:50-120]())

---

### Hermetic Env
A **Hermetic Environment** is an isolated, deterministic test environment that resets environment variables, disables ambient side effects, and pins feature flags for reliable testing.

- Critical for reproducing behavior independently of developer shell environment leaks.
- Used in Vitest tests to freeze edition flags, DB connection strings, and external integrations.
  
- **Key Code Entities:**
  - `hermetic-env.ts` setup ([packages/api/src/testing/hermetic-env.ts]())
  - Setup wired in `vitest.config.ts` to run before test files.

---

## Architecture Diagram: Natural Language Terms to Code Entities

```mermaid
graph TD
  NLAgent["Agent"] -->|Token| DBAgent["Agent (Prisma Model)"]
  NLAgent -->|Auth Lookup| GatewayDB["find_agent_by_token()"]
  GatewayDB --> GatewaySrv["GatewayServer::run"]
  GatewaySrv --> Injection["apply_injections()"]
  Injection --> SecretPool["SecretPool / InjectionRule"]
  
  NLGateway["Gateway (Proxy)"] --> GatewaySrv
  NLGateway --> MITM["mitm::mitm()"]
  GatewaySrv --> Forward["forward_request()"]
  
  NLRunner["Runner"] --> RunnerDaemon["Runner Daemon"]
  RunnerDaemon --> Sandbox["Sandbox / Container"]
  Sandbox --> Supervisor["Sandbox Supervisor"]
  Supervisor --> Harness["Harness Interface"]
  Harness --> JCode["jcode Harness Adapter"]
```

---

## Architecture Diagram: Channel Concepts to Code

```mermaid
graph TD
  ChannelPresence["Presence"] --> PresenceModel["channels/types.ts: PresenceStatus"]
  PresenceModel --> SlackTypes["slack/types.ts: SlackPresenceCredentials"]
  SlackTypes --> SlackProvider["slack/provider.ts"]
  
  ChannelReachGrant["Reach Grant"] --> ReachService["agent-reach-service.ts"]
  ReachService --> SlackReachCard["slack/reach-card.ts"]
  
  ChannelIngestionDoor["Ingestion Door (Inbound Events)"] --> IngestionSvc["channel-ingestion-service.ts"]
  IngestionSvc --> AdapterRoutes["routes/channel-adapter.ts"]
  AdapterRoutes --> SlackDispatch["slack/dispatch.ts"]
  
  RotateOnUse["Rotate-on-Use"] --> SlackProvider
```

---

# Summary Table of Terms and Code References

| Term                   | Definition Summary                                                        | Representative Code Location(s)                                        |
| ---------------------- | -------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Gateway                | Rust HTTPS MITM proxy for agent requests with credential injection        | [apps/gateway/src/gateway.rs:103-106](), [apps/gateway/src/inject.rs]() |
| Sandbox                | Containerized isolated agent runtime with supervisor and harness          | Runner: [apps/runner/src], Supervisor: [apps/sandbox-supervisor/src]  |
| Presence               | Agent's identity and connection state on messaging platforms (Slack)      | [packages/api/src/services/channels/types.ts](), [slack/provider.ts]() |
| Reach Grant            | Permission allowing agent communication with external spaces or people    | [packages/api/src/services/channels/agent-reach-service.ts]()         |
| Ingestion Door         | API entrypoint for inbound messaging events                               | [packages/api/src/routes/channel-adapter.ts](), [channel-ingestion-service.ts]() |
| Rotate-on-Use          | Auto-rotate API tokens on each usage                                      | [packages/api/src/services/channels/providers/slack/provider.ts:33-70]() |
| Seam                   | Codebase boundary enforcing modularity and license separation              | [packages/api/src/licensing/ee-boundary.test.ts]()                    |
| Crossing Debt          | Violation of seam boundaries                                             | [packages/api/src/licensing/ee-boundary.test.ts]()                    |
| Edition                | Deployment flavor: cloud or self-host                                    | [packages/api/src/lib/env.ts:33-46]()                                 |
| BYOC                   | Bring Your Own Credentials for OAuth app integration                      | [packages/db/prisma/schema.prisma:16-83](), OAuth service files       |
| Turn                   | One conversational interaction step between user and agent               | [packages/db/prisma/schema.prisma:859-910](), [sandbox-supervisor/src/turn.rs]() |
| Due Work               | Agent work scheduled and ready to run                                    | [apps/runner/src/main.rs](), [packages/api/src/services/runner-service.ts]() |
| Installation Fingerprint| Unique hash representing agent env installed state                       | [apps/runner/src/fingerprint.rs]()                                    |
| Harness                | Runtime adapter interface handling turn execution                         | [packages/agent-protocol/src/harness.ts](), [sandbox-supervisor/src/harness.rs]() |
| jcode                  | The default harness runtime adapter inside sandbox                        | [apps/sandbox-supervisor/src/harness/jcode.rs](), [CHANGELOG.md:8]()  |
| KMS Envelope           | Envelope encryption contract for cloud KMS integration                    | [packages/api/src/lib/kms-envelope.ts]()                              |
| Hermetic Env           | Deterministic, isolated test environment setup                            | [packages/api/src/testing/hermetic-env.ts]()                          |

---

**Sources:**  
- [apps/gateway/src/gateway.rs]()  
- [apps/gateway/src/gateway/mitm.rs]()  
- [apps/gateway/src/connect.rs]()  
- [apps/gateway/src/inject.rs]()  
- [apps/gateway/src/forward.rs]()  
- [apps/gateway/src/apps.rs]()  
- [packages/db/prisma/schema.prisma]()  
- [.env.example]()  
- [packages/api/src/lib/env.ts]()  
- [packages/api/src/testing/hermetic-env.ts]()  
- [packages/api/src/services/channels/types.ts]()  
- [packages/api/src/services/channels/providers/slack/provider.ts]()  
- [packages/api/src/services/channels/providers/slack/reach-card.ts]()  
- [packages/api/src/services/channels/channel-ingestion-service.ts]()  
- [apps/runner/src]()  
- [apps/sandbox-supervisor/src]()  
- [packages/agent-protocol/src/harness.ts]()  
- [CHANGELOG.md]()