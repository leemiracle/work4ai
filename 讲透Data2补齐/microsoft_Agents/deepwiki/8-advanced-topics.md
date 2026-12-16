<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 8 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page serves as a high-level parent guide for advanced development concepts, protocol specifications, developer tooling, error handling, and repository automation for the Microsoft 365 Agents SDK. These topics assume familiarity with core agent building concepts [Building Agents](#2), security and authentication [Authentication and Authorization](#3), and deployment hosting [Deployment and Hosting](#4).

As a parent page, this section provides architectural overviews and references to detailed child pages. For implementation-specific code samples, see [Sample Applications](#6).

---

## 8.1 AI Integration Patterns

The SDK supports advanced AI integration models, enabling agents to leverage tools, produce structured outputs, report progress, and orchestrate complex agentic workflows across frameworks like Semantic Kernel, LangGraph, and the Agent Framework. 

For complete technical details, code examples, and architecture patterns, see [AI Integration Patterns](#8.1).

Sources: `[specs/activity/protocol-activity.md:1-45]()`

---

## 8.2 Activity Protocol Specification

The Activity Protocol defines the foundational message schemas, card definitions, transcripts, bot manifests, and TypeSpec definitions that govern communication between clients, channels, and agents.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserMessage["User Conversational Turn"]
        CardRendering["Interactive UI Card"]
    end

    subgraph "CodeEntitySpace"
        ProtocolActivity["specs/activity/protocol-activity.md<br/>ProtocolActivity"]
        ProtocolCards["specs/activity/protocol-cards.md<br/>ProtocolCards"]
        BotManifest["specs/manifest/bot-manifest.md<br/>BotManifest"]
        SchemaTests["specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs<br/>ValidateManifestSamplesAgainstSchemasAsync"]
    end

    UserMessage --> ProtocolActivity
    CardRendering --> ProtocolCards
    BotManifest --> SchemaTests
```

For complete protocol definitions, schema specifications, and validation rules, see [Activity Protocol Specification](#8.2).

Sources: `[specs/activity/protocol-activity.md:1-110](), [specs/manifest/bot-manifest.md:1-50](), [specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs:1-75]()`

---

## 8.3 Error Handling and Troubleshooting

Robust error handling ensures agents can recover from network partitions, token expirations, and invalid payload schemas. The SDK exposes standardized error references across .NET and JavaScript runtimes, along with diagnostic strategies for issue reporting and telemetry tracing.

For error code indices, troubleshooting playbooks, and debugging workflows, see [Error Handling and Troubleshooting](#8.3).

Sources: `[specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs:60-95]()`

---

## 8.4 Development Tools and Debugging

Local development of agents is accelerated through developer tooling such as the Agents Playground, Dev Tunnels, VS Code extensions, and enhanced task completion documentation.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LocalDevUI["Local Web UI Testing"]
        EndpointExposition["Exposing Local Port to Cloud"]
    end

    subgraph "CodeEntitySpace"
        PlaygroundTool["agents playground<br/>test-tool"]
        DevTunnelTool["dev tunnel<br/>devtunnels.ms"]
        SchemaValidation["SchemaValidation<br/>ValidateSchemaTests.cs"]
    end

    LocalDevUI --> PlaygroundTool
    EndpointExposition --> DevTunnelTool
    BotManifestDefinition --> SchemaValidation
```

For setup guides, playground usage, and debugging tips, see [Development Tools and Debugging](#8.4).

Sources: `[specs/manifest/schemas/SchemaManifestTests/SchemaManifestTests.csproj:1-25]()`

---

## 8.5 Agent Plugins and Skills

The agent-plugins ecosystem provides Claude plugin definitions and reusable `SKILL.md` skills across .NET, JavaScript, and Python. These packages simplify SDK usage, debugging, OpenTelemetry setup, and migration.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PluginMarketplace["Agent Plugins Marketplace"]
        SkillDocumentation["SKILL.md Guidance"]
    end

    subgraph "CodeEntitySpace"
        ManifestJson["specs/manifest/manifest.json<br/>Manifest Definition"]
        ExampleMan["specs/manifest/example.man<br/>Example Skill Manifest"]
        MigrationTests["ValidateSchemaTests.cs<br/>ValidateManifestSamplesAgainstSchemasUsingNewtonsoftSchemaAsync"]
    end

    PluginMarketplace --> ManifestJson
    SkillDocumentation --> ExampleMan
    ManifestJson --> MigrationTests
```

### 8.5.1 Migration Skills (Bot Framework → Agents SDK)
Specialized migration guides and code mapping references assist developers moving legacy Bot Framework `ActivityHandler` implementations to the modern Agents SDK structure.

For detailed skills catalogs, plugin definitions, and migration playbooks, see [Agent Plugins and Skills](#8.5).

Sources: `[specs/manifest/manifest.json:1-64](), [specs/manifest/example.man:1-48](), [specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs:77-96]()`

---

## 8.6 Teams Sample Sync Automation

Repository maintenance is streamlined via the `automation/teams-sample-sync` CLI tool, which handles session synchronization, planning guards, git operations, validation, reporting, and automated pull request publishing workflows.

For architecture of the sync pipeline and command usage, see [Teams Sample Sync Automation](#8.6).

Sources: `[specs/activity/protocol-cards.md:1-45]()`

---

## 8.7 Experimental Provisioning Scripts

Experimental Bicep templates and PowerShell helper scripts simplify the creation of Azure Bot resources, OAuth secure connections, and Managed Identities (MSI/FIC) configurations.

For infrastructure scripts and deployment guidance, see [Experimental Provisioning Scripts](#8.7).

Sources: `[specs/manifest/schemas/readme.md:1-19]()`

---

