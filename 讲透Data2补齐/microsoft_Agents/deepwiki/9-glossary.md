<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 9 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/validate-configuration-schema.yml](.github/workflows/validate-configuration-schema.yml)
- [README.md](README.md)
- [agent-plugins/CONTRIBUTING.md](agent-plugins/CONTRIBUTING.md)
- [agent-plugins/README.md](agent-plugins/README.md)
- [agent-plugins/agents-for-js/plugin.json](agent-plugins/agents-for-js/plugin.json)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md)
- [agent-plugins/agents-for-net/plugin.json](agent-plugins/agents-for-net/plugin.json)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md)
- [agent-plugins/agents-sdk-common/plugin.json](agent-plugins/agents-sdk-common/plugin.json)
- [samples/README.md](samples/README.md)
- [schema/.npmrc](schema/.npmrc)
- [schema/README.md](schema/README.md)
- [schema/agents-configuration.schema.json](schema/agents-configuration.schema.json)
- [schema/examples/host-and-authorization.json](schema/examples/host-and-authorization.json)
- [schema/examples/minimal.json](schema/examples/minimal.json)
- [schema/package-lock.json](schema/package-lock.json)
- [schema/package.json](schema/package.json)
- [schema/tests/configuration-schema.test.mjs](schema/tests/configuration-schema.test.mjs)
- [schema/tests/invalid/cases.json](schema/tests/invalid/cases.json)
- [specs/activity/protocol-activity.md](specs/activity/protocol-activity.md)
- [specs/activity/protocol-cards.md](specs/activity/protocol-cards.md)
- [specs/manifest/bot-manifest.md](specs/manifest/bot-manifest.md)
- [specs/manifest/example.man](specs/manifest/example.man)
- [specs/manifest/manifest.json](specs/manifest/manifest.json)
- [specs/manifest/schemas/SchemaManifestTests/SchemaManifestTests.csproj](specs/manifest/schemas/SchemaManifestTests/SchemaManifestTests.csproj)
- [specs/manifest/schemas/SchemaManifestTests/SchemaManifestTests.sln](specs/manifest/schemas/SchemaManifestTests/SchemaManifestTests.sln)
- [specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs](specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs)
- [specs/manifest/schemas/readme.md](specs/manifest/schemas/readme.md)

</details>



## Purpose and Scope

This page provides precise technical definitions for codebase-specific terms, protocol entities, configuration constructs, authentication components, and developer tooling used across the Microsoft 365 Agents SDK repository (`https://github.com/microsoft/Agents`). It serves as an authoritative reference for classes, configuration schemas, runtime data structures, and architectural patterns implemented in the .NET, JavaScript, and Python SDK packages.

---

## Protocol and Core SDK Entities

This section covers the core runtime objects and protocol specifications that govern how incoming conversational payloads are modeled, routed, and managed across channels.

### Activity
An application-level representation of a conversational action made by humans, automated software, or channels [specs/activity/protocol-activity.md:7-9()]. Activities encapsulate messages, typing indicators, reactions, conversation updates, and invoke payloads. Every activity contains a standard set of metadata fields such as `type`, `from`, `recipient`, `conversation`, and `serviceUrl` [specs/activity/protocol-activity.md:107-109()].

### AgentApplication
The primary high-level routing and lifecycle management class in the Agents SDK (`Microsoft.Agents.Builder` in .NET [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:21()] and `@microsoft/agents-hosting` in JavaScript [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md:19()]). `AgentApplication` registers event handlers for incoming message activities, turn events, and dialog dispatch.

### TurnContext
An encapsulation of all contextual information relevant to a single turn of a conversation [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md:19()]. It provides access to the incoming `Activity`, outgoing response methods (`SendActivityAsync`), conversation reference tracking, and turn-scoped caching.

### TurnState
A state container managed during activity execution that provides strongly-typed access to conversation state, user state, and transient turn-level variables [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md:19()].

### MemoryStorage
An in-memory implementation of the `IStorage` interface (`Microsoft.Agents.Storage.MemoryStorage` in .NET [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:23()]) used primarily for local development, unit testing, and ephemeral state persistence across turns.

### Adaptive Card
A platform-agnostic card format authored in JSON that UI hosts and chat clients render natively [specs/activity/protocol-activity.md:52()]. Adaptive Cards are included within an activity's `attachments` array to deliver rich interactive user interfaces across Microsoft Teams, Copilot Studio, and web clients.

```mermaid
graph TD
    sub5["Incoming Channel Request"] -->|HTTP POST /api/messages| sub6["AgentApplication"]
    sub6 -->|Creates| sub7["TurnContext"]
    sub6 -->|Initializes| sub8["TurnState"]
    sub7 -->|Processes Activity| sub9["Event Handlers / Dialogs"]
    sub8 -->|Persists State via| sub10["MemoryStorage"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for activity handling.*

Sources: [`specs/activity/protocol-activity.md`](../../specs/activity/protocol-activity.md), [`agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md`](../../agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md), [`agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md`](../../agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md)

---

## Authentication, Identity, and Configuration Routing

This section defines the security primitives, authorization validators, and connection mapping mechanisms used to secure agent endpoints and call downstream services.

### OBO (On-Behalf-Of)
An OAuth token exchange flow where an agent takes an incoming user bearer token and exchanges it for a downstream service token (e.g., Microsoft Graph) while preserving user identity [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md:116-118()].

### connectionsMap
A configuration array (`ConnectionsMap`) that maps incoming service URL patterns or audience claims to named connection settings [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:65-70(), agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md:55-58()]. The first matching entry determines which bot credential configuration is used to authenticate outbound service calls.

### Agent ID Blueprint
An architectural pattern and configuration profile that defines how an agent identifies itself using Microsoft Entra ID federated credentials, managed identities, or client secrets without hardcoding administrative secrets.

### OutboundHostValidator
A security component responsible for inspecting and validating outbound HTTP destination hosts against allowed enterprise domains and service endpoints before executing requests.

### AllowedCallers
A security configuration constraint that restricts which inbound caller tenant IDs or specific bot application IDs are permitted to invoke the agent's messaging endpoint.

```mermaid
graph TD
    sub11["Incoming HTTP Request"] -->|JWT Validation| sub12["AllowedCallers / TokenValidation"]
    sub12 -->|Inspects ServiceUrl & Claims| sub13["connectionsMap"]
    sub13 -->|Matches Connection Name| sub14["ServiceConnection / ClientSecret"]
    sub14 -->|Executes Downstream Call via| sub15["OutboundHostValidator"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for request authentication and routing.*

Sources: [`agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md`](../../agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md), [`agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md`](../../agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md)

---

## Hosting, Observability, and Advanced Integrations

This section outlines hosting environments, local testing tools, telemetry pipelines, and specialized integration patterns.

### Copilot Studio Client
A client library and sample pattern enabling agents built with the Microsoft 365 Agents SDK to integrate with Microsoft Copilot Studio as a skill or downstream agentic endpoint [README.md:83()].

### Agents Playground
A local developer workbench UI used to simulate channels, send test activities, inspect turn states, and debug agent execution loops without provisioning cloud resources [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:9()].

### Dev Tunnel
An Azure Dev Tunnels feature utilized during local development to expose a local agent port (e.g., port 3978) to the public internet with a secure HTTPS URL for cloud channel callback registration.

### OTLP (OpenTelemetry Protocol)
An open-standard telemetry protocol used by Agents SDK diagnostic exporters to stream distributed traces, metrics, and logs to observability backends.

### Aspire
.NET Aspire integration architecture providing distributed orchestration, health checks, and a unified dashboard for monitoring Agents SDK services, storage emulators, and endpoints.

### Named Pipe Agent
An inter-process communication integration pattern where the agent communicates with host applications or local containers via named pipes instead of standard HTTP transport.

### Sidecar
A deployment pattern where an auxiliary container (such as an Entra authentication or token-refresh sidecar) runs alongside the primary agent application container to handle identity operations.

Sources: [`README.md`](../../README.md), [`agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md`](../../agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md)

---

## Developer Ecosystem, Skills, and Production Readiness

This section defines repository-specific documentation formats and evaluation standards.

### SKILL.md
A Markdown documentation file containing YAML frontmatter trigger definitions and domain-specific coding instructions. AI coding assistants (such as Claude Code or GitHub Copilot CLI) load `SKILL.md` files dynamically when relevant packages are imported [README.md:30-34(), agent-plugins/CONTRIBUTING.md:33-44()].

### Readiness Matrix
A production assessment guideline and checklist used across language implementations to evaluate security hardening, configuration management, OpenTelemetry instrumentation, error handling, and deployment readiness [README.md:65()].

Sources: [`README.md`](../../README.md), [`agent-plugins/CONTRIBUTING.md`](../../agent-plugins/CONTRIBUTING.md)