# Page: Microsoft 365 Agents SDK Overview

# Microsoft 365 Agents SDK Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-configuration-schema.yml](.github/workflows/validate-configuration-schema.yml)
- [README.md](README.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-js/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-net/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-python/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-python/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [docs/README.md](docs/README.md)
- [samples/README.md](samples/README.md)
- [samples/dotnet/production-reference/README.md](samples/dotnet/production-reference/README.md)
- [samples/nodejs/production-reference/README.md](samples/nodejs/production-reference/README.md)
- [samples/python/production-reference/README.md](samples/python/production-reference/README.md)
- [samples/shared/production-reference/readiness-matrix.md](samples/shared/production-reference/readiness-matrix.md)
- [schema/.npmrc](schema/.npmrc)
- [schema/README.md](schema/README.md)
- [schema/agents-configuration.schema.json](schema/agents-configuration.schema.json)
- [schema/examples/host-and-authorization.json](schema/examples/host-and-authorization.json)
- [schema/examples/minimal.json](schema/examples/minimal.json)
- [schema/package-lock.json](schema/package-lock.json)
- [schema/package.json](schema/package.json)
- [schema/tests/configuration-schema.test.mjs](schema/tests/configuration-schema.test.mjs)
- [schema/tests/invalid/cases.json](schema/tests/invalid/cases.json)

</details>



## Purpose and Scope

This document provides a high-level overview of the Microsoft 365 Agents SDK repository (`https://github.com/microsoft/Agents`), introducing its multi-language SDK implementations, protocol specifications, agent plugins and skills, sample applications, schema tooling, and automation infrastructure. The SDK enables developers to build AI-agnostic conversational agents that deploy seamlessly across multiple channels such as Microsoft 365 Copilot, Microsoft Teams, and web applications.

As a parent page, this document outlines the fundamental structure and architecture of the repository. For deep technical details, refer to the following child pages:
- **Core Concepts**: [Core Concepts](#1.1) — Agent containers, channels, activities, turn context/state, and agentic patterns.
- **System Architecture**: [System Architecture](#1.2) — Layered architecture from protocol specifications through hosting packages to deployment channels.
- **SDK Language Implementations**: [SDK Language Implementations](#1.3) — Overview of .NET, JavaScript, and Python SDK packages and cross-language consistency.
- **Repository Layout and Contribution Workflow**: [Repository Layout and Contribution Workflow](#1.4) — Top-level directories (`samples/`, `specs/`, `schema/`, `agent-plugins/`, `automation/`, `experimental/`, `docs/`) and contribution standards.

Sources: [README.md:1-28](), [samples/README.md:1-9]()

---

## Core Concepts Overview

The Microsoft 365 Agents SDK centers around the `AgentApplication` container class, which manages incoming message and event activities, turn context, state persistence, and routing. Agents interact with users across various channels using a standardized activity protocol, maintaining conversation and user state via storage abstractions like `MemoryStorage` or durable blob stores. Developers retain the flexibility to incorporate any AI service or orchestration framework while relying on the SDK for lifecycle and channel protocol handling.

For complete definitions of agents, channels, activities, turn context/state, and agentic patterns, see [Core Concepts](#1.1).

Sources: [README.md:7-12]()

---

## System Architecture Overview

The SDK architecture is structured into clear layers, spanning low-level protocol specifications, core SDK hosting packages, language-specific runtime adapters (such as ASP.NET Core middleware, Express.js integration, and `aiohttp`), and external AI service integrations. 

Below is a diagram illustrating the mapping between natural language architectural concepts and the underlying code entities:

Diagram: System Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        Protocol["Protocol & Specifications"]
        Container["Agent Container"]
        Hosting["Language Hosting"]
        AI["AI Orchestration"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Specs["Protocol Definitions<br/>specs/activity/"]
        AppClass["AgentApplication Class<br/>Microsoft.Agents.Builder / agents-hosting"]
        HostPkg["Hosting Middleware<br/>Microsoft.Agents.Hosting.AspNetCore / Express / aiohttp"]
        AISvc["AI Services Integration<br/>Semantic Kernel / Azure AI / LangChain"]
    end

    Protocol --> Specs
    Container --> AppClass
    Hosting --> HostPkg
    AI --> AISvc
```

For detailed architectural layering, protocol specifications, and deployment boundaries, see [System Architecture](#1.2).

Sources: [README.md:1-12](), [docs/README.md:1-6]()

---

## SDK Language Implementations Overview

The Microsoft 365 Agents SDK provides first-class support for three major programming languages, maintained across dedicated repositories that share common protocol semantics and architectural patterns:
- **C# / .NET**: NuGet packages rooted under `Microsoft.Agents.*`, leveraging `Microsoft.Agents.Hosting.AspNetCore` and native dependency injection.
- **JavaScript / TypeScript**: npm packages under `@microsoft/agents-*`, built for Node.js with Express and TypeScript support.
- **Python**: PyPI packages under `agents-*`, utilizing asynchronous `aiohttp` hosting patterns.

For language-specific package structures, project layouts, and getting-started guides, see [SDK Language Implementations](#1.3).

Sources: [README.md:19-29]()

---

## Repository Layout and Contribution Workflow Overview

The repository is organized into distinct top-level directories to manage samples, specifications, tooling, and AI coding assistant plugins:
- `samples/`: Multi-language sample applications ranging from quickstarts to production-reference architectures.
- `specs/`: Canonical specifications for the Activity Protocol and related schemas.
- `schema/`: JSON schema tooling and validation tests for agent configuration (`agents-configuration.schema.json`).
- `agent-plugins/`: AI coding assistant plugins (`agents-sdk-common`, `agents-for-js`, `agents-for-net`, `agents-for-python`) containing deep SDK knowledge and provisioning skills.
- `automation/`: CLI tools and workflows for sample synchronization and CI validation.
- `experimental/`: Bicep scripts and helper utilities for Azure bot provisioning and Entra identity setup.
- `docs/`: Production readiness documentation and integration guides.

Contributions follow standard GitHub workflows, supported by automated configuration schema validation [/.github/workflows/validate-configuration-schema.yml](), issue templates, and `CODEOWNERS`. For complete details on directory mapping and contribution guidelines, see [Repository Layout and Contribution Workflow](#1.4).

Sources: [README.md:30-68](), [.github/workflows/validate-configuration-schema.yml:1-15]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/nodejs/quickstart/README.md](samples/nodejs/quickstart/README.md)
- [samples/nodejs/quickstart/env.TEMPLATE](samples/nodejs/quickstart/env.TEMPLATE)
- [samples/nodejs/quickstart/package-lock.json](samples/nodejs/quickstart/package-lock.json)
- [samples/nodejs/quickstart/package.json](samples/nodejs/quickstart/package.json)
- [samples/nodejs/quickstart/src/index.ts](samples/nodejs/quickstart/src/index.ts)
- [samples/nodejs/quickstart/tsconfig.json](samples/nodejs/quickstart/tsconfig.json)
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



This page defines the core technical concepts of the Microsoft 365 Agents SDK, including agent containers, the Activity Protocol, turn context and state management, storage options, and agentic patterns. For language-specific implementations, see [Node.js Development](#7.1), [.NET Development](#7.2), and [Python Development](#7.3). For detailed activity handling patterns, see [Activity Processing](#2.2).

## Purpose and Scope

The Microsoft 365 Agents SDK provides a unified programming model and runtime infrastructure for building conversational agents, bots, and AI assistants. It abstracts channel-specific communication protocols into a standardized activity stream, offers robust state and storage primitives, and supports multi-language implementations (.NET, Node.js, Python) while remaining entirely agnostic to the underlying AI service provider.

Sources: [samples/nodejs/quickstart/README.md:1-5](), [specs/activity/protocol-activity.md:40-52]()

## Agent Containers and Lifecycle

An agent container encapsulates the execution environment for an agent, managing incoming HTTP requests, routing activities, handling authentication, and orchestrating the execution lifecycle through the core `AgentApplication` class [samples/nodejs/quickstart/src/index.ts:23-26]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Conversational Space"]
        User["Human User / Client"]
        Channel["Channel / Router"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StartServer["startServer(agentApp)"]
        AgentApp["AgentApplication<ApplicationTurnState>"]
        ConvUpdate["onConversationUpdate()"]
        MsgHandler["onActivity(ActivityTypes.Message)"]
        Context["TurnContext"]
    end

    User -->|"Sends Message"| Channel
    Channel -->|"HTTP POST /api/messages"| StartServer
    StartServer --> AgentApp
    AgentApp -->|"Dispatches Update"| ConvUpdate
    AgentApp -->|"Dispatches Message"| MsgHandler
    MsgHandler -->|"Wraps Payload"| Context
```
*Figure 1: Bridging Natural Language conversational flows to `AgentApplication` and `TurnContext` code entities.*

Sources: [samples/nodejs/quickstart/src/index.ts:3-43]()

## Activity Protocol

The Activity Protocol defines the canonical schema for communication between clients, channels, and agents [specs/activity/protocol-activity.md:40-48](). An activity represents a discrete action or event, such as a user sending text, an agent responding with rich cards, or a typing indicator [specs/activity/protocol-activity.md:44]().

The core participants in the protocol are:
- **Clients**: Software that transmits and displays activities on behalf of users (e.g., Teams, WebChat, Test Tool) [specs/activity/protocol-activity.md:85]().
- **Channels**: Message routers and authoritative storage providers that forward activities between clients and agents [specs/activity/protocol-activity.md:80]().
- **Agents**: Automated services that process incoming activities and generate conversational responses [specs/activity/protocol-activity.md:83]().

### Activity Structure

Every activity conforms to a shared JSON schema implemented across SDK languages via types like `ActivityTypes` [samples/nodejs/quickstart/src/index.ts:6]().

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | Identifies the activity class (`message`, `conversationUpdate`, `event`, etc.) [specs/activity/protocol-activity.md:107]() |
| `id` | string | Unique identifier assigned by the channel [specs/activity/protocol-activity.md:107]() |
| `timestamp` | string | UTC timestamp of the activity transmission |
| `from` | object | Account metadata for the sender (`id`, `name`) [specs/activity/protocol-activity.md:109]() |
| `recipient` | object | Account metadata for the receiver [specs/activity/protocol-activity.md:109]() |
| `conversation` | object | Encapsulates the conversation identifier and scope |
| `text` | string | Plain-text content of a message activity |
| `attachments` | array | Rich content elements (Adaptive Cards, images, files) |

Sources: [specs/activity/protocol-activity.md:40-110]()

## Turn Context and State Management

The SDK manages conversation lifecycles via **Turns**. A turn encapsulates a single incoming activity received by the agent, the processing logic executed in response, and any outbound activities sent back to the channel.

- **`TurnContext`**: Provides access to the current activity, methods for sending replies (`context.sendActivity()`), and turn-specific services [samples/nodejs/quickstart/src/index.ts:30]().
- **`TurnState`**: Manages state properties scoped to conversations, users, or private agent storage [samples/nodejs/quickstart/src/index.ts:13]().

```mermaid
graph LR
    subgraph StateAndStorageSpace["State & Storage Code Space"]
        Storage["MemoryStorage"]
        App["AgentApplication<ApplicationTurnState>"]
        State["TurnState<ConversationState>"]
        Conv["state.conversation.count"]
    end

    App -->|"Initializes with"| Storage
    App -->|"Binds"| State
    State -->|"Reads/Writes"| Conv
    Conv -->|"Persists via"| Storage
```
*Figure 2: Storage and state management architecture showing `MemoryStorage` and `TurnState` interactions.*

### Storage Providers
To ensure state survives process restarts or multi-instance scaling, agents configure a storage provider conforming to the `IStorage` interface [samples/nodejs/quickstart/src/index.ts:15-19](). For local development, `MemoryStorage` is used [samples/nodejs/quickstart/src/index.ts:19](), while production deployments utilize distributed stores like Azure Cosmos DB or Blob Storage.

Sources: [samples/nodejs/quickstart/src/index.ts:4-41]()

## Technology-Agnostic AI Integration

The SDK is designed to be fully agnostic to AI frameworks and language models. Core messaging loops and activity dispatching operate independently of whether the agent executes simple rule-based echoes, advanced semantic search, or LLM-driven orchestration via frameworks like Semantic Kernel, LangChain, or Azure AI Foundry.

Sources: [samples/nodejs/quickstart/README.md:1-5]()

## Channel Deployment and Configuration

Agents interact with diverse channels (Microsoft Teams, M365 Copilot, WebChat, or Azure Bot Service) through unified configuration maps and connection settings [samples/nodejs/quickstart/README.md:70-96](). 

Configuration schemas define how tokens, application IDs, and service connections are routed:
- **`connections`**: Defines authentication parameters (`clientId`, `clientSecret`, `tenantId`) [samples/nodejs/quickstart/env.TEMPLATE:2-4]()
- **`connectionsMap`**: Maps target service URLs or callers to specific authentication configurations [samples/nodejs/quickstart/env.TEMPLATE:6-7]()

Sources: [samples/nodejs/quickstart/env.TEMPLATE:1-9](), [samples/nodejs/quickstart/README.md:70-96]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/README.md](samples/dotnet/README.md)
- [samples/dotnet/Samples.sln](samples/dotnet/Samples.sln)
- [samples/dotnet/cards/AspNetExtensions.cs](samples/dotnet/cards/AspNetExtensions.cs)
- [samples/dotnet/cards/CardMessages.cs](samples/dotnet/cards/CardMessages.cs)
- [samples/dotnet/cards/Cards.csproj](samples/dotnet/cards/Cards.csproj)
- [samples/dotnet/cards/CardsAgent.cs](samples/dotnet/cards/CardsAgent.cs)
- [samples/dotnet/cards/Program.cs](samples/dotnet/cards/Program.cs)
- [samples/dotnet/cards/Properties/launchSettings.json](samples/dotnet/cards/Properties/launchSettings.json)
- [samples/dotnet/cards/README.md](samples/dotnet/cards/README.md)
- [samples/dotnet/cards/Resources/adaptive_card.json](samples/dotnet/cards/Resources/adaptive_card.json)
- [samples/dotnet/cards/appManifest/color.png](samples/dotnet/cards/appManifest/color.png)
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

This document describes the overall system architecture of the Microsoft 365 Agents SDK, including its multi-language implementation strategy, core protocol specifications, and integration patterns with the Microsoft ecosystem. This covers foundational architectural decisions that enable technology-agnostic agent development across different programming languages and deployment targets.

Sources: [README.md:13-22](), [specs/activity/protocol-activity.md:1-10]()

---

## Multi-Language SDK Architecture

The Microsoft 365 Agents SDK employs a distributed architecture where a central specification repository defines common protocols and standards, while language-specific implementations provide native developer experiences.

```mermaid
graph TB
    subgraph "Central_Repository"
        CoreRepo["microsoft/Agents"]
        ActivityProtocol["specs/activity/protocol-activity.md"]
        ManifestSpec["specs/manifest/bot-manifest.md"]
    end
    
    subgraph "Language_Implementations"
        DotNetRepo["microsoft/Agents-for-net"]
        JSRepo["microsoft/Agents-for-js"]
        PythonRepo["microsoft/Agents-for-python"]
    end
    
    subgraph "Code_Entities"
        AgentAppClass["AgentApplication"]
        TurnContextClass["ITurnContext"]
        TurnStateClass["ITurnState"]
    end
    
    CoreRepo --> ActivityProtocol
    CoreRepo --> ManifestSpec
    ActivityProtocol --> DotNetRepo
    ActivityProtocol --> JSRepo
    ActivityProtocol --> PythonRepo
    
    DotNetRepo --> AgentAppClass
    DotNetRepo --> TurnContextClass
    DotNetRepo --> TurnStateClass
```

Sources: [README.md:13-22](), [specs/activity/protocol-activity.md:1-10]()

---

## Activity Protocol Foundation

The Activity Protocol serves as the core communication schema that enables interoperability between agents, channels, and clients across the entire ecosystem.

```mermaid
graph TB
    subgraph "Activity_Types"
        MessageActivity["ActivityTypes.Message"]
        ConversationUpdate["ActivityTypes.ConversationUpdate"]
    end
    
    subgraph "Code_Entities"
        CardMessagesClass["CardMessages.cs"]
        CardsAgentClass["CardsAgent.cs"]
        SendActivityMethod["SendActivityAsync"]
    end
    
    subgraph "Protocol_Participants"
        Agent["AgentApplication"]
        Channel["AzureBotService"]
        Client["WebChatClient"]
    end
    
    MessageActivity --> CardsAgentClass
    ConversationUpdate --> CardsAgentClass
    CardsAgentClass --> CardMessagesClass
    CardMessagesClass --> SendActivityMethod
    SendActivityMethod --> Channel
    Channel --> Client
```

Sources: [specs/activity/protocol-activity.md:115-180](), [samples/dotnet/cards/CardsAgent.cs:14-20]()

---

## Agent Container Architecture

Each agent implementation follows a container pattern that provides state management, storage capabilities, and activity processing infrastructure.

```mermaid
graph TB
    subgraph "Container_Layer"
        AgentApp["AgentApplication"]
        CardsAgentImpl["CardsAgent"]
        CardMsgs["CardMessages"]
    end
    
    subgraph "Methods_And_Routing"
        OnMsg["OnMessageAsync"]
        OnMember["OnMembersAddedAsync"]
        SendIntro["SendIntroCardAsync"]
    end
    
    AgentApp --> CardsAgentImpl
    CardsAgentImpl --> OnMsg
    CardsAgentImpl --> OnMember
    OnMember --> SendIntro
    OnMsg --> CardMsgs
```

Sources: [samples/dotnet/cards/CardsAgent.cs:14-87](), [samples/dotnet/cards/CardMessages.cs:16-35]()

---

## Microsoft Ecosystem Integration

The SDK integrates with multiple Microsoft services through standardized APIs and authentication patterns.

```mermaid
graph TB
    subgraph "Microsoft_Services"
        M365Copilot["M365 Copilot"]
        TeamsBot["Microsoft Teams"]
        CopilotStudio["Copilot Studio"]
    end
    
    subgraph "Auth_Components"
        JwtBearer["JwtBearerOptions"]
        AddAgentAuth["AddAgentAspNetAuthentication"]
        TokenVal["TokenValidationOptions"]
    end
    
    subgraph "Code_Implementation"
        AspNetExt["AspNetExtensions.cs"]
        CardsProj["Cards.csproj"]
    end
    
    AspNetExt --> AddAgentAuth
    AddAgentAuth --> TokenVal
    TokenVal --> JwtBearer
    CardsProj --> AspNetExt
```

Sources: [samples/dotnet/cards/AspNetExtensions.cs:42-106](), [samples/dotnet/cards/Cards.csproj:10-14]()

---

## Bot Manifest and Registration

The bot manifest format provides a standardized way to describe agent capabilities, authentication requirements, and deployment configurations.

```mermaid
graph TB
    subgraph "Manifest_Structure"
        ManifestRoot["manifest.json"]
        IdentityFields["msaAppId & endpoint"]
        ActionFields["actions & capabilities"]
    end
    
    subgraph "Schema_Tests"
        SchemaTestProj["SchemaManifestTests.csproj"]
        ValidateTest["ValidateSchemaTests.cs"]
    end
    
    SchemaTestProj --> ValidateTest
    ValidateTest --> ManifestRoot
    ManifestRoot --> IdentityFields
    ManifestRoot --> ActionFields
```

Sources: [specs/manifest/schemas/SchemaManifestTests/SchemaManifestTests.csproj:1-25]()

---

## Authentication Architecture

The SDK implements a comprehensive authentication system supporting both user and service authentication patterns via ASP.NET Core extensions.

```mermaid
graph TB
    subgraph "Authentication_Classes"
        AspNetExtClass["AspNetExtensions"]
        AddAuthMethod["AddAgentAspNetAuthentication"]
        IsBotIssuer["IsBotFrameworkIssuer"]
    end
    
    subgraph "Configuration_Models"
        TokenValOpts["TokenValidationOptions"]
        AuthConsts["AuthenticationConstants"]
    end
    
    AspNetExtClass --> AddAuthMethod
    AddAuthMethod --> TokenValOpts
    TokenValOpts --> IsBotIssuer
    IsBotIssuer --> AuthConsts
```

Sources: [samples/dotnet/cards/AspNetExtensions.cs:23-114]()

---

## Channel API Integration

The Channel API provides the transport layer for activity exchange between agents and Microsoft services, mapped directly through SDK hosting packages.

```mermaid
graph TB
    subgraph "Hosting_Packages"
        AspNetCoreHosting["Microsoft.Agents.Hosting.AspNetCore"]
        MsalAuthPackage["Microsoft.Agents.Authentication.Msal"]
    end
    
    subgraph "Endpoints"
        MessagesRoute["/api/messages"]
        LaunchConfig["launchSettings.json"]
    end
    
    AspNetCoreHosting --> MessagesRoute
    MsalAuthPackage --> AspNetCoreHosting
    LaunchConfig --> MessagesRoute
```

Sources: [samples/dotnet/cards/Cards.csproj:10-14](), [samples/dotnet/cards/Properties/launchSettings.json:1-12]()

---

## Development and Testing Infrastructure

The SDK provides comprehensive tooling for local development, testing, and continuous integration.

```mermaid
graph TB
    subgraph "Dev_Environment"
        DevTunnel["devtunnel host"]
        LaunchSettings["launchSettings.json"]
    end
    
    subgraph "Sample_Hosting"
        CardsApp["Cards.csproj"]
        ProgramMain["Program.cs"]
    end
    
    DevTunnel --> CardsApp
    LaunchSettings --> CardsApp
    CardsApp --> ProgramMain
```

Sources: [samples/dotnet/cards/README.md:15-45](), [samples/dotnet/cards/Cards.csproj:1-14]()

---

# Page: SDK Language Implementations

# SDK Language Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/README.md](samples/dotnet/README.md)
- [samples/dotnet/Samples.sln](samples/dotnet/Samples.sln)
- [samples/dotnet/cards/AspNetExtensions.cs](samples/dotnet/cards/AspNetExtensions.cs)
- [samples/dotnet/cards/CardMessages.cs](samples/dotnet/cards/CardMessages.cs)
- [samples/dotnet/cards/Cards.csproj](samples/dotnet/cards/Cards.csproj)
- [samples/dotnet/cards/CardsAgent.cs](samples/dotnet/cards/CardsAgent.cs)
- [samples/dotnet/cards/Program.cs](samples/dotnet/cards/Program.cs)
- [samples/dotnet/cards/Properties/launchSettings.json](samples/dotnet/cards/Properties/launchSettings.json)
- [samples/dotnet/cards/README.md](samples/dotnet/cards/README.md)
- [samples/dotnet/cards/Resources/adaptive_card.json](samples/dotnet/cards/Resources/adaptive_card.json)
- [samples/dotnet/cards/appManifest/color.png](samples/dotnet/cards/appManifest/color.png)
- [samples/dotnet/named-pipe-agent/MyAgent.cs](samples/dotnet/named-pipe-agent/MyAgent.cs)
- [samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj](samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj)
- [samples/dotnet/named-pipe-agent/Program.cs](samples/dotnet/named-pipe-agent/Program.cs)
- [samples/dotnet/named-pipe-agent/Properties/launchSettings.json](samples/dotnet/named-pipe-agent/Properties/launchSettings.json)
- [samples/dotnet/named-pipe-agent/README.md](samples/dotnet/named-pipe-agent/README.md)
- [samples/dotnet/named-pipe-agent/appsettings.json](samples/dotnet/named-pipe-agent/appsettings.json)
- [samples/nodejs/README.md](samples/nodejs/README.md)
- [samples/nodejs/azure-ai-streaming/README.md](samples/nodejs/azure-ai-streaming/README.md)
- [samples/nodejs/azure-ai-streaming/env.TEMPLATE](samples/nodejs/azure-ai-streaming/env.TEMPLATE)
- [samples/nodejs/azure-ai-streaming/src/index.ts](samples/nodejs/azure-ai-streaming/src/index.ts)
- [samples/nodejs/named-pipe-agent/README.md](samples/nodejs/named-pipe-agent/README.md)
- [samples/nodejs/named-pipe-agent/env.TEMPLATE](samples/nodejs/named-pipe-agent/env.TEMPLATE)
- [samples/nodejs/named-pipe-agent/package-lock.json](samples/nodejs/named-pipe-agent/package-lock.json)
- [samples/nodejs/named-pipe-agent/package.json](samples/nodejs/named-pipe-agent/package.json)
- [samples/python/README.md](samples/python/README.md)
- [samples/python/azure-ai-streaming/README.md](samples/python/azure-ai-streaming/README.md)
- [samples/python/azure-ai-streaming/env.TEMPLATE](samples/python/azure-ai-streaming/env.TEMPLATE)
- [samples/python/azure-ai-streaming/requirements.txt](samples/python/azure-ai-streaming/requirements.txt)
- [samples/python/azure-ai-streaming/src/agent.py](samples/python/azure-ai-streaming/src/agent.py)
- [samples/python/azure-ai-streaming/src/main.py](samples/python/azure-ai-streaming/src/main.py)
- [samples/python/azure-ai-streaming/src/start_server.py](samples/python/azure-ai-streaming/src/start_server.py)

</details>



## Purpose and Scope

This document describes the three language implementations of the Microsoft 365 Agents SDK: .NET, JavaScript/TypeScript, and Python. It explains the package structure, architectural patterns, and language-specific hosting approaches used by each implementation while maintaining protocol-level compatibility across samples [samples/dotnet/README.md:1-22](), [samples/nodejs/README.md:1-22](), [samples/python/README.md:1-20](). For information about overall system architecture, see [System Architecture](#1.2). For language-specific development guides, see [Node.js Development](#7.1), [.NET Development](#7.2), and [Python Development](#7.3).

Sources: [samples/dotnet/README.md:1-22](), [samples/nodejs/README.md:1-22](), [samples/python/README.md:1-20]()

## Architectural Consistency Across Languages

All three SDK implementations adhere to the same Activity Protocol specification and provide consistent abstractions for agent development while leveraging language-specific idioms and frameworks [samples/dotnet/README.md:1-22](), [samples/nodejs/README.md:1-22](), [samples/python/README.md:1-20]().

Title: Activity Protocol and Cross-Language SDK Consistency
```mermaid
graph TB
    subgraph "Protocol_Layer"
        PROTOCOL["Activity Protocol Specification<br/>17+ Activity Types<br/>Cards, Bot Manifest"]
    end
    
    subgraph "DotNet_Implementation"
        DOTNET_PKG["NuGet Packages<br/>Microsoft.Agents.*"]
        DOTNET_HOST["Microsoft.Agents.Hosting.AspNetCore"]
        DOTNET_AUTH["Microsoft.Agents.Authentication.Msal"]
        DOTNET_RUNTIME[".NET 8.0 Runtime<br/>AspNetCore Hosting"]
        
        DOTNET_PKG --> DOTNET_HOST
        DOTNET_PKG --> DOTNET_AUTH
        DOTNET_HOST --> DOTNET_RUNTIME
    end
    
    subgraph "JavaScript_Implementation"
        JS_ACTIVITY["@microsoft/agents-activity<br/>Activity Types + Zod Schemas"]
        JS_HOSTING["@microsoft/agents-hosting<br/>AgentApplication Core"]
        JS_EXPRESS["@microsoft/agents-hosting-express<br/>Express Integration"]
        JS_RUNTIME["Node.js 20+ Runtime<br/>Express Hosting"]
        
        JS_ACTIVITY --> JS_HOSTING
        JS_HOSTING --> JS_EXPRESS
        JS_EXPRESS --> JS_RUNTIME
    end
    
    subgraph "Python_Implementation"
        PY_ACTIVITY["microsoft_agents.activity<br/>Activity Types"]
        PY_HOSTING["microsoft_agents.hosting.core<br/>AgentApplication Core"]
        PY_AIOHTTP["microsoft_agents.hosting.aiohttp<br/>aiohttp Integration"]
        PY_RUNTIME["Python 3.10+ Runtime<br/>aiohttp Hosting"]
        
        PY_ACTIVITY --> PY_HOSTING
        PY_HOSTING --> PY_AIOHTTP
        PY_AIOHTTP --> PY_RUNTIME
    end
    
    PROTOCOL -.-> DOTNET_PKG
    PROTOCOL -.-> JS_ACTIVITY
    PROTOCOL -.-> PY_ACTIVITY
```

Sources: [samples/nodejs/named-pipe-agent/package.json:10-28](), [samples/dotnet/cards/Cards.csproj:10-14](), [samples/python/azure-ai-streaming/src/agent.py:12-28]()

### Common Architectural Layers

All implementations provide a layered architecture with separation of concerns:

| Layer | .NET | JavaScript | Python | Purpose |
|-------|------|------------|--------|---------|
| **Activity Protocol** | `Microsoft.Agents.Activity` | `@microsoft/agents-activity` | `microsoft_agents.activity` | Activity types, validation, schemas |
| **Core Hosting** | `Microsoft.Agents.Hosting` | `@microsoft/agents-hosting` | `microsoft_agents.hosting.core` | AgentApplication, TurnContext, state management |
| **Web Framework** | `Microsoft.Agents.Hosting.AspNetCore` | `@microsoft/agents-hosting` | `microsoft_agents.hosting.aiohttp` | HTTP server integration |
| **Authentication** | `Microsoft.Agents.Authentication.Msal` | MSAL integrated in hosting | `microsoft_agents.authentication.msal` | OAuth, MSAL, token management |
| **Extensions** | Various packages | `@microsoft/agents-hosting-dialogs` | `microsoft_agents.copilotstudio.client` | Dialogs, Copilot Studio client |

Sources: [samples/dotnet/cards/Cards.csproj:10-14](), [samples/nodejs/named-pipe-agent/package.json:16-19](), [samples/python/azure-ai-streaming/src/agent.py:12-28]()

## .NET SDK Structure

The .NET implementation targets .NET 8.0 and uses AspNetCore for hosting [samples/dotnet/cards/Cards.csproj:4-13](). Packages are distributed via NuGet with the `Microsoft.Agents.*` namespace [samples/dotnet/cards/Cards.csproj:11-12]().

Title: .NET SDK Package Dependencies
```mermaid
graph LR
    subgraph "Core_Packages"
        CORE["Microsoft.Agents.Hosting.AspNetCore"]
        AUTH["Microsoft.Agents.Authentication.Msal"]
    end
    
    subgraph "Solution_Structure"
        SLN["Samples.sln<br/>Projects: QuickStart, Cards, Otel"]
    end
    
    SLN --> CORE
    CORE --> AUTH
```

Sources: [samples/dotnet/Samples.sln:5-45](), [samples/dotnet/cards/Cards.csproj:10-14]()

### .NET Hosting Configuration

The .NET SDK uses AspNetCore's dependency injection and configuration system, integrating with middleware pipelines for request processing and authentication validation [samples/dotnet/cards/Cards.csproj:1-14]().

Sources: [samples/dotnet/cards/Cards.csproj:1-14]()

## JavaScript/TypeScript SDK Structure

The JavaScript implementation uses TypeScript and npm packages under the `@microsoft` scope [samples/nodejs/named-pipe-agent/package.json:16-19](). It requires Node.js 20 or higher [samples/nodejs/named-pipe-agent/package.json:19-21]().

Title: JavaScript SDK Package and Module Structure
```mermaid
graph TB
    subgraph "Core_Packages"
        ACTIVITY["@microsoft/agents-activity<br/>Activity types, Zod schemas"]
        HOSTING["@microsoft/agents-hosting<br/>AgentApplication, TurnContext"]
    end
    
    subgraph "Hosting_Extensions"
        NAMEDPIPES["@microsoft/agents-hosting-directline-namedpipes<br/>Named pipe integration"]
    end
    
    ACTIVITY --> HOSTING
    HOSTING --> NAMEDPIPES
```

Sources: [samples/nodejs/named-pipe-agent/package.json:16-19](), [samples/nodejs/named-pipe-agent/package-lock.json:85-129]()

### TypeScript and Zod Validation

The JavaScript SDK uses Zod for runtime type validation of Activity Protocol messages via `@microsoft/agents-activity` [samples/nodejs/named-pipe-agent/package-lock.json:85-96]().

Sources: [samples/nodejs/named-pipe-agent/package-lock.json:85-96]()

## Python SDK Structure

The Python implementation uses packages under the `microsoft_agents` namespace and requires Python 3.10 or later [samples/python/README.md:7](), [samples/python/README.md:23-50](). It uses `aiohttp` for async HTTP handling [samples/python/azure-ai-streaming/src/agent.py:12-21]().

Title: Python SDK Hosting and Core Architecture
```mermaid
graph TB
    subgraph "Python_Core"
        PY_ACTIVITY["microsoft_agents.activity<br/>Activity Types"]
        PY_HOSTING["microsoft_agents.hosting.core<br/>AgentApplication, TurnContext, MemoryStorage"]
    end
    
    subgraph "Python_Hosting"
        PY_AIOHTTP["microsoft_agents.hosting.aiohttp<br/>CloudAdapter"]
        PY_MSAL["microsoft_agents.authentication.msal<br/>MsalConnectionManager"]
    end
    
    PY_ACTIVITY --> PY_HOSTING
    PY_HOSTING --> PY_AIOHTTP
    PY_HOSTING --> PY_MSAL
```

Sources: [samples/python/README.md:27-50](), [samples/python/azure-ai-streaming/src/agent.py:12-28]()

### Async/Await Pattern

Python SDK uses `asyncio` and async/await throughout for non-blocking I/O operations in agent event handlers [samples/python/azure-ai-streaming/src/agent.py:4-145]().

Sources: [samples/python/azure-ai-streaming/src/agent.py:4-145]()

## Implementation Patterns Across Languages

### AgentApplication Pattern

All three implementations use a central `AgentApplication` class for registering event handlers, maintaining consistent patterns across .NET, JavaScript, and Python [samples/dotnet/Samples.sln:5-45](), [samples/nodejs/README.md:1-22](), [samples/python/azure-ai-streaming/src/agent.py:48-50]().

Title: Cross-Language AgentApplication Data Flow
```mermaid
graph TB
    subgraph "Incoming_Request"
        HTTP["HTTP POST /api/messages"]
    end
    
    subgraph "Core_Dispatcher"
        ADAPTER["CloudAdapter / Middleware"]
        APP["AgentApplication<br/>TurnContext & TurnState"]
    end
    
    subgraph "Event_Handlers"
        MSG["on_message / OnMessage"]
        MEMBER["on_members_added / OnMembersAdded"]
    end
    
    HTTP --> ADAPTER
    ADAPTER --> APP
    APP --> MSG
    APP --> MEMBER
```

Sources: [samples/dotnet/Samples.sln:5-45](), [samples/python/azure-ai-streaming/src/agent.py:48-108]()

## Version Requirements and Runtime Compatibility

### Language Runtime Requirements

| Language | Minimum Version | Recommended | Notes |
|----------|----------------|-------------|-------|
| **.NET** | .NET 8.0 | .NET 8.0 | Uses modern C# features, nullable reference types [samples/dotnet/cards/Cards.csproj:4-7]() |
| **JavaScript** | Node.js 20.0.0 | Node.js 22+ | Requires ES modules support [samples/nodejs/named-pipe-agent/package.json:5-26]() |
| **Python** | Python 3.10 | Python 3.11+ | Uses async/await, type hints [samples/python/README.md:7]() |

Sources: [samples/dotnet/cards/Cards.csproj:4-7](), [samples/nodejs/named-pipe-agent/package.json:5-26](), [samples/python/README.md:7]()

---

# Page: Repository Layout and Contribution Workflow

# Repository Layout and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md](.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md](.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md)
- [.gitignore](.gitignore)
- [CODEOWNERS](CODEOWNERS)
- [eslint.config.js](eslint.config.js)

</details>



The purpose of this page is to map the top-level repository structure of the Microsoft 365 Agents SDK (`microsoft/Agents`), including core directories (`samples`, `specs`, `schema`, `agent-plugins`, `automation`, `experimental`, `docs`), and detail the repository governance artifacts such as issue templates, code ownership (`CODEOWNERS`), and linting configurations.

---

## Top-Level Directory Mapping

The repository organizes its multi-language SDK implementations, protocol specifications, shared JSON schemas, plugins, automation CLIs, and experimental infrastructure into distinct top-level directories:

* `samples/`: Contains multi-language sample applications demonstrating core hosting, authentication, integration, and streaming features across .NET, Node.js, and Python.
* `specs/`: Houses canonical protocol specifications and TypeSpec definitions for activity processing.
* `schema/`: Stores JSON schema definitions (such as the canonical `agents-configuration` schema) used for configuration validation and test harnesses.
* `agent-plugins/`: Marketplace and plugin definitions, including Claude plugin definitions and `SKILL.md` skill files for .NET, JavaScript, and Python.
* `automation/`: Repository automation tools, including the `teams-sample-sync` CLI for synchronizing samples, validation, and PR publishing.
* `experimental/`: Experimental provisioning scripts, Bicep templates, and PowerShell helpers for creating Azure Bots, OAuth connections, and identity setups.
* `docs/`: Technical documentation and wiki references.

```mermaid
title "Directory Layout to Code Entity Mapping"
graph TD
    Root["microsoft/Agents Root"] --> Samples["samples/"]
    Root --> Specs["specs/"]
    Root --> Schema["schema/"]
    Root --> AgentPlugins["agent-plugins/"]
    Root --> Automation["automation/"]
    Root --> Experimental["experimental/"]
    Root --> Governance["Governance Files"]
    Governance --> Lint["eslint.config.js"]
    Governance --> Owner["CODEOWNERS"]
    Governance --> Templates[".github/ISSUE_TEMPLATE/"]
```

Sources: `eslint.config.js:1-4`, `CODEOWNERS:1-6`, `.github/ISSUE_TEMPLATE/bug_report.md:1-43`

---

## Code Ownership and Governance

Repository governance is managed through standard GitHub metadata files located at the repository root. The `CODEOWNERS` file establishes automatic review requirements and team mappings for pull requests.

Global ownership is delegated to the `@microsoft/agents-sdk` GitHub team as a fallback rule for any files not matched by more specific path patterns:

```text
* @microsoft/agents-sdk
```

Sources: `CODEOWNERS:1-6`

---

## Code Quality and Linting

Code style and static analysis for TypeScript/JavaScript assets in the repository are governed by `eslint.config.js`. The configuration integrates `neostandard` with TypeScript parsing support and defines exclusion rules for build artifacts and dependency directories.

The linter explicitly targets TypeScript files (`ts: true`) while ignoring local package dependencies and distribution outputs (`node_modules`, `**/dist/**`) [eslint.config.js:1-3]().

```mermaid
title "Linting and Code Quality Enforcement"
graph TD
    Source["TypeScript Source Code"] --> Linter["neostandard (eslint.config.js)"]
    Linter --> IgnoreRule["Ignore: node_modules and **/dist/**"]
    Linter --> TypeCheck["TypeScript AST Parsing (ts: true)"]
```

Sources: `eslint.config.js:1-4`

---

## Contribution Workflow and Issue Templates

To maintain structured channels for community feedback, bug reports, and specification change requests, the repository provides pre-defined issue templates under `.github/ISSUE_TEMPLATE/`.

### Bug Reports
Bug reports capture structured diagnostic information, including target programming language and SDK package version, hosting environment (Cloud/On-Prem, AppServices, Containers), client application type (Microsoft Teams, WebChat), and runtime version details [.github/ISSUE_TEMPLATE/bug_report.md:1-42]().

### Feature Requests
Feature requests provide a structured layout for describing user problems, proposed solutions, and alternative approaches [.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md:1-20]().

### Activity Protocol Spec Changes
Spec change requests allow contributors to propose modifications or additions to the core Activity Protocol specifications under the `Specs` label [.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md:1-8]().

```mermaid
title "Contribution and Issue Submission Workflow"
graph TD
    User["Contributor / Developer"] --> NewIssue["Create GitHub Issue"]
    NewIssue --> BugTpl["bug_report.md"]
    NewIssue --> FeatTpl["feature-request-for-agent-sdk.md"]
    NewIssue --> SpecTpl["activity-protocol-spec-change-request.md"]
    BugTpl --> Triage["Triage Label Assigned"]
    FeatTpl --> Triage
    SpecTpl --> SpecLabel["Specs & Triage Labels Assigned"]
```

Sources: `.github/ISSUE_TEMPLATE/bug_report.md:1-43`, `.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md:1-21`, `.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md:1-8`

---

# Page: Building Agents

# Building Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/nodejs/quickstart/README.md](samples/nodejs/quickstart/README.md)
- [samples/nodejs/quickstart/env.TEMPLATE](samples/nodejs/quickstart/env.TEMPLATE)
- [samples/nodejs/quickstart/package-lock.json](samples/nodejs/quickstart/package-lock.json)
- [samples/nodejs/quickstart/package.json](samples/nodejs/quickstart/package.json)
- [samples/nodejs/quickstart/src/index.ts](samples/nodejs/quickstart/src/index.ts)
- [samples/nodejs/quickstart/tsconfig.json](samples/nodejs/quickstart/tsconfig.json)

</details>



This section provides a high-level overview of creating and configuring agents using the Microsoft 365 Agents SDK across .NET, Node.js, and Python. It covers initializing the core application container, processing incoming activities, managing turn state, rendering messages and rich cards, streaming AI responses, orchestrating multi-turn dialogs, and sending proactive messaging patterns.

As a parent page, this document summarizes key concepts and links to detailed child pages for each sub-topic.

---

## 2.1 AgentApplication Class

The `AgentApplication` class serves as the primary container for agent logic, route registration, and middleware configuration across all supported languages [samples/nodejs/quickstart/src/index.ts:23](). It manages the request-response lifecycle when processing inbound Bot Framework activities received via HTTP endpoints [samples/nodejs/quickstart/src/index.ts:43]().

For detailed initialization patterns, language-specific project configurations, and route/handler registrations across .NET, Node, and Python, see [AgentApplication Class](#2.1).

Diagram: AgentApplication Initialization and Routing
```mermaid
graph TB
    subgraph "Code Entity Space"
        AgentApp["AgentApplication"]
        MemoryStorage["MemoryStorage"]
        TurnContext["TurnContext"]
        StartServer["startServer"]
    end
    
    subgraph "Natural Language Space"
        ContainerSetup["Initialize Agent Container"]
        StorageRegistration["Register Storage Provider"]
        EventRouting["Register Activity Handlers"]
        Hosting["Start Web Server"]
    end
    
    ContainerSetup --> AgentApp
    StorageRegistration --> MemoryStorage
    MemoryStorage --> AgentApp
    EventRouting --> TurnContext
    TurnContext --> AgentApp
    Hosting --> StartServer
    StartServer --> AgentApp
```
Sources: [samples/nodejs/quickstart/src/index.ts:19-43]()

---

## 2.2 Activity Processing

Agents interact with users and channels through the Activity Protocol [samples/nodejs/quickstart/src/index.ts:34](). Incoming activities such as messages, conversation updates (`membersAdded`), and typing indicators are dispatched to registered event handlers using strongly-typed activity types (`ActivityTypes.Message`) [samples/nodejs/quickstart/src/index.ts:34]().

For deep dives into activity protocol types, incoming payload inspection, and custom event handler registration, see [Activity Processing](#2.2).

Diagram: Activity Processing Flow
```mermaid
graph TB
    subgraph "Code Entity Space"
        ActivityTypes["ActivityTypes"]
        OnActivity["onActivity"]
        TurnContext["TurnContext"]
    end
    
    subgraph "Natural Language Space"
        IncomingActivity["Receive Incoming Activity"]
        TypeResolution["Resolve Activity Type"]
        HandlerDispatch["Dispatch to Handler"]
    end
    
    IncomingActivity --> ActivityTypes
    TypeResolution --> OnActivity
    OnActivity --> TurnContext
    TurnContext --> HandlerDispatch
```
Sources: [samples/nodejs/quickstart/src/index.ts:29-41]()

---

## 2.3 Managing State

State management in the Microsoft 365 Agents SDK revolves around `TurnState`, which aggregates conversation state, user state, and private state across turns [samples/nodejs/quickstart/src/index.ts:10](). Developers can utilize `MemoryStorage` for local development or plug in persistent storage backends to ensure state survives instance restarts and functions correctly in clustered deployments [samples/nodejs/quickstart/src/index.ts:15-19]().

For comprehensive guides on state property accessors, `TurnState`, and persistent storage configuration, see [Managing State](#2.3).

Sources: [samples/nodejs/quickstart/src/index.ts:10-26]()

---

## 2.4 Creating Messages and Cards

Agents communicate back to users by sending text messages, Adaptive Cards, and rich UI elements like Hero, Receipt, or Video cards using helper utilities [samples/nodejs/quickstart/src/index.ts:30](). These response builders ensure cross-channel compatibility across Microsoft Teams, WebChat, and other Bot Framework channels.

For examples and specifications on constructing text outputs, Adaptive Cards, and rich cards across .NET, Node, and Python, see [Creating Messages and Cards](#2.4).

Sources: [samples/nodejs/quickstart/src/index.ts:30]()

---

## 2.5 Streaming Responses

Streaming architectures enable real-time AI response delivery, allowing agents to stream token chunks progressively back to the user interface [samples/nodejs/quickstart/README.md:3](). This includes informative updates, progress reporting, and feedback loops to enhance perceived responsiveness during long-running generative tasks.

For architectural patterns and implementation details on real-time streaming responses, see [Streaming Responses](#2.5).

Sources: [samples/nodejs/quickstart/README.md:3]()

---

## 2.6 Multi-turn Dialogs

Multi-turn conversations often require structured dialog flows, state checkpointing, and nested prompt handling. The SDK's dialog libraries and pattern implementations help developers manage complex state machines and guided conversational workflows.

For guidance on multi-turn patterns, dialog libraries, and checkpointing state, see [Multi-turn Dialogs](#2.6).

Sources: [samples/nodejs/quickstart/README.md:5]()

---

## 2.7 Proactive Messaging

Proactive messaging patterns allow agents to initiate communication or send unsolicited notifications to users outside of an active conversational turn by storing and retrieving conversation references.

For implementation details on storing conversation references and triggering notifications, see [Proactive Messaging](#2.7).

Sources: [samples/nodejs/quickstart/README.md:3]()

---

# Page: AgentApplication Class

# AgentApplication Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/cd-samples.yml](.github/workflows/cd-samples.yml)
- [.github/workflows/pullrequestlabeler-trigger.yml](.github/workflows/pullrequestlabeler-trigger.yml)
- [.github/workflows/pullrequestlabeler.yml](.github/workflows/pullrequestlabeler.yml)
- [samples/dotnet/entra-agent-id-sidecar/.dockerignore](samples/dotnet/entra-agent-id-sidecar/.dockerignore)
- [samples/dotnet/entra-agent-id-sidecar/.gitignore](samples/dotnet/entra-agent-id-sidecar/.gitignore)
- [samples/dotnet/entra-agent-id-sidecar/CallerCard.cs](samples/dotnet/entra-agent-id-sidecar/CallerCard.cs)
- [samples/dotnet/entra-agent-id-sidecar/Dockerfile](samples/dotnet/entra-agent-id-sidecar/Dockerfile)
- [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs](samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs)
- [samples/dotnet/entra-agent-id-sidecar/Program.cs](samples/dotnet/entra-agent-id-sidecar/Program.cs)
- [samples/nodejs/quickstart/README.md](samples/nodejs/quickstart/README.md)
- [samples/nodejs/quickstart/env.TEMPLATE](samples/nodejs/quickstart/env.TEMPLATE)
- [samples/nodejs/quickstart/package-lock.json](samples/nodejs/quickstart/package-lock.json)
- [samples/nodejs/quickstart/package.json](samples/nodejs/quickstart/package.json)
- [samples/nodejs/quickstart/src/index.ts](samples/nodejs/quickstart/src/index.ts)
- [samples/nodejs/quickstart/tsconfig.json](samples/nodejs/quickstart/tsconfig.json)
- [samples/python/quickstart/src/agent.py](samples/python/quickstart/src/agent.py)

</details>



The `AgentApplication` class is the central orchestration point for building conversational agents using the Microsoft 365 Agents SDK. It provides the core framework for processing activities, managing state, handling authentication, and routing messages.

For activity processing patterns, see page [2.2](). For state management, see page [2.3](). For authentication, see section [3]().

## Overview

`AgentApplication` serves as the primary entry point for agent functionality across Node.js, .NET, and Python. It coordinates the agent lifecycle including initialization, activity routing, middleware execution, and response generation.

**AgentApplication Core Components**
```mermaid
graph TB
    AgentApp["AgentApplication"]
    
    AgentApp --> Storage["storage: IStorage"]
    AgentApp --> Adapter["adapter: CloudAdapter"]
    AgentApp --> Auth["authorization: Authorization"]
    AgentApp --> FileDownloaders["fileDownloaders: AttachmentDownloader[]"]
    
    AgentApp --> onActivity["onActivity(type, handler, authHandlers?)"]
    AgentApp --> onMessage["onMessage(route, handler, authHandlers?)"]
    AgentApp --> onConversationUpdate["onConversationUpdate(event, handler)"]
    
    Storage --> MemoryStorage["MemoryStorage"]
    
    Adapter --> CloudAdapter1["CloudAdapter"]
```

Sources: [samples/nodejs/quickstart/src/index.ts:23-26](), [samples/python/quickstart/src/agent.py:31-38]()

## Class Instantiation Patterns

### Node.js Direct Instantiation

The simplest Node.js pattern creates `AgentApplication` directly with options and `MemoryStorage`:

```typescript
const agentApp = new AgentApplication<ApplicationTurnState>({
  storage,
  fileDownloaders: [downloader]
})
```

Sources: [samples/nodejs/quickstart/src/index.ts:19-26]()

### Python Component Assembly Pattern

Python requires explicit assembly of components (`MemoryStorage`, `MsalConnectionManager`, `CloudAdapter`, `Authorization`) before instantiating `AgentApplication`:

```python
STORAGE = MemoryStorage()
CONNECTION_MANAGER = MsalConnectionManager(**agents_sdk_config)
ADAPTER = CloudAdapter(connection_manager=CONNECTION_MANAGER)
AUTHORIZATION = Authorization(STORAGE, CONNECTION_MANAGER, **agents_sdk_config)

AGENT_APP = AgentApplication[TurnState](
    storage=STORAGE, 
    adapter=ADAPTER, 
    authorization=AUTHORIZATION, 
    **agents_sdk_config
)
```

Sources: [samples/python/quickstart/src/agent.py:25-33]()

## Configuration Options

### Node.js AgentApplicationOptions

`AgentApplication` accepts an options object mapping storage, downloaders, authorization, and adapters.

**AgentApplicationOptions Type Structure**
```mermaid
graph TD
    Options["AgentApplicationOptions<TState>"]
    
    Options --> storage["storage?: IStorage"]
    Options --> fileDownloaders["fileDownloaders?: IFileDownloader[]"]
    Options --> authorization["authorization?: AuthorizationConfig"]
    Options --> adapter["adapter?: CloudAdapter"]
    
    storage --> MemoryStorage["MemoryStorage"]
    fileDownloaders --> AttachmentDownloader["AttachmentDownloader"]
```

Sources: [samples/nodejs/quickstart/src/index.ts:23-26]()

### Python Configuration Dictionary

Python uses keyword arguments unpacked from configuration loaded via `load_configuration_from_env`:

```python
agents_sdk_config = load_configuration_from_env(environ)

AGENT_APP = AgentApplication[TurnState](
    storage=STORAGE,
    adapter=ADAPTER,
    authorization=AUTHORIZATION,
    **agents_sdk_config
)
```

Sources: [samples/python/quickstart/src/agent.py:20-33]()

## Event Handler Registration

### Node.js Handler Methods

Node.js provides methods like `onConversationUpdate`, `onActivity`, and `onMessage` on `AgentApplication`.

**Handler Registration Methods**
```mermaid
graph TD
    AgentApp["AgentApplication"]
    
    AgentApp --> onActivity["onActivity(activityType, handler, authHandlers?)"]
    AgentApp --> onMessage["onMessage(route, handler, authHandlers?)"]
    AgentApp --> onConversationUpdate["onConversationUpdate(event, handler)"]
    
    onActivity --> ActivityTypesMessage["ActivityTypes.Message"]
    
    onConversationUpdate --> MembersAdded["'membersAdded'"]
```

**Example: Activity Handler Registration**
```typescript
agentApp.onConversationUpdate('membersAdded', async (context: TurnContext, state: ApplicationTurnState) => {
  await context.sendActivity('Hello and Welcome!')
})

agentApp.onActivity(ActivityTypes.Message, async (context: TurnContext, state: ApplicationTurnState) => {
  let count = state.conversation.count ?? 0
  state.conversation.count = ++count
  await context.sendActivity(`[${count}] You said: ${context.activity.text}`)
})
```

Sources: [samples/nodejs/quickstart/src/index.ts:29-41]()

### Python Decorator Pattern

Python uses decorators on `AGENT_APP` to register handlers for activities, messages, and conversation updates.

**Decorator-Based Handler Registration**
```mermaid
graph TD
    Decorators["Python Decorators"]
    
    Decorators --> message["@AGENT_APP.message(pattern)"]
    Decorators --> activity["@AGENT_APP.activity(type)"]
    Decorators --> conversation["@AGENT_APP.conversation_update(event)"]
    
    message --> RegexPattern["re.compile(r'^hello$')"]
    activity --> ActivityType["'message'"]
    conversation --> Event["'membersAdded'"]
```

**Example: Decorator-Based Registration**
```python
@AGENT_APP.conversation_update("membersAdded")
async def on_members_added(context: TurnContext, _state: TurnState):
    await context.send_activity("Welcome to the empty agent!")
    return True

@AGENT_APP.message(re.compile(r"^hello$"))
async def on_hello(context: TurnContext, _state: TurnState):
    await context.send_activity("Hello!")

@AGENT_APP.activity("message")
async def on_message(context: TurnContext, _state: TurnState):
    await context.send_activity(f"you said: {context.activity.text}")
```

Sources: [samples/python/quickstart/src/agent.py:36-53]()

## Handler Execution Flow

### Activity Processing Pipeline (Code Entity Bridge)

The following diagram maps natural language activity flow to code entities in `AgentApplication` and `TurnContext`.

```mermaid
graph TD
    Incoming["Incoming Activity HTTP POST"] --> CloudAdapter["CloudAdapter.processActivity()"]
    CloudAdapter --> AgentApp["AgentApplication.run()"]
    
    AgentApp --> LoadState["Load TurnState from MemoryStorage"]
    LoadState --> MatchRoute["Route Matching"]
    
    MatchRoute -->|ConversationUpdate| ConvHandler["onConversationUpdate('membersAdded')"]
    MatchRoute -->|Message Activity| MsgHandler["onActivity(ActivityTypes.Message)"]
    
    ConvHandler --> SendAct1["TurnContext.sendActivity()"]
    MsgHandler --> UpdateState["Modify TurnState.conversation"]
    UpdateState --> SendAct2["TurnContext.sendActivity()"]
    
    SendAct1 --> SaveState["Save TurnState to MemoryStorage"]
    SendAct2 --> SaveState
    SaveState --> Response["HTTP 200 Response"]
```

Sources: [samples/nodejs/quickstart/src/index.ts:29-41](), [samples/python/quickstart/src/agent.py:36-53]()

## TurnState and Type Safety

### Type Parameters

`AgentApplication` supports generic type parameters for custom conversation state (`TurnState<T>`).

**Node.js TurnState Typing**
```typescript
interface ConversationState {
  count: number;
}
type ApplicationTurnState = TurnState<ConversationState>

const agentApp = new AgentApplication<ApplicationTurnState>({
  storage,
  fileDownloaders: [downloader]
})
```

Sources: [samples/nodejs/quickstart/src/index.ts:10-26]()

### State Lifecycle in Handlers

```mermaid
graph LR
    Before["Incoming Request"] --> Load["Load State from Storage"]
    Load --> Exec["Handler Execution (context, state)"]
    Exec --> Modify["Mutate state.conversation"]
    Modify --> Save["Save State to Storage"]
    Save --> Out["Outgoing Response"]
```

Sources: [samples/nodejs/quickstart/src/index.ts:34-41]()

## Server Integration Patterns

### Node.js + Express Integration

In Node.js, `startServer(agentApp)` from `@microsoft/agents-hosting-express` registers routes and listens on the configured port.

```typescript
startServer(agentApp)
```

Sources: [samples/nodejs/quickstart/src/index.ts:43-43](), [samples/nodejs/quickstart/package.json:19-21]()

### Python Integration

Python applications use an async HTTP server runner or cloud adapter setup to dispatch incoming web requests into `AgentApplication`.

Sources: [samples/python/quickstart/src/agent.py:11-33]()

---
Sources: [samples/nodejs/quickstart/src/index.ts:1-43](), [samples/python/quickstart/src/agent.py:1-64](), [samples/nodejs/quickstart/package.json:1-32]()

---

# Page: Activity Processing

# Activity Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/quickstart/Program.cs](samples/dotnet/quickstart/Program.cs)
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



This document details how activities are processed, routed, and handled within agents built using the Microsoft 365 Agents SDK. It covers the activity routing system, handler registration patterns, and the processing flow from activity receipt to response generation.

For information about the core `AgentApplication` class and initialization, see [AgentApplication Class](#2.1). For details about state management across turns, see [Managing State](#2.3).

## Activity Types and Protocol

The Microsoft 365 Agents SDK processes activities conforming to the Activity Protocol specification, which defines a comprehensive schema for conversational interactions. Activities represent actions taken by humans, automated agents, or channels within chat applications.

### Activity Types Overview

```mermaid
graph TB
    title ["Activity Protocol Schema Types"]
    ActivityProtocol["Activity Protocol Schema"]
    
    subgraph "Core Activity Types"
        MessageActivity["message<br/>Text, attachments, cards"]
        ConversationUpdate["conversationUpdate<br/>Member joins/leaves"]
        InvokeActivity["invoke<br/>Direct API calls"]
        EventActivity["event<br/>System events"]
        EndConversation["endOfConversation<br/>Session termination"]
    end
    
    subgraph "Specialized Activities"
        MessageDelete["messageDelete<br/>Content removal"]
        MessageUpdate["messageUpdate<br/>Content modification"]
        MessageReaction["messageReaction<br/>User reactions"]
        TypingActivity["typing<br/>Typing indicators"]
    end
    
    ActivityProtocol --> MessageActivity
    ActivityProtocol --> ConversationUpdate
    ActivityProtocol --> InvokeActivity
    ActivityProtocol --> EventActivity
    ActivityProtocol --> EndConversation
    ActivityProtocol --> MessageDelete
    ActivityProtocol --> MessageUpdate
    ActivityProtocol --> MessageReaction
    ActivityProtocol --> TypingActivity
```

Sources: [specs/activity/protocol-activity.md:1-110]()

## Activity Routing Architecture

The SDK provides a decorator-based routing system that maps incoming activities to handler functions based on activity type, content patterns, and conditions. The routing system operates through the `AgentApplication` class and its associated decorators.

### Routing Code Space Mapping

```mermaid
graph TB
    title ["Activity Routing Architecture Mapping to Code Entities"]
    HTTPClient["Channel / Client HTTP POST"] -->|"/api/messages"| CloudAdapter["CloudAdapter in start_server.py"]
    
    subgraph "Code Entity Space"
        CloudAdapter -->|process_activity()| AgentApp["AgentApplication class"]
        AgentApp -->|analyze_activity_type()| RouterMatcher["Route Matcher Engine"]
        RouterMatcher -->|"@agent.message()"| MessageHandler["Message Handler Function"]
        RouterMatcher -->|"@agent.activity()"| ActivityHandler["Activity Handler Function"]
        RouterMatcher -->|"@agent.conversation_update()"| ConversationHandler["Conversation Handler Function"]
    end
    
    MessageHandler --> TurnContext["TurnContext Execution"]
    ActivityHandler --> TurnContext
    ConversationHandler --> TurnContext
    TurnContext -->|"context.send_activity()"| Outgoing["Response Queue / HTTP Reply"]
```

Sources: [samples/python/auto-signin/src/agent.py:55-139](), [samples/python/cards/src/agent.py:40-77]()

## Handler Registration Patterns

The SDK supports multiple registration patterns for different activity types and matching criteria. Each pattern uses decorators that examine activity properties and route to appropriate handlers.

### Message Activity Handlers

Message handlers process text-based activities and support pattern matching through regular expressions or string comparisons.

```mermaid
graph LR
    title ["Message Handler Patterns"]
    subgraph "Message Handler Patterns"
        RegexHandler["@AGENT_APP.message(re.compile(r'^/status', re.IGNORECASE))<br/>Pattern: /status command"]
        StringHandler["@AGENT_APP.message('/logout')<br/>Exact match: logout command"]
        AuthHandler["@AGENT_APP.message(pattern, auth_handlers=['GRAPH'])<br/>Authentication required"]
        DefaultHandler["@AGENT_APP.activity(ActivityTypes.message)<br/>Fallback message handler"]
    end
    
    subgraph "Handler Functions"
        StatusFunction["async def status(context: TurnContext, state: TurnState)"]
        LogoutFunction["async def logout(context: TurnContext, state: TurnState)"]
        ProfileFunction["async def profile_request(context: TurnContext, state: TurnState)"]
        MessageFunction["async def message(context: TurnContext, state: TurnState)"]
    end
    
    RegexHandler --> StatusFunction
    StringHandler --> LogoutFunction
    AuthHandler --> ProfileFunction
    DefaultHandler --> MessageFunction
```

Sources: [samples/python/auto-signin/src/agent.py:55-93](), [samples/python/auto-signin/src/agent.py:134-138]()

### Activity Type Handlers

Type-specific handlers process activities based on their `type` field, providing specialized processing for different activity categories.

```mermaid
graph TB
    title ["Activity Type Registration Flow"]
    subgraph "Activity Type Registration"
        InvokeDecorator["@AGENT_APP.activity(ActivityTypes.invoke)"]
        MessageDecorator["@AGENT_APP.activity(ActivityTypes.message)"]
        ConversationDecorator["@AGENT_APP.conversation_update('membersAdded')"]
    end
    
    subgraph "Handler Implementation"
        InvokeHandler["async def invoke(context: TurnContext, state: TurnState)<br/>Process invoke activities"]
        MessageHandler["async def on_message(context: TurnContext, state: TurnState)<br/>Process message activities"]
        MembersAddedHandler["async def on_members_added(context: TurnContext, state: TurnState)<br/>Handle member additions"]
    end
    
    subgraph "Activity Processing"
        InvokeResponse["context.send_activity(MessageFactory.text('Invoke received'))"]
        MessageResponse["context.send_activity(MessageFactory.text(f'You said: {text}'))"]
        WelcomeResponse["CardMessages.send_intro_card(context)"]
    end
    
    InvokeDecorator --> InvokeHandler
    MessageDecorator --> MessageHandler
    ConversationDecorator --> MembersAddedHandler
    
    InvokeHandler --> InvokeResponse
    MessageHandler --> MessageResponse
    MembersAddedHandler --> WelcomeResponse
```

Sources: [samples/python/auto-signin/src/agent.py:129-138](), [samples/python/cards/src/agent.py:40-77]()

## Activity Processing Flow

The activity processing flow represents the complete lifecycle from activity receipt through handler execution to response generation. The system uses the `TurnContext` class to provide access to activity data and response methods.

### Sequence Flow to Code Entities

```mermaid
sequenceDiagram
    participant Channel as "Channel/Client"
    participant Adapter as "CloudAdapter"
    participant AgentApp as "AgentApplication"
    participant Handler as "Handler Function"
    participant Context as "TurnContext"
    
    Channel->>Adapter: HTTP POST /api/messages<br/>{activity}
    Adapter->>AgentApp: process_activity(activity)
    AgentApp->>AgentApp: analyze_activity_type()
    AgentApp->>AgentApp: match_registered_handlers()
    AgentApp->>Context: create TurnContext(activity)
    AgentApp->>Handler: handler(context, state)
    Handler->>Context: context.activity.text
    Handler->>Context: context.send_activity(response)
    Context->>Adapter: queue_response(response)
    Adapter->>Channel: HTTP Response<br/>{responses}
```

Sources: [samples/python/auto-signin/src/start_server.py:13-31](), [samples/python/cards/src/start_server.py:14-32]()

## TurnContext and Activity Access

The `TurnContext` class provides the primary interface for accessing activity data and generating responses within handler functions. It encapsulates the current activity and provides methods for response generation.

| Property/Method | Purpose | Example Usage |
|---|---|---|
| `context.activity` | Access current activity | `context.activity.text` |
| `context.activity.from_property` | Activity sender | `context.activity.from_property.id` |
| `context.activity.recipient` | Activity recipient | `context.activity.recipient.id` |
| `context.activity.conversation` | Conversation context | `context.activity.conversation.id` |
| `context.send_activity()` | Send response | `await context.send_activity(message)` |

```mermaid
graph TB
    title ["TurnContext Structure and Access Patterns"]
    subgraph "TurnContext Structure"
        TurnContext["TurnContext"]
        Activity["activity: Activity<br/>{type, text, from, recipient, conversation}"]
        ResponseQueue["Response Queue<br/>Outgoing activities"]
    end
    
    subgraph "Handler Access Patterns"
        TextAccess["text = context.activity.text<br/>Access message content"]
        SenderAccess["sender_id = context.activity.from_property.id<br/>Identify sender"]
        ResponseSend["await context.send_activity(MessageFactory.text(reply))<br/>Send response"]
    end
    
    TurnContext --> Activity
    TurnContext --> ResponseQueue
    Activity --> TextAccess
    Activity --> SenderAccess
    ResponseQueue --> ResponseSend
```

Sources: [samples/python/auto-signin/src/agent.py:61-92](), [samples/python/cards/src/agent.py:46-76]()

## Authentication Integration

Activity processing can include authentication requirements through the `auth_handlers` parameter in decorators. This enables handlers to access authenticated user tokens for external API calls.

```mermaid
graph TB
    title ["Authentication Integration Flow"]
    subgraph "Authentication Flow Integration"
        HandlerRegistration["@AGENT_APP.message(pattern, auth_handlers=['GRAPH'])"]
        AuthCheck["AGENT_APP.auth.get_token(context, 'GRAPH')"]
        TokenValidation["user_token_response.token is not None"]
        AuthenticatedHandler["Execute handler with valid token"]
        AuthFailure["Begin authentication flow"]
    end
    
    HandlerRegistration --> AuthCheck
    AuthCheck --> TokenValidation
    TokenValidation -->|Valid Token| AuthenticatedHandler
    TokenValidation -->|No Token| AuthFailure
    
    subgraph "Handler Implementation Example"
        ProfileHandler["async def profile_request(context, state):<br/>    token = await AGENT_APP.auth.get_token(context, 'GRAPH')<br/>    if token:<br/>        user_info = await get_user_info(token.token)<br/>        await context.send_activity(card_response)"]
    end
    
    AuthenticatedHandler --> ProfileHandler
```

Sources: [samples/python/auto-signin/src/agent.py:80-93](), [samples/python/auto-signin/src/agent.py:95-127]()

## Response Generation Patterns

Handlers generate responses through the `TurnContext.send_activity()` method, supporting text messages, rich cards, and attachments. The system uses `MessageFactory` for creating different response types.

| Response Type | Factory Method | Use Case |
|---|---|---|
| Text Message | `MessageFactory.text(text)` | Simple text responses |
| Card Attachment | `MessageFactory.attachment(card)` | Rich interactive content |
| Multiple Attachments | `MessageFactory.attachment_layout(attachments, layout)` | Multiple cards/files |

Sources: [samples/python/cards/src/card_messages.py:198-200](), [samples/python/auto-signin/src/agent.py:87-88]()

---

# Page: Managing State

# Managing State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/genesys-handoff/Genesys/GenesysConnectionSetting.cs](samples/dotnet/genesys-handoff/Genesys/GenesysConnectionSetting.cs)
- [samples/dotnet/genesys-handoff/Genesys/GenesysMessageSender.cs](samples/dotnet/genesys-handoff/Genesys/GenesysMessageSender.cs)
- [samples/dotnet/genesys-handoff/Genesys/GenesysNotificationService.cs](samples/dotnet/genesys-handoff/Genesys/GenesysNotificationService.cs)
- [samples/dotnet/genesys-handoff/Genesys/GenesysWebhookHandler.cs](samples/dotnet/genesys-handoff/Genesys/GenesysWebhookHandler.cs)
- [samples/dotnet/genesys-handoff/Genesys/IGenesysConnectionSettings.cs](samples/dotnet/genesys-handoff/Genesys/IGenesysConnectionSettings.cs)
- [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs](samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs)
- [samples/dotnet/genesys-handoff/Program.cs](samples/dotnet/genesys-handoff/Program.cs)
- [samples/dotnet/genesys-handoff/README.md](samples/dotnet/genesys-handoff/README.md)
- [samples/dotnet/genesys-handoff/Services/ActivityResponseProcessor.cs](samples/dotnet/genesys-handoff/Services/ActivityResponseProcessor.cs)
- [samples/dotnet/genesys-handoff/Services/CitationEntityProcessor.cs](samples/dotnet/genesys-handoff/Services/CitationEntityProcessor.cs)
- [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs](samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs)
- [samples/dotnet/genesys-handoff/appsettings.json](samples/dotnet/genesys-handoff/appsettings.json)
- [samples/nodejs/quickstart/README.md](samples/nodejs/quickstart/README.md)
- [samples/nodejs/quickstart/env.TEMPLATE](samples/nodejs/quickstart/env.TEMPLATE)
- [samples/nodejs/quickstart/package-lock.json](samples/nodejs/quickstart/package-lock.json)
- [samples/nodejs/quickstart/package.json](samples/nodejs/quickstart/package.json)
- [samples/nodejs/quickstart/src/index.ts](samples/nodejs/quickstart/src/index.ts)
- [samples/nodejs/quickstart/tsconfig.json](samples/nodejs/quickstart/tsconfig.json)

</details>



## Purpose and Scope

This document details state management within the Microsoft 365 Agents SDK (`microsoft/Agents`). It covers `TurnState`, conversation and user state scoping, pluggable storage backends implementing `IStorage`, and persistent storage configuration options across .NET, Node.js, and Python. State management enables agents to retain context across multi-turn conversations and survive application restarts in clustered deployments.

For information on single-turn activity routing, see [Activity Processing](#2.2). For multi-turn dialog orchestration, see [Multi-turn Dialogs](#2.6).

---

## State Architecture Overview

The SDK utilizes a turn-based state management paradigm where inbound activities are processed against a state container (`TurnState`). State is loaded before handler execution and optionally persisted back to durable storage when a turn concludes.

### System-to-Code Architecture Mapping (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserSession["User Conversation Session"]
        InMemoryCache["Temporary In-Memory Cache"]
        ProductionDatabase["Distributed Cloud Database"]
        FileRepository["Blob Storage Container"]
    end
    
    subgraph "CodeEntitySpace"
        TurnState_Class["TurnState&lt;TConversationState&gt;<br/>samples/nodejs/quickstart/src/index.ts:13"]
        MemoryStorage_Class["MemoryStorage<br/>samples/nodejs/quickstart/src/index.ts:19"]
        CosmosStorage_Class["CosmosDbPartitionedStorage"]
        BlobStorage_Class["BlobsStorage"]
        StorageInterface["IStorage<br/>Microsoft.Agents.Storage"]
    end
    
    UserSession --> TurnState_Class
    InMemoryCache --> MemoryStorage_Class
    ProductionDatabase --> CosmosStorage_Class
    FileRepository --> BlobStorage_Class
    
    MemoryStorage_Class --> StorageInterface
    CosmosStorage_Class --> StorageInterface
    BlobStorage_Class --> StorageInterface
```
Sources: [samples/nodejs/quickstart/src/index.ts:10-19](), [samples/dotnet/genesys-handoff/Program.cs:25]()

### Core Components Architecture

```mermaid
graph TB
    subgraph "Core_Classes"
        AgentApplication["AgentApplication&lt;T&gt;<br/>samples/nodejs/quickstart/src/index.ts:23"]
        TurnContext["TurnContext"]
        TurnState_Generic["TurnState&lt;T&gt;"]
    end
    
    subgraph "Storage_Interface"
        IStorage["IStorage"]
    end
    
    subgraph "Storage_Implementations"
        MemoryStorage["MemoryStorage<br/>samples/nodejs/quickstart/src/index.ts:19"]
        CosmosDBStorage["CosmosDbPartitionedStorage"]
        BlobStorage["BlobsStorage"]
    end
    
    subgraph "State_Operations"
        get_value["state.conversation.getProperty()"]
        GetValue["turnState.GetValue&lt;T&gt;()"]
        SetValue["turnState.SetValue()"]
    end
    
    AgentApplication --> TurnState_Generic
    AgentApplication --> TurnContext
    AgentApplication --> MemoryStorage
    
    MemoryStorage --> IStorage
    CosmosDBStorage --> IStorage
    BlobStorage --> IStorage
    
    TurnState_Generic --> get_value
    TurnState_Generic --> GetValue
    TurnState_Generic --> SetValue
```
Sources: [samples/nodejs/quickstart/src/index.ts:13-26](), [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs:37-55]()

---

## Turn State Management

`TurnState` encapsulates data scopes for a conversation turn, partitioning data across conversation and user scopes.

### Conversation State Properties (.NET & Node.js)

In Node.js and .NET, conversation state allows tracking arbitrary properties such as counters or conversation references. For instance, in `samples/nodejs/quickstart/src/index.ts`, custom conversation state is typed via interfaces:

```typescript
interface ConversationState {
  count: number;
}
type ApplicationTurnState = TurnState<ConversationState>
```
[samples/nodejs/quickstart/src/index.ts:10-13]()

Similarly, in .NET advanced agents like `GenesysHandoffAgent`, state managers wrap `ITurnState` to read and write custom properties such as `MCSConversationPropertyName` and `IsEscalatedPropertyName`:

```csharp
public class ConversationStateManager
{
    private const string MCSConversationPropertyName = "MCSConversationId";
    private const string IsEscalatedPropertyName = "IsEscalated";

    public string? GetConversationId(ITurnState turnState)
    {
        ArgumentNullException.ThrowIfNull(turnState);
        return turnState.Conversation.GetValue<string>(MCSConversationPropertyName);
    }
}
```
[samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs:17-41]()

Sources: [samples/nodejs/quickstart/src/index.ts:10-13](), [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs:17-41]()

---

## Storage Implementations

The SDK defines storage backends through the `IStorage` interface in .NET (`Microsoft.Agents.Storage`) and corresponding storage classes in Node.js and Python.

### Storage Backend Mapping (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LocalDevMemory["Local Ephemeral Memory"]
        GlobalCosmosDb["Partitioned Cosmos DB Container"]
        AzureBlobContainer["Azure Blob Storage Container"]
    end
    
    subgraph "CodeEntitySpace"
        MemoryStorageImpl["MemoryStorage<br/>samples/nodejs/quickstart/src/index.ts:19"]
        CosmosStorageImpl["CosmosDbPartitionedStorage"]
        BlobStorageImpl["BlobsStorage"]
    end
    
    LocalDevMemory --> MemoryStorageImpl
    GlobalCosmosDb --> CosmosStorageImpl
    AzureBlobContainer --> BlobStorageImpl
```
Sources: [samples/nodejs/quickstart/src/index.ts:19](), [samples/dotnet/genesys-handoff/Program.cs:25]()

### Storage Types Overview

| Storage Implementation | Target Environment | Persistence | Partitioning Key |
|------------------------|--------------------|-------------|------------------|
| `MemoryStorage` | Local Development / Unit Tests | Ephemeral (In-Memory) | None |
| `CosmosDbPartitionedStorage` | Production Distributed Agents | Durable (Cosmos DB) | `channelId` |
| `BlobsStorage` | Production / Large Files & Transcripts | Durable (Azure Blob) | Container/Blob name |

Sources: [samples/nodejs/quickstart/src/index.ts:15-19](), [samples/dotnet/genesys-handoff/Program.cs:21-25]()

---

## Storage Configuration

### .NET Storage Registration

In .NET host builders, `IStorage` is registered as a singleton service in DI, as shown in `Program.cs`:

```csharp
// Register IStorage. For development, MemoryStorage is suitable.
// For production Agents, persisted storage should be used so
// that state survives Agent restarts, and operates correctly
// in a cluster of Agent instances.
builder.Services.AddSingleton<IStorage, MemoryStorage>();
```
[samples/dotnet/genesys-handoff/Program.cs:21-25]()

### Node.js Storage Registration

In Node.js applications (`samples/nodejs/quickstart/src/index.ts`), `MemoryStorage` is instantiated and passed directly to `AgentApplicationOptions`:

```typescript
const storage = new MemoryStorage()

const agentApp = new AgentApplication<ApplicationTurnState>({
  storage,
  fileDownloaders: [downloader]
})
```
[samples/nodejs/quickstart/src/index.ts:19-26]()

Sources: [samples/dotnet/genesys-handoff/Program.cs:21-25](), [samples/nodejs/quickstart/src/index.ts:19-26]()

---

## Conversation State Operations and Persistence

State values are retrieved and mutated during activity turns. For instance, tracking message counts in Node.js:

```typescript
agentApp.onActivity(ActivityTypes.Message, async (context: TurnContext, state: ApplicationTurnState) => {
  let count = state.conversation.count ?? 0
  state.conversation.count = ++count

  await context.sendActivity(`[${count}] You said: ${context.activity.text}`)
})
```
[samples/nodejs/quickstart/src/index.ts:34-41]()

### Idempotency and Direct Storage Access

Advanced agents often perform direct reads and writes against `IStorage` for operational consistency, such as idempotency checks or tracking conversation references outside the standard turn lifecycle:

```csharp
var idempotencyKey = $"idempotency:{conversationScope}:{turnContext.Activity.Id}";
var idempotencyState = await _storage.ReadAsync([idempotencyKey], cancellationToken);
if (idempotencyState.TryGetValue(idempotencyKey, out _))
{
    _logger.LogWarning("Duplicate activity detected for conversation {ConversationId}. Skipping.", conversationScope);
    return;
}

await _storage.WriteAsync(new Dictionary<string, object> { [idempotencyKey] = new { processed = true } }, cancellationToken);
```
[samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:112-120]()

Sources: [samples/nodejs/quickstart/src/index.ts:34-41](), [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:112-120]()

---

## Advanced State Scenarios

### Distributed Storage & Partitioning

When deploying across multiple agent instances or container replicas, `MemoryStorage` is insufficient. `CosmosDbPartitionedStorage` partitions conversation records by `channelId` to optimize cross-partition queries and ensure scale-out capability.

### Error Handling & Resiliency

When executing low-level storage operations (`_storage.ReadAsync` / `_storage.WriteAsync`), handlers must guard against transient network partitions or missing state keys. Custom services like `ConversationStateManager` ensure type-safe extraction of null-conditional properties (`GetConversationId`, `IsEscalated`, `GetLastCopilotStudioReference`) to prevent runtime exceptions during state hydration failures.

Sources: [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs:37-103](), [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:112-121]()

---

# Page: Creating Messages and Cards

# Creating Messages and Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/README.md](samples/dotnet/README.md)
- [samples/dotnet/Samples.sln](samples/dotnet/Samples.sln)
- [samples/dotnet/cards/AspNetExtensions.cs](samples/dotnet/cards/AspNetExtensions.cs)
- [samples/dotnet/cards/CardMessages.cs](samples/dotnet/cards/CardMessages.cs)
- [samples/dotnet/cards/Cards.csproj](samples/dotnet/cards/Cards.csproj)
- [samples/dotnet/cards/CardsAgent.cs](samples/dotnet/cards/CardsAgent.cs)
- [samples/dotnet/cards/Program.cs](samples/dotnet/cards/Program.cs)
- [samples/dotnet/cards/Properties/launchSettings.json](samples/dotnet/cards/Properties/launchSettings.json)
- [samples/dotnet/cards/README.md](samples/dotnet/cards/README.md)
- [samples/dotnet/cards/Resources/adaptive_card.json](samples/dotnet/cards/Resources/adaptive_card.json)
- [samples/dotnet/cards/appManifest/color.png](samples/dotnet/cards/appManifest/color.png)
- [samples/nodejs/cards/package-lock.json](samples/nodejs/cards/package-lock.json)
- [samples/nodejs/cards/package.json](samples/nodejs/cards/package.json)
- [samples/python/auto-signin/src/cards.py](samples/python/auto-signin/src/cards.py)
- [samples/python/auto-signin/src/start_server.py](samples/python/auto-signin/src/start_server.py)
- [samples/python/cards/env.TEMPLATE](samples/python/cards/env.TEMPLATE)
- [samples/python/cards/src/agent.py](samples/python/cards/src/agent.py)
- [samples/python/cards/src/card_messages.py](samples/python/cards/src/card_messages.py)
- [samples/python/cards/src/start_server.py](samples/python/cards/src/start_server.py)
- [samples/python/copilotstudio-skill/src/agent.py](samples/python/copilotstudio-skill/src/agent.py)

</details>



This page covers creating and sending messages using the Microsoft 365 Agents SDK across .NET, Node.js, and Python. It details text messages, message properties, rich attachments, and card types (Hero, Thumbnail, Animation, Audio, Video, Receipt, Signin, and Adaptive Cards) using code constructs from the samples codebase.

For information about streaming responses in real-time, see [Streaming Responses](#2.5). For multi-turn conversation patterns, see [Multi-turn Dialogs](#2.6).

## Message Creation Overview

Messages in the Agents SDK are constructed as Activity objects with `type: "message"` and delivered via `TurnContext.sendActivity()` (or language-specific equivalents). In multi-language implementations (.NET, Python, Node.js), helper classes such as `CardFactory` and `MessageFactory` encapsulate the underlying JSON schemas.

### Message Creation and Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        NC1["Send Text Message"]
        NC2["Send Hero Card"]
        NC3["Send Adaptive Card"]
    end

    subgraph "Code Entity Space (.NET & Python)"
        CF_CS["CardMessages.cs<br/>SendHeroCardAsync / SendAdaptiveCardAsync"]
        CF_PY["card_messages.py<br/>send_hero_card / send_adaptive_card"]
        FAC["CardFactory / MessageFactory"]
        CTX["ITurnContext / TurnContext"]
    end

    subgraph "Activity Protocol"
        ACT["Activity (type: 'message')"]
    end

    NC1 --> FAC
    NC2 --> CF_CS
    NC2 --> CF_PY
    NC3 --> CF_CS
    NC3 --> CF_PY

    CF_CS --> FAC
    CF_PY --> FAC
    FAC --> ACT
    ACT --> CTX
```

**Sources:** [samples/dotnet/cards/CardMessages.cs:16-47](), [samples/python/cards/src/card_messages.py:26-49](), [specs/activity/protocol-activity.md:335-485]()

## Basic Text Messages

The simplest message type contains only text content. In Python and .NET agents, text messages are sent either via direct string payloads or through `MessageFactory.text()`.

### Creating Text Messages

```mermaid
graph LR
    subgraph "Code Entity"
        AGENT["agent.py / CardsAgent.cs"]
        SEND["context.sendActivity()"]
    end
    
    subgraph "Activity Payload"
        TYPE["type: 'message'"]
        TXT["text: string"]
        SPK["speak: string"]
    end
    
    AGENT --> SEND
    SEND --> TYPE
    SEND --> TXT
    SEND --> SPK
```

**Example Usage:**

In Python (`samples/python/cards/src/agent.py`), text replies and fallback messages use standard string arguments or `MessageFactory`:

[samples/python/cards/src/agent.py:73-81]()
```python
await context.send_activity(
    MessageFactory.text("Your input was not recognized, please try again.")
)
await CardMessages.send_intro_card(context)
```

**Sources:** [samples/python/cards/src/agent.py:73-81](), [specs/activity/protocol-activity.md:335-369]()

## Message Properties

Message activities support various properties to control formatting, speech synthesis, and user input expectations.

### Message Property Mapping

| Property | Type | Purpose | Default |
|----------|------|---------|---------|
| `text` | string | Text content for display | - |
| `textFormat` | string | Format type: `plain`, `markdown`, `xml` | `plain` |
| `speak` | string | Text-to-speech content (SSML or plain text) | - |
| `locale` | string | IETF BCP-47 language tag | - |
| `inputHint` | string | Expected input state: `accepting`, `expecting`, `ignoring` | `accepting` |
| `summary` | string | Fallback text for channels that don't support attachments | - |
| `importance` | string | Message priority: `low`, `normal`, `high` | `normal` |
| `expiration` | string | ISO 8601 timestamp for message expiration | - |

**Sources:** [specs/activity/protocol-activity.md:341-462]()

### Text Formatting

The `textFormat` field controls how the `text` field is interpreted:
- **`plain`**: Plain text without formatting (default)
- **`markdown`**: Markdown-formatted text with emphasis, lists, links
- **`xml`**: XML-formatted text (channel-specific support)

**Sources:** [specs/activity/protocol-activity.md:349-369]()

### Speech Synthesis

The `speak` field provides content for text-to-speech systems using either plain text or SSML.

**Sources:** [specs/activity/protocol-activity.md:377-391]()

### Input Hints

The `inputHint` field indicates whether the agent expects user input (`accepting`, `expecting`, `ignoring`).

**Sources:** [specs/activity/protocol-activity.md:391-401]()

## Attachments and Cards

Attachments enable rich content delivery including cards, images, files, and multimedia. Each attachment has a `contentType` identifying its format and a `content` object containing the data.

### Attachment Structure & Code Entity Mapping

```mermaid
graph TB
    subgraph "Code Implementation"
        CS_FILE["CardMessages.cs"]
        PY_FILE["card_messages.py"]
        FAC["CardFactory Methods"]
    end
    
    subgraph "Activity Object"
        MSG["Activity (type: 'message')"]
        ATTS["attachments: Attachment[]"]
        LAYOUT["attachmentLayout"]
    end
    
    subgraph "Attachment Object"
        ATT["Attachment"]
        CTYPE["contentType: string"]
        CONTENT["content: object"]
    end
    
    CS_FILE --> FAC
    PY_FILE --> FAC
    FAC --> ATTS
    MSG --> ATTS
    ATTS --> ATT
    ATT --> CTYPE
    ATT --> CONTENT
```

**Attachment Fields:**
- `contentType`: MIME type or card type identifier
- `content`: The card or content object
- `contentUrl`: URL to downloadable content
- `name`: Name of the attachment
- `thumbnailUrl`: URL to thumbnail image

**Sources:** [samples/dotnet/cards/CardMessages.cs:34-46](), [samples/python/cards/src/card_messages.py:46-48](), [specs/activity/protocol-activity.md:401-412]()

### Attachment Layout

The `attachmentLayout` field controls how multiple attachments are displayed (`list` or `carousel`).

**Sources:** [specs/activity/protocol-activity.md:413-421]()

## Card Types and Language Classes

The Agents SDK supports multiple card types mapped directly to SDK model classes in both .NET and Python.

### Card Type Taxonomy and SDK Classes

```mermaid
graph TB
    subgraph "SDK Card Classes"
        HERO_CLS["HeroCard (CardFactory.HeroCard)"]
        THUMB_CLS["ThumbnailCard (CardFactory.ThumbnailCard)"]
        ANIM_CLS["AnimationCard (CardFactory.AnimationCard)"]
        AUDIO_CLS["AudioCard (CardFactory.AudioCard)"]
        VID_CLS["VideoCard (CardFactory.VideoCard)"]
        REC_CLS["ReceiptCard (CardFactory.ReceiptCard)"]
    end

    subgraph "Content Types"
        HERO["application/vnd.microsoft.card.hero"]
        THUMB["application/vnd.microsoft.card.thumbnail"]
        ANIM["application/vnd.microsoft.card.animation"]
        AUDIO["application/vnd.microsoft.card.audio"]
        VIDEO["application/vnd.microsoft.card.video"]
        RECEIPT["application/vnd.microsoft.card.receipt"]
        ADAPT["application/vnd.microsoft.card.adaptive"]
    end

    HERO_CLS --> HERO
    THUMB_CLS --> THUMB
    ANIM_CLS --> ANIM
    AUDIO_CLS --> AUDIO
    VID_CLS --> VIDEO
    REC_CLS --> RECEIPT
```

**Sources:** [samples/dotnet/cards/CardMessages.cs:18-152](), [samples/python/cards/src/card_messages.py:36-180](), [specs/activity/protocol-cards.md:1-52]()

## Basic Cards (.NET & Python Implementations)

Basic cards (Hero and Thumbnail) present a combination of text, images, and interactive buttons (`CardAction`).

### Hero Card Implementation Example

In .NET (`samples/dotnet/cards/CardMessages.cs`):

[samples/dotnet/cards/CardMessages.cs:95-114]()
```csharp
public static Task SendHeroCardAsync(ITurnContext context, CancellationToken cancellationToken)
{
    HeroCard card = new()
    {
        Title = "Copilot Hero Card",
        Images =
        [
            new CardImage("https://blogs.microsoft.com/wp-content/uploads/prod/2023/09/Press-Image_FINAL_16x9-4.jpg"),
        ],
        Buttons =
        [
            new CardAction(
                ActionTypes.OpenUrl,
                "Get started",
                value: "https://docs.microsoft.com/en-us/azure/bot-service/"),
        ],
    };

    return SendActivityAsync(context, card.ToAttachment(), cancellationToken);
}
```

In Python (`samples/python/cards/src/card_messages.py`):

[samples/python/cards/src/card_messages.py:98-116]()
```python
@staticmethod
async def send_hero_card(context):
    card = CardFactory.hero_card(
        HeroCard(
            title="Copilot Hero Card",
            images=[
                CardImage(
                    url="https://blogs.microsoft.com/wp-content/uploads/prod/2023/09/Press-Image_FINAL_16x9-4.jpg"
                )
            ],
            buttons=[
                CardAction(
                    type=ActionTypes.open_url,
                    title="Get started",
                    value="https://docs.microsoft.com/en-us/azure/bot-service/",
                )
            ],
        )
    )
    await CardMessages.send_activity(context, card)
```

**Sources:** [samples/dotnet/cards/CardMessages.cs:95-114](), [samples/python/cards/src/card_messages.py:98-116]()

## Media Cards

Media cards (Animation, Audio, Video) deliver rich multimedia content with playback controls.

### Animation Card Example (.NET)

[samples/dotnet/cards/CardMessages.cs:49-63]()
```csharp
public static Task SendAnimationCardAsync(ITurnContext context, CancellationToken cancellationToken)
{
    AnimationCard card = new()
    {
        Title = "Microsoft 365 Agents SDK",
        Image = new ThumbnailUrl("https://i.giphy.com/Ki55RUbOV5njy.gif", "Cute Robot"),
        Media = [new MediaUrl("https://i.giphy.com/Ki55RUbOV5njy.gif")],
        Subtitle = "Animation Card",
        Text = "This is an example of an animation card using a gif.",
        Aspect = "16:9",
        Duration = "PT2M",
    };

    return SendActivityAsync(context, card.ToAttachment(), cancellationToken);
}
```

**Sources:** [samples/dotnet/cards/CardMessages.cs:49-63](), [samples/python/cards/src/card_messages.py:51-65]()

## Transaction and Authentication Cards

### Receipt Card Example (.NET)

[samples/dotnet/cards/CardMessages.cs:116-151]()
```csharp
public static Task SendReceiptCardAsync(ITurnContext context, CancellationToken cancellationToken)
{
    ReceiptCard card = new()
    {
        Title = "John Doe",
        Facts =
        [
            new Fact("Order Number", "1234"),
            new Fact("Payment Method", "VISA 5555-****"),
        ],
        Items =
        [
            new ReceiptItem(
                "Data Transfer",
                price: "$38.45",
                quantity: "368",
                image: new CardImage("https://github.com/amido/azure-vector-icons/raw/master/renders/traffic-manager.png")),
            new ReceiptItem(
                "App Service",
                price: "$45.00",
                quantity: "720",
                image: new CardImage("https://github.com/amido/azure-vector-icons/raw/master/renders/cloud-service.png")),
        ],
        Tax = "$7.50",
        Total = "$90.95",
        Buttons =
        [
            new CardAction(
                ActionTypes.OpenUrl,
                "More information",
                value: "https://azure.microsoft.com/en-us/pricing/details/bot-service/"),
        ],
    };

    return SendActivityAsync(context, card.ToAttachment(), cancellationToken);
}
```

**Sources:** [samples/dotnet/cards/CardMessages.cs:116-151](), [samples/python/cards/src/card_messages.py:119-156]()

## Adaptive Cards

Adaptive Cards are cross-platform templates defined at [adaptivecards.io](https://adaptivecards.io) with `contentType: "application/vnd.microsoft.card.adaptive"`.

### Adaptive Card Loading Example (.NET)

[samples/dotnet/cards/CardMessages.cs:37-47]()
```csharp
public static Task SendAdaptiveCardAsync(ITurnContext context, CancellationToken cancellationToken)
{
    string filePath = Path.Combine(AppContext.BaseDirectory, "Resources", "adaptive_card.json");
    Attachment card = new()
    {
        ContentType = "application/vnd.microsoft.card.adaptive",
        Content = JsonNode.Parse(File.ReadAllText(filePath)),
    };

    return SendActivityAsync(context, card, cancellationToken);
}
```

**Sources:** [samples/dotnet/cards/CardMessages.cs:37-47](), [samples/python/cards/src/agent.py:28-31]()

## Summary

Creating messages and cards in the Microsoft 365 Agents SDK involves:
1. **MessageFactory** / **CardFactory** helpers for building standard activity payloads across .NET, Node.js, and Python.
2. **Card classes** (`HeroCard`, `AnimationCard`, `AudioCard`, `ReceiptCard`, `ThumbnailCard`, `VideoCard`) mapped to specific MIME content types.
3. **Adaptive Cards** loaded from JSON resources.
4. **TurnContext** methods for delivery.

**Sources:** [samples/dotnet/cards/CardMessages.cs:1-209](), [samples/python/cards/src/card_messages.py:1-203](), [specs/activity/protocol-activity.md:335-485]()

---

# Page: Streaming Responses

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/azure-ai-streaming/AzureAIStreaming.csproj](samples/dotnet/azure-ai-streaming/AzureAIStreaming.csproj)
- [samples/dotnet/azure-ai-streaming/Program.cs](samples/dotnet/azure-ai-streaming/Program.cs)
- [samples/dotnet/azure-ai-streaming/Properties/launchSettings.json](samples/dotnet/azure-ai-streaming/Properties/launchSettings.json)
- [samples/dotnet/azure-ai-streaming/README.md](samples/dotnet/azure-ai-streaming/README.md)
- [samples/dotnet/azure-ai-streaming/StreamingAgent.cs](samples/dotnet/azure-ai-streaming/StreamingAgent.cs)
- [samples/nodejs/azure-ai-streaming/README.md](samples/nodejs/azure-ai-streaming/README.md)
- [samples/nodejs/azure-ai-streaming/env.TEMPLATE](samples/nodejs/azure-ai-streaming/env.TEMPLATE)
- [samples/nodejs/azure-ai-streaming/src/index.ts](samples/nodejs/azure-ai-streaming/src/index.ts)
- [samples/nodejs/langchain-multiturn/README.md](samples/nodejs/langchain-multiturn/README.md)
- [samples/nodejs/langchain-multiturn/env.TEMPLATE](samples/nodejs/langchain-multiturn/env.TEMPLATE)
- [samples/nodejs/langchain-multiturn/package-lock.json](samples/nodejs/langchain-multiturn/package-lock.json)
- [samples/nodejs/langchain-multiturn/package.json](samples/nodejs/langchain-multiturn/package.json)
- [samples/nodejs/langchain-multiturn/src/index.ts](samples/nodejs/langchain-multiturn/src/index.ts)
- [samples/nodejs/langchain-multiturn/src/tools/adaptiveCardTool.ts](samples/nodejs/langchain-multiturn/src/tools/adaptiveCardTool.ts)
- [samples/nodejs/langchain-multiturn/src/tools/dateTimeTool.ts](samples/nodejs/langchain-multiturn/src/tools/dateTimeTool.ts)
- [samples/nodejs/langchain-multiturn/src/tools/progressContext.ts](samples/nodejs/langchain-multiturn/src/tools/progressContext.ts)
- [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts](samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts)
- [samples/nodejs/langchain-multiturn/src/weatherAgent.ts](samples/nodejs/langchain-multiturn/src/weatherAgent.ts)
- [samples/python/README.md](samples/python/README.md)
- [samples/python/azure-ai-streaming/README.md](samples/python/azure-ai-streaming/README.md)
- [samples/python/azure-ai-streaming/env.TEMPLATE](samples/python/azure-ai-streaming/env.TEMPLATE)
- [samples/python/azure-ai-streaming/requirements.txt](samples/python/azure-ai-streaming/requirements.txt)
- [samples/python/azure-ai-streaming/src/agent.py](samples/python/azure-ai-streaming/src/agent.py)
- [samples/python/azure-ai-streaming/src/main.py](samples/python/azure-ai-streaming/src/main.py)
- [samples/python/azure-ai-streaming/src/start_server.py](samples/python/azure-ai-streaming/src/start_server.py)

</details>



## Purpose and Scope

This document describes the streaming response architecture in the Microsoft 365 Agents SDK, which enables real-time AI-powered responses, informative updates, and feedback loops delivered incrementally to users. Streaming allows agents to send partial text chunks, status updates, and interactive feedback controls as responses are generated.

For multi-turn conversation patterns, see [Multi-turn Dialogs](#2.6). For general message creation, see [Creating Messages and Cards](#2.4). For AI service integration, see [AI Services Integration](#5.4).

Sources: `[samples/python/azure-ai-streaming/src/agent.py:1-145]()`, `[samples/nodejs/langchain-multiturn/src/tools/progressContext.ts:1-19]()`

## Streaming Architecture and SDK Abstractions

The Microsoft 365 Agents SDK provides native streaming abstractions via the `TurnContext` object, exposing a streaming response interface (`streaming_response` in Python, `streamingResponse` in Node.js/TypeScript). This layer coordinates real-time token delivery, informative progress updates, AI attribution labels, and feedback loop registration.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserMessage[""UserPrompt""]
        AIResponse[""RealTimeAIResponse""]
        ProgressUpdate[""InformativeStatusUpdate""]
    end

    subgraph "CodeEntitySpace"
        AgentApp[""AgentApplication<br/>samples/python/azure-ai-streaming/src/agent.py""]
        TurnCtx[""TurnContext<br/>microsoft_agents.hosting.core""]
        StreamingResp[""streaming_response<br/>StreamingResponse Manager""]
        AsyncClient[""AsyncOpenAI<br/>openai.AsyncOpenAI""]
    end

    UserMessage --> AgentApp
    AgentApp --> TurnCtx
    TurnCtx --> StreamingResp
    StreamingResp --> ProgressUpdate
    StreamingResp --> AIResponse
    AsyncClient --> StreamingResp
```
*Figure 1: Bridging natural language streaming concepts to SDK code entities.*

Sources: `[samples/python/azure-ai-streaming/src/agent.py:15-28]()`, `[samples/python/azure-ai-streaming/src/agent.py:107-145]()`

## Informative Updates and Feedback Loops

Agents can push informative updates to clients before or during token generation. Using `queue_informative_update()` (Python) or `queueInformativeUpdate()` (Node.js), agents inform users of ongoing background work such as tool execution or search queries.

Additionally, the streaming response manager supports:
- **Feedback Loops**: Enabled via `set_feedback_loop(True)` to display thumbs up/down UI controls.
- **AI Attribution**: Configured via `set_generated_by_ai_label(True)` to indicate AI generation.
- **Sensitivity Labels**: Applied via `set_sensitivity_label()` to mark enterprise data classifications.

```mermaid
graph TB
    subgraph "ExecutionFlow"
        Start[""on_message()<br/>samples/python/azure-ai-streaming/src/agent.py""]
        QueueInfo[""queue_informative_update()<br/>Status Message""]
        SetMeta[""set_feedback_loop()<br/>set_generated_by_ai_label()""]
        StreamTokens[""AsyncOpenAI.responses.create()<br/>stream=True""]
        QueueChunks[""queue_text_chunk()<br/>event.delta""]
        EndStream[""end_stream()""]
    end

    Start --> QueueInfo
    QueueInfo --> SetMeta
    SetMeta --> StreamTokens
    StreamTokens --> QueueChunks
    QueueChunks --> EndStream
```
*Figure 2: Streaming lifecycle sequence using `TurnContext.streaming_response`.*

Sources: `[samples/python/azure-ai-streaming/src/agent.py:107-145]()`, `[samples/nodejs/langchain-multiturn/src/tools/progressContext.ts:13-19]()`

## Tool Progress Reporting with AsyncLocalStorage

In complex agent frameworks (such as LangChain or Semantic Kernel), tools execute asynchronously downstream from the core message handler. To surface progress updates from deep within tool execution without threading `TurnContext` through every tool signature, the SDK samples utilize `AsyncLocalStorage`.

```mermaid
graph TB
    subgraph "AsyncContextManagement"
        LocalStorage[""AsyncLocalStorage<TurnContext><br/>samples/nodejs/langchain-multiturn/src/tools/progressContext.ts""]
        RunContext[""runWithTurnContext()<br/>Binds TurnContext""]
        ReportProg[""reportProgress()<br/>Queues Informative Update""]
        WeatherTool[""weatherForecastTool<br/>get_forecast_for_date""]
    end

    LocalStorage --> RunContext
    RunContext --> WeatherTool
    WeatherTool --> ReportProg
    ReportProg --> LocalStorage
```
*Figure 3: Tool-level progress reporting via `AsyncLocalStorage`.*

Sources: `[samples/nodejs/langchain-multiturn/src/tools/progressContext.ts:1-19]()`, `[samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts:22-35]()`

## Python Implementation Details

The Python streaming sample implements streaming token consumption using the OpenAI client and `AgentApplication` routing.

```python
@AGENT_APP.activity(ActivityTypes.message)
async def on_message(context: TurnContext, _state: TurnState):
    context.streaming_response.set_feedback_loop(True)
    context.streaming_response.set_generated_by_ai_label(True)
    context.streaming_response.queue_informative_update(
        "Hold on for an awesome poem about Apollo..."
    )
    streamed_response = await CLIENT.responses.create(
        model=DEPLOYMENT_NAME,
        instructions="...",
        input="...",
        stream=True,
    )
    async for event in streamed_response:
        if event.type == "response.output_text.delta":
            context.streaming_response.queue_text_chunk(event.delta)
    await context.streaming_response.end_stream()
```

Sources: `[samples/python/azure-ai-streaming/src/agent.py:107-145]()`

---

# Page: Multi-turn Dialogs

# Multi-turn Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs](samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs)
- [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgentResponse.cs](samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgentResponse.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/AdaptiveCardPlugin.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/AdaptiveCardPlugin.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/DateTimePlugin.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/DateTimePlugin.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecast.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecast.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs)
- [samples/dotnet/semantic-kernel-multiturn/Program.cs](samples/dotnet/semantic-kernel-multiturn/Program.cs)
- [samples/dotnet/semantic-kernel-multiturn/README.md](samples/dotnet/semantic-kernel-multiturn/README.md)
- [samples/dotnet/semantic-kernel-multiturn/WeatherAgent.cs](samples/dotnet/semantic-kernel-multiturn/WeatherAgent.cs)
- [samples/dotnet/semantic-kernel-multiturn/appManifest/manifest.json](samples/dotnet/semantic-kernel-multiturn/appManifest/manifest.json)
- [samples/nodejs/copilotstudio-skill/package-lock.json](samples/nodejs/copilotstudio-skill/package-lock.json)
- [samples/nodejs/copilotstudio-skill/package.json](samples/nodejs/copilotstudio-skill/package.json)
- [samples/nodejs/multi-turn-prompt/package-lock.json](samples/nodejs/multi-turn-prompt/package-lock.json)
- [samples/nodejs/multi-turn-prompt/package.json](samples/nodejs/multi-turn-prompt/package.json)
- [samples/nodejs/obo-authorization/package-lock.json](samples/nodejs/obo-authorization/package-lock.json)
- [samples/nodejs/obo-authorization/package.json](samples/nodejs/obo-authorization/package.json)

</details>



This page explains multi-turn conversation patterns, dialog libraries, checkpointing, and state persistence in the Microsoft Agents SDK. Multi-turn dialogs enable agents to maintain contextual conversations across multiple message exchanges, such as gathering required parameters (e.g., date and location) before executing tool calls or orchestrating complex workflows via Semantic Kernel and dialog stacks.

**Scope**: This page covers dialog state management, storage options like `MemoryStorage`, multi-turn conversation history tracking, and streaming/informative updates via `ITurnContext`. For basic state handling, see [Managing State](#2.3). For activity processing, see [Activity Processing](#2.2).

## Core Concepts

### Turns vs Dialogs

A **turn** represents a single exchange: a user sends an activity, the agent processes it through turn handlers or orchestrators, and a response is returned. 

A **dialog** or multi-turn agent execution spans multiple turns, preserving context (such as `ChatHistory` or dialog state stacks) across asynchronous requests.

Title: Turn-based Multi-turn Conversation Flow
```mermaid
sequenceDiagram
    participant User as "User"
    participant AgentApp as "AgentApplication"
    participant WeatherAgent as "WeatherForecastAgent"
    participant Storage as "MemoryStorage"
    
    User->>AgentApp: "What is the weather?"
    AgentApp->>WeatherAgent: "InvokeAsync"
    WeatherAgent->>User: "What location and date?"
    WeatherAgent->>Storage: "Save conversation state"
    
    User->>AgentApp: "Seattle tomorrow"
    AgentApp->>WeatherAgent: "InvokeAgentAsync"
    WeatherAgent->>Storage: "Load chat history"
    WeatherAgent->>User: "Adaptive Card response"
```
Sources: [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:68-106](), [samples/dotnet/semantic-kernel-multiturn/Program.cs:41-50]()

## Dialog Architecture & Code Entity Mapping

The architecture bridges high-level multi-turn conversation patterns with concrete SDK code entities across .NET and Node.js hosting packages.

Title: Natural Language to Code Entity Mapping
```mermaid
graph TB
    NL_Conversation["Multi-turn User Dialog"] --> CE_Agent["WeatherForecastAgent"]
    NL_History["Conversation History"] --> CE_ChatHistory["ChatHistory"]
    NL_Storage["Persistent State"] --> CE_Storage["MemoryStorage / IStorage"]
    NL_Updates["Progress Updates"] --> CE_Context["ITurnContext.StreamingResponse"]

    subgraph "Code Entity Space"
        CE_Agent["WeatherForecastAgent.cs"]
        CE_ChatHistory["ChatCompletionAgent"]
        CE_Storage["MemoryStorage"]
        CE_Context["WeatherForecastPlugin.cs"]
    end
```
Sources: [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:17-61](), [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs:12-35]()

## Dialog State Management and Persistence

Dialog and conversation state require persistent storage to survive process restarts and scale across agent instances.

### Storage Abstractions

State persistence utilizes the `IStorage` interface, configured during application startup.

Title: State Persistence Component Architecture
```mermaid
graph TB
    App["WebApplication"] --> AddDefaults["AgentDefaults / AddAgent"]
    App --> StorageRegistration["AddSingleton<IStorage, MemoryStorage>"]
    StorageRegistration --> StorageInterface["IStorage"]
    StorageInterface --> MemStorage["MemoryStorage"]

    subgraph "Hosting & Storage"
        App
        StorageRegistration
        StorageInterface
        MemStorage
    end
```
Sources: [samples/dotnet/semantic-kernel-multiturn/Program.cs:41-50]()

Sources: [samples/dotnet/semantic-kernel-multiturn/Program.cs:41-50]()

## Implementing Multi-turn Conversations with Semantic Kernel

Multi-turn flows can be implemented using Semantic Kernel agents and chat history management, where missing details (like a date or location) trigger follow-up prompts before generating structured JSON or Adaptive Card outputs.

### Invoking Multi-Turn Agents

The `WeatherForecastAgent` maintains bounded history (`MaximumHistoryMessages`) and validates JSON responses over iterative attempts (`MaximumFormatAttempts`).

Title: Multi-turn Invocation Flow
```mermaid
graph TB
    Input["User Input"] --> AddMsg["chatHistory.Add"]
    AddMsg --> Trim["TrimHistory"]
    Trim --> Invoke["_agent.InvokeAsync"]
    Invoke --> Parse["TryParseResponse"]
    Parse -->|Valid| Return["Return Response"]
    Parse -->|Invalid| Retry["Add Prompt for Validation"]
    Retry --> Invoke

    subgraph "WeatherForecastAgent Execution"
        Input
        AddMsg
        Trim
        Invoke
        Parse
        Return
        Retry
    end
```
Sources: [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:68-106]()

Sources: [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:68-106]()

### Informative Streaming Updates

During multi-turn execution, plugins can queue informative updates back to the client using `ITurnContext`.

Title: Streaming Progress Flow
```mermaid
sequenceDiagram
    participant Agent as "WeatherForecastPlugin"
    participant Context as "ITurnContext"
    participant Client as "Client / Playground"
    
    Agent->>Context: QueueInformativeUpdateAsync("Looking up weather...")
    Context->>Client: Send streaming update activity
    Agent->>Agent: Compute synthetic forecast
    Agent-->>Context: Return WeatherForecast result
```
Sources: [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs:12-35]()

Sources: [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs:12-35]()

## Package Dependencies & Libraries

Multi-turn dialog capabilities are provided via hosting and dialog extension packages across runtimes.

- **Node.js**: `@microsoft/agents-hosting-dialogs` [samples/nodejs/multi-turn-prompt/package.json:21-24]()
- **.NET**: `Microsoft.Agents.Hosting.AspNetCore` and `Microsoft.SemanticKernel.Agents.Core` [samples/dotnet/semantic-kernel-multiturn/README.md:1-16]()

Sources: [samples/nodejs/multi-turn-prompt/package.json:21-24](), [samples/dotnet/semantic-kernel-multiturn/README.md:1-16]()

---

# Page: Proactive Messaging

# Proactive Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/proactive/ProactiveAgent.cs](samples/dotnet/proactive/ProactiveAgent.cs)
- [samples/dotnet/proactive/Program.cs](samples/dotnet/proactive/Program.cs)
- [samples/dotnet/proactive/Properties/launchSettings.json](samples/dotnet/proactive/Properties/launchSettings.json)
- [samples/dotnet/proactive/README.md](samples/dotnet/proactive/README.md)
- [samples/dotnet/proactive/appManifest/color.png](samples/dotnet/proactive/appManifest/color.png)
- [samples/dotnet/proactive/appManifest/manifest.json](samples/dotnet/proactive/appManifest/manifest.json)
- [samples/dotnet/proactive/appManifest/outline.png](samples/dotnet/proactive/appManifest/outline.png)
- [samples/dotnet/proactive/appsettings.json](samples/dotnet/proactive/appsettings.json)
- [samples/nodejs/proactive/README.md](samples/nodejs/proactive/README.md)
- [samples/nodejs/proactive/package-lock.json](samples/nodejs/proactive/package-lock.json)
- [samples/nodejs/proactive/package.json](samples/nodejs/proactive/package.json)
- [samples/nodejs/proactive/src/index.ts](samples/nodejs/proactive/src/index.ts)
- [samples/python/proactive/requirements.txt](samples/python/proactive/requirements.txt)
- [samples/python/proactive/src/agent.py](samples/python/proactive/src/agent.py)

</details>



Proactive messaging enables agents to initiate conversations or send notifications independently of user activity. Schedulers, webhooks, background workers, and external event systems use proactive patterns to target existing conversations by storing, retrieving, and continuing conversation references.

---

## Core Concepts and Architecture

Proactive messaging relies on capturing a `Conversation` object (which encapsulates a `ConversationReference` and security claims) during an active turn, persisting it via an `IStorage` provider, and later invoking channel adapter continuation routines.

The architecture comprises three primary responsibilities:
1. **Conversation Capture**: Extracting communication metadata (channel ID, service URL, conversation ID, bot ID, user ID) from incoming `TurnContext` [samples/dotnet/proactive/ProactiveAgent.cs:27]().
2. **Persistence**: Storing references in durable storage (`IStorage`, such as `MemoryStorage` for development) [samples/dotnet/proactive/Program.cs:23]().
3. **Dispatch / Continuation**: Reconstructing an adapter-level turn context using `ContinueConversationAsync` to execute agent logic outside a standard request-response loop [samples/dotnet/proactive/ProactiveAgent.cs:64-68]().

### Diagram: Conversation Capture and Storage Flow
```mermaid
graph TD
    UserActivity[""User Activity / Message""] -->|Triggers turn| TurnCtx[""ITurnContext / TurnContext""]
    TurnCtx -->|Extracts metadata| ConvInit[""new Conversation(turnContext)""]
    ConvInit -->|Passes reference| StoreCall[""Proactive.StoreConversationAsync / storeConversation""]
    StoreCall -->|Sheds state| Storage[""IStorage / MemoryStorage""]

    classDef default font-family:sans-serif;
```
*Sources: [samples/dotnet/proactive/ProactiveAgent.cs:25-31](), [samples/dotnet/proactive/Program.cs:23](), [samples/nodejs/proactive/src/index.ts:21](), [samples/python/proactive/src/agent.py:34]()*

---

## Storing and Retrieving Conversation References

To message a user asynchronously, an agent must first store the conversation reference during an interactive turn. 

### Implementation Details across Languages

- **.NET**: The `Proactive` helper class provides `StoreConversationAsync` and `GetConversationAsync` methods [samples/dotnet/proactive/ProactiveAgent.cs:27,53](). Conversations can also be serialized to JSON using `ProtocolJsonSerializer.ToJson` [samples/dotnet/proactive/ProactiveAgent.cs:36-37]().
- **Node.js**: The `this.proactive.storeConversation` and `this.proactive.getConversation` APIs handle persistence on the `AgentApplication` instance [samples/nodejs/proactive/src/index.ts:53,71]().
- **Python**: The `Conversation.from_turn_context(context)` factory creates conversation objects, which are managed via `agent.proactive.store_conversation` and `agent.proactive.get_conversation` [samples/python/proactive/src/agent.py:91-92,120]().

### Diagram: Proactive Dispatch and Continuation Mapping
```mermaid
graph TD
    HTTPReq[""POST /proactive/sendActivity/{id}""] -->|Invokes endpoint| MapEndpoints[""MapAgentProactiveEndpoints / Express Route""]
    MapEndpoints -->|Retrieves ref| GetConv[""Proactive.GetConversationAsync / get_conversation""]
    GetConv -->|Feeds adapter| ContConv[""ContinueConversationAsync / continue_conversation""]
    ContConv -->|Executes handler| Handler[""OnContinueConversationAsync / on_continue_conversation""]

    classDef default font-family:sans-serif;
```
*Sources: [samples/dotnet/proactive/Program.cs:37](), [samples/dotnet/proactive/ProactiveAgent.cs:53-68](), [samples/nodejs/proactive/src/index.ts:71,156-175](), [samples/python/proactive/src/agent.py:65-68,120-130]()*

---

## REST Endpoints and Webhook Integration

Hosting packages provide pre-built extension methods to expose proactive HTTP endpoints. These endpoints allow external services to post activities directly to stored conversation IDs or raw conversation payloads.

- **.NET Endpoint Mapping**: AspNetCore hosting exposes proactive routes through `MapAgentProactiveEndpoints<T>()` [samples/dotnet/proactive/Program.cs:37]().
- **Node.js Endpoint Mapping**: Express hosting maps custom router handlers like `/proactive/sendActivity/:conversationId` and `/proactive/continue` [samples/nodejs/proactive/src/index.ts:156]().

### Caller Authorization and Security

Proactive HTTP endpoints can bypass normal inbound bot activities, making security critical:
- **Development Mode**: When environment checks indicate development mode (`!app.Environment.IsDevelopment()`), authentication can be optional for local testing with tools like `devtunnel` [samples/dotnet/proactive/Program.cs:37](), [samples/dotnet/proactive/README.md:31-35]().
- **Production Mode**: Outside development, proactive routes enforce JWT validation (`authorizeJWT` / `AddAgentAspNetAuthentication`) and restrict calling application IDs via `AllowedCallers` / `ALLOWED_CALLERS` configuration options [samples/dotnet/proactive/Program.cs:17](), [samples/dotnet/proactive/appsettings.json:12-14](), [samples/nodejs/proactive/src/index.ts:121-124,144]().

*Sources: [samples/dotnet/proactive/Program.cs:17,37](), [samples/dotnet/proactive/README.md:31-35,119](), [samples/dotnet/proactive/appsettings.json:12-14](), [samples/nodejs/proactive/src/index.ts:121-124,144,156]() *

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/auto-signin/AspNetExtensions.cs](samples/dotnet/auto-signin/AspNetExtensions.cs)
- [samples/dotnet/azure-ai-streaming/AspNetExtensions.cs](samples/dotnet/azure-ai-streaming/AspNetExtensions.cs)
- [samples/dotnet/copilotstudio-skill/AspNetExtensions.cs](samples/dotnet/copilotstudio-skill/AspNetExtensions.cs)
- [samples/dotnet/genesys-handoff/AspNetExtensions.cs](samples/dotnet/genesys-handoff/AspNetExtensions.cs)
- [samples/dotnet/multiagent/AspNetExtensions.cs](samples/dotnet/multiagent/AspNetExtensions.cs)
- [samples/dotnet/obo-authorization/AspNetExtensions.cs](samples/dotnet/obo-authorization/AspNetExtensions.cs)
- [samples/dotnet/proactive/AspNetExtensions.cs](samples/dotnet/proactive/AspNetExtensions.cs)
- [samples/dotnet/quickstart/AspNetExtensions.cs](samples/dotnet/quickstart/AspNetExtensions.cs)
- [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs](samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs)

</details>



This page provides a high-level overview of authentication and authorization patterns within the Microsoft 365 Agents SDK. The SDK handles two primary security domains: **bot service authentication** (bot-to-service communication via Azure Bot Service and agent-to-agent protocols) and **user authentication** (user OAuth flows, auto sign-in, and On-Behalf-Of token exchanges).

As a parent page, this section introduces the core concepts and links to detailed child pages for implementation specifics.

---

## Architecture Overview

The authentication stack relies on ASP.NET extension methods, JWT bearer token validation, and connection managers to secure incoming and outgoing activities.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        AspNet["AspNetExtensions.AddAgentAspNetAuthentication"]
        TokenOpt["TokenValidationOptions"]
        MsalMgr["MsalConnectionManager"]
        AgentApp["AgentApplication"]
    end
    
    subgraph "NaturalLanguageSpace"
        Incoming["Incoming Activity"]
        BotSvc["Azure Bot Service"]
        UserOAuth["User OAuth Flow"]
        OBOEx["OBO Token Exchange"]
    end
    
    Incoming --> AspNet
    AspNet --> TokenOpt
    TokenOpt --> AgentApp
    AgentApp --> MsalMgr
    MsalMgr --> BotSvc
    AgentApp --> UserOAuth
    AgentApp --> OBOEx
```
Sources: [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs:42-45](), [samples/dotnet/auto-signin/AspNetExtensions.cs:42-45]()

---

## 3.1 Bot Authentication

Bot authentication verifies the identity of the agent when interacting with the Azure Bot Service or other agents. The SDK uses JWT token validation configured via extensions like `AddAgentAspNetAuthentication` to inspect incoming bearer tokens against expected audiences, tenants, and issuer configurations.

For detailed information on JWT validation, `AspNetExtensions` options, and Azure Bot Service issuer handling, see [Bot Authentication](#3.1).

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Ext["AspNetExtensions.AddAgentAspNetAuthentication"]
        Options["TokenValidationOptions"]
        Constants["AuthenticationConstants"]
    end
    
    subgraph "NaturalLanguageSpace"
        CloudCheck["Verify Issuer & Tenant"]
        Audience["Validate ClientId Audience"]
    end
    
    Ext --> Options
    Options --> Constants
    Constants --> CloudCheck
    CloudCheck --> Audience
```
Sources: [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs:42-45](), [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs:124-144]()

---

## 3.2 User Authentication

User authentication manages OAuth flows, allowing agents to act on behalf of users by acquiring tokens for external APIs like Microsoft Graph or GitHub. Features include auto sign-in handlers, per-route authorization decorators, and sign-in/sign-out lifecycle management.

For detailed flows, auto sign-in configurations, and Graph access patterns, see [User Authentication](#3.2).

Sources: [samples/python/auto-signin/src/agent.py:28-52]()

---

## 3.3 On-Behalf-Of (OBO) Authorization

On-Behalf-Of (OBO) authorization supports token exchange patterns where an agent receives an incoming user token and exchanges it with Microsoft Entra ID for a downstream service token (such as for Microsoft Copilot Studio or custom APIs).

For the complete sequence diagram, scope configurations, and token exchange implementation, see [On-Behalf-Of (OBO) Authorization](#3.3).

Sources: [samples/python/obo-authorization/src/agent.py:27-61]()

---

## 3.4 Agentic Identity

Agentic identity introduces modern agent-to-agent architectures, including Entra Agent ID blueprints, agent identities, agentic users, and sidecar deployment models.

For architectural patterns and sidecar sample configurations, see [Agentic Identity](#3.4).

Sources: [samples/python/obo-authorization/env.TEMPLATE:1-10]()

---

## 3.5 Configuration Schema and Connections

Agents use a canonical JSON configuration schema to manage connections, `connectionsMap`, cloud adapter options, `outboundHostValidator`, and `userAuthorization` handlers. This structure is validated via test harnesses and CI pipelines.

For schema definitions and environment variable mappings, see [Configuration Schema and Connections](#3.5).

Sources: [samples/python/obo-authorization/env.TEMPLATE:1-4]()

---

# Page: Bot Authentication

# Bot Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/Agent Framework/AspNetExtensions.cs](samples/dotnet/Agent Framework/AspNetExtensions.cs)
- [samples/dotnet/Agent Framework/appsettings.Playground.json](samples/dotnet/Agent Framework/appsettings.Playground.json)
- [samples/dotnet/Agent Framework/appsettings.json](samples/dotnet/Agent Framework/appsettings.json)
- [samples/dotnet/auto-signin/AspNetExtensions.cs](samples/dotnet/auto-signin/AspNetExtensions.cs)
- [samples/dotnet/azure-ai-streaming/AspNetExtensions.cs](samples/dotnet/azure-ai-streaming/AspNetExtensions.cs)
- [samples/dotnet/copilot-sdk/AspNetExtensions.cs](samples/dotnet/copilot-sdk/AspNetExtensions.cs)
- [samples/dotnet/copilotstudio-skill/AspNetExtensions.cs](samples/dotnet/copilotstudio-skill/AspNetExtensions.cs)
- [samples/dotnet/genesys-handoff/AspNetExtensions.cs](samples/dotnet/genesys-handoff/AspNetExtensions.cs)
- [samples/dotnet/multiagent/AspNetExtensions.cs](samples/dotnet/multiagent/AspNetExtensions.cs)
- [samples/dotnet/obo-authorization/AspNetExtensions.cs](samples/dotnet/obo-authorization/AspNetExtensions.cs)
- [samples/dotnet/otel/AspNetExtensions.cs](samples/dotnet/otel/AspNetExtensions.cs)
- [samples/dotnet/proactive/AspNetExtensions.cs](samples/dotnet/proactive/AspNetExtensions.cs)
- [samples/dotnet/quickstart/AspNetExtensions.cs](samples/dotnet/quickstart/AspNetExtensions.cs)
- [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs](samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs)

</details>



Bot authentication establishes the service identity of your agent and enables secure communication with Azure Bot Service (ABS) and agent-to-agent callers. This page documents JWT token validation, `AspNetExtensions` token validation options, and Azure Bot Service issuer handling.

Bot authentication is distinct from user authentication. For user OAuth flows, see [User Authentication](#3.2). For token exchange patterns, see [On-Behalf-Of (OBO) Authorization](#3.3). For agentic identity patterns, see [Agentic Identity](#3.4).

## Core Authentication Components and AspNetExtensions

In .NET agent hosts, authentication is wired up through extension methods on `IHostApplicationBuilder` and `IServiceCollection` provided by `AspNetExtensions`. These extensions configure JWT bearer token validation using `TokenValidationOptions` and handle OpenID Connect metadata caching via `_openIdMetadataCache`.

```mermaid
graph TB
    subgraph "Application Hosting"
        Builder["IHostApplicationBuilder<br/>Program.cs"]
        Services["IServiceCollection"]
    end
    
    subgraph "AspNetExtensions Class"
        AddAgentAspNetAuth["AspNetExtensions.AddAgentAspNetAuthentication()"]
        ReadConfig["IConfiguration.GetSection('TokenValidation')"]
        ValidateOpts["TokenValidationOptions"]
    end
    
    subgraph "Authentication Pipeline"
        JwtBearer["JwtBearerDefaults<br/>AuthenticationScheme"]
        OpenIdConfig["OpenIdConnectConfiguration<br/>_openIdMetadataCache"]
    end
    
    Builder -->|Calls extension| AddAgentAspNetAuth
    AddAgentAspNetAuth --> ReadConfig
    ReadConfig --> ValidateOpts
    ValidateOpts --> JwtBearer
    JwtBearer --> OpenIdConfig
```

Sources: [samples/dotnet/Agent Framework/AspNetExtensions.cs:23-45](), [samples/dotnet/Agent Framework/AspNetExtensions.cs:88-106]()

### Key Classes and Functions

| Class / Method | File Path | Role |
|----------------|-----------|------|
| `AspNetExtensions` | `samples/dotnet/Agent Framework/AspNetExtensions.cs:23` | Static class providing `AddAgentAspNetAuthentication` extension methods for ASP.NET Core DI. |
| `IsBotFrameworkIssuer(string issuer)` | `samples/dotnet/Agent Framework/AspNetExtensions.cs:27` | Evaluates whether an incoming token issuer matches known Bot Framework token issuers across public, government, and China clouds. |
| `TokenValidationOptions` | `samples/dotnet/Agent Framework/AspNetExtensions.cs:97` | Configuration model holding audiences, tenant IDs, valid issuers, and sovereign cloud flags (`IsGov`, `AzureBotServiceOnly`). |
| `_openIdMetadataCache` | `samples/dotnet/Agent Framework/AspNetExtensions.cs:25` | Concurrent dictionary caching `ConfigurationManager<OpenIdConnectConfiguration>` instances for metadata retrieval. |

Sources: [samples/dotnet/Agent Framework/AspNetExtensions.cs:23-33](), [samples/dotnet/Agent Framework/AspNetExtensions.cs:90-98]()

## Azure Bot Service Issuer Handling

Incoming HTTP POST requests to `/api/messages` carry a JWT bearer token in the `Authorization` header. The SDK validates these tokens against trusted issuers associated with Azure Bot Service. 

### Issuer Validation Flow

```mermaid
graph TB
    subgraph "Request Processing"
        IncomingReq["HTTP POST /api/messages<br/>Authorization: Bearer JWT"]
        JwtMiddleware["JwtBearerMiddleware"]
    end
    
    subgraph "Issuer Verification"
        CheckIssuer["IsBotFrameworkIssuer(issuer)<br/>AspNetExtensions.cs"]
        PublicIssuer["AuthenticationConstants.BotFrameworkTokenIssuer"]
        GovIssuer["AuthenticationConstants.GovBotFrameworkTokenIssuer"]
        ChinaIssuer["AuthenticationConstants.ChinaBotFrameworkTokenIssuer"]
    end
    
    subgraph "Outcome"
        Valid["Token Issuer Validated<br/>Proceed to AgentApplication"]
        Rejected["Issuer Untrusted<br/>Unauthorized 401"]
    end
    
    IncomingReq --> JwtMiddleware
    JwtMiddleware --> CheckIssuer
    CheckIssuer --> PublicIssuer
    CheckIssuer --> GovIssuer
    CheckIssuer --> ChinaIssuer
    
    PublicIssuer --> Valid
    GovIssuer --> Valid
    ChinaIssuer --> Valid
    
    CheckIssuer -.->|Unmatched| Rejected
```

Sources: [samples/dotnet/Agent Framework/AspNetExtensions.cs:27-32]()

The `IsBotFrameworkIssuer` function explicitly checks against:
- `AuthenticationConstants.BotFrameworkTokenIssuer` (Public cloud)
- `AuthenticationConstants.GovBotFrameworkTokenIssuer` (Government cloud)
- `AuthenticationConstants.ChinaBotFrameworkTokenIssuer` (China cloud)

If `AzureBotServiceOnly` is set to `true` in `TokenValidationOptions`, non-ABS callers (such as general Entra ID service-to-service callers) are rejected at issuer validation before reaching any `AllowedCallers` policy checks.

Sources: [samples/dotnet/Agent Framework/AspNetExtensions.cs:27-32](), [samples/dotnet/Agent Framework/AspNetExtensions.cs:127-139]()

## Configuration and Connection Mapping

Agent authentication requires configuring both token validation parameters and outbound service connections (used when the agent communicates back to ABS or external services).

### Configuration Schema

The `TokenValidation` and `Connections` sections structure the required parameters in application configuration files:

```json
{
  "TokenValidation": {
    "Audiences": [
      "{{ClientId}}"
    ],
    "TenantId": "{{TenantId}}"
  },
  "Connections": {
    "BotServiceConnection": {
      "Settings": {
        "AuthType": "UserManagedIdentity",
        "AuthorityEndpoint": "https://login.microsoftonline.com/{{BOT_TENANT_ID}}",
        "ClientId": "{{BOT_ID}}",
        "Scopes": [
          "https://api.botframework.com/.default"
        ]
      }
    }
  },
  "ConnectionsMap": [
    {
      "ServiceUrl": "*",
      "Connection": "BotServiceConnection"
    }
  ]
}
```

Sources: [samples/dotnet/Agent Framework/appsettings.json:7-47]()

### Supported Authentication Types

The `AuthType` property within connection settings determines how outbound tokens are acquired:
- `ClientSecret`: Uses a client secret paired with `ClientId`.
- `ClientCertificate`: Uses a client certificate.
- `UserManagedIdentity` / `SystemManagedIdentity`: Leverages Azure managed identities without stored credentials.

Sources: [samples/dotnet/Agent Framework/appsettings.json:30-41]()

Sources: [samples/dotnet/Agent Framework/AspNetExtensions.cs:1-423](), [samples/dotnet/Agent Framework/appsettings.json:1-56](), [samples/dotnet/Agent Framework/appsettings.Playground.json:1-36]()

---

# Page: User Authentication

# User Equal Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/auto-signin/README.md](samples/dotnet/auto-signin/README.md)
- [samples/dotnet/copilotstudio-skill/README.md](samples/dotnet/copilotstudio-skill/README.md)
- [samples/dotnet/obo-authorization/README.md](samples/dotnet/obo-authorization/README.md)
- [samples/dotnet/quickstart/MyAgent.cs](samples/dotnet/quickstart/MyAgent.cs)
- [samples/dotnet/quickstart/README.md](samples/dotnet/quickstart/README.md)
- [samples/dotnet/quickstart/appManifest/manifest.json](samples/dotnet/quickstart/appManifest/manifest.json)
- [samples/nodejs/auto-signin/README.md](samples/nodejs/auto-signin/README.md)
- [samples/nodejs/auto-signin/env.TEMPLATE](samples/nodejs/auto-signin/env.TEMPLATE)
- [samples/nodejs/auto-signin/src/index.ts](samples/nodejs/auto-signin/src/index.ts)
- [samples/nodejs/auto-signin/src/userGraphClient.ts](samples/nodejs/auto-signin/src/userGraphClient.ts)
- [samples/nodejs/auto-signin/tsconfig.json](samples/nodejs/auto-signin/tsconfig.json)
- [samples/nodejs/azure-ai-streaming/tsconfig.json](samples/nodejs/azure-ai-streaming/tsconfig.json)
- [samples/nodejs/cards/README.md](samples/nodejs/cards/README.md)
- [samples/nodejs/copilotstudio-skill/README.md](samples/nodejs/copilotstudio-skill/README.md)
- [samples/nodejs/multi-turn-prompt/README.md](samples/nodejs/multi-turn-prompt/README.md)
- [samples/nodejs/obo-authorization/README.md](samples/nodejs/obo-authorization/README.md)
- [samples/python/auto-signin/env.TEMPLATE](samples/python/auto-signin/env.TEMPLATE)
- [samples/python/auto-signin/requirements.txt](samples/python/auto-signin/requirements.txt)
- [samples/python/auto-signin/src/github_api_client.py](samples/python/auto-signin/src/github_api_client.py)
- [samples/python/auto-signin/src/user_graph_client.py](samples/python/auto-signin/src/user_graph_client.py)

</details>



## Purpose and Scope

This document describes how to implement user authentication in agents built with the Microsoft 365 Agents SDK. It covers configuring authentication settings, setting up OAuth connections in Azure Bot Service, implementing different authentication flows (such as automatic sign-in and per-route sign-in), and using acquired tokens to access protected resources (like Microsoft Graph APIs) on behalf of users.

For information about authenticating the agent/bot itself (service-to-service authentication), see [Bot Authentication](#3.1).

Sources:
- [samples/nodejs/auto-signin/README.md:1-13]()
- [samples/dotnet/auto-signin/README.md:1-11]()

---

## Authentication Overview

User authentication in the Agents SDK enables agents to access protected resources on behalf of users. The SDK integrates with Azure Bot Service's OAuth capabilities, providing secure token management and standardized authentication flows through classes like `AgentApplication`, the authorization subsystem, and connection managers (`MsalConnectionManager`) [samples/nodejs/auto-signin/src/index.ts:10-21]().

---

## Authentication Flow Sequence

```mermaid
sequenceDiagram
    participant "User" as User
    participant "AutoSignInDemo" as AgentApplication
    participant "Authorization" as AuthorizationCoordinator
    participant "AzureBotService" as AzureBot
    participant "MicrosoftEntra" as Entra
    participant "ProtectedResource" as Resource
    
    User->>AgentApplication: "Send message or command (-me)"
    AgentApplication->>Authorization: "getToken(context, handlerName)"
    
    alt Token Available
        Authorization->>AgentApplication: "Return cached TokenResponse"
    else No Token - Auto SignIn
        Authorization->>AzureBot: "Request OAuth token/challenge"
        AzureBot->>User: "Present OAuth sign-in card"
        User->>Entra: "Authenticate & Consent"
        Entra->>AzureBot: "Return authorization code / token"
        AzureBot->>Authorization: "Store & return token response"
        Authorization->>AgentApplication: "Return TokenResponse"
    else Manual Sign-In / Failure
        Authorization->>AgentApplication: "Trigger onSignInFailure or sign-in prompt"
    end
    
    AgentApplication->>Resource: "API call using user token"
    Resource->>AgentApplication: "Return protected data"
    AgentApplication->>User: "Display formatted response / card"
```

Sources:
- [samples/nodejs/auto-signin/src/index.ts:18-44]()
- [samples/nodejs/auto-signin/README.md:5-13]()

---

## Authentication Methods

The SDK supports multiple authentication patterns tailored to different agent architectures:

### 1. Automatic Sign-In
With automatic sign-in enabled, the SDK attempts to acquire a token for incoming activities transparently using a default authorization handler.
- **Node.js Configuration (`env.TEMPLATE`):**
  ```env
  AgentApplication__UserAuthorization__Handlers__graph__Settings__title=Graph Sign In
  AgentApplication__UserAuthorization__Handlers__graph__Settings__text=Sign in with Microsoft Graph   
  AgentApplication__UserAuthorization__Handlers__graph__Settings__azureBotOAuthConnectionName=<connection_name>
  ```
- **Code Usage:** [samples/nodejs/auto-signin/src/index.ts:36-44]()

### 2. Per-Route Authentication
You can assign specific authentication handlers to particular message routes or commands. For instance, requiring a `graph` token only when the user invokes `-me`:
```ts
this.onMessage('-me', this._profileRequest, ['graph'])
this.onMessage('-logout', this._logout)
``` [samples/nodejs/auto-signin/src/index.ts:18-19]()

### 3. Multi-Provider Authentication
Agents can configure multiple named handlers (e.g., `graph`, `github`) to manage distinct identity providers simultaneously [samples/nodejs/auto-signin/env.TEMPLATE:9-11]().

Sources:
- [samples/nodejs/auto-signin/src/index.ts:10-45]()
- [samples/nodejs/auto-signin/env.TEMPLATE:1-13]()

---

## SDK Authentication Architecture

```mermaid
graph TD
    subgraph "Agent Application Space"
        AutoSignInDemo["AutoSignInDemo (AgentApplication)"]
        TurnContext["TurnContext"]
        TurnState["TurnState"]
        CardFactory["CardFactory"]
        getUserInfo["getUserInfo (userGraphClient.ts)"]
    end
    
    subgraph "SDK Authorization & Hosting"
        Authorization["Authorization Subsystem"]
        startServer["startServer (@microsoft/agents-hosting-express)"]
        MemoryStorage["MemoryStorage"]
    end
    
    subgraph "External Identity Services"
        AzureBotOAuth["Azure Bot Service OAuth Connection"]
        MicrosoftGraphAPI["Microsoft Graph API (/me)"]
    end
    
    AutoSignInDemo -->|"uses"| Authorization
    AutoSignInDemo -->|"receives"| TurnContext
    AutoSignInDemo -->|"receives"| TurnState
    AutoSignInDemo -->|"calls"| getUserInfo
    getUserInfo -->|"requests token"| MicrosoftGraphAPI
    Authorization -->|"manages state via"| MemoryStorage
    Authorization -->|"communicates with"| AzureBotOAuth
    startServer -->|"hosts"| AutoSignInDemo
```

Sources:
- [samples/nodejs/auto-signin/src/index.ts:4-47]()
- [samples/nodejs/auto-signin/src/userGraphClient.ts:12-33]()

---

## Core Authentication Classes & Functions

| Entity / Symbol | File Path | Role & Description |
|----------------|-----------|--------------------|
| `AutoSignInDemo` | `samples/nodejs/auto-signin/src/index.ts` [samples/nodejs/auto-signin/src/index.ts:10-45]() | Main agent application class extending `AgentApplication<TurnState>`. Registers auth handlers and message routes. |
| `getUserInfo` | `samples/nodejs/auto-signin/src/userGraphClient.ts` [samples/nodejs/auto-signin/src/userGraphClient.ts:12-33]() | Fetches user profile and photo from Microsoft Graph using a cached token provider. |
| `CachedAuthProvider` | `samples/nodejs/auto-signin/src/userGraphClient.ts` [samples/nodejs/auto-signin/src/userGraphClient.ts:7-10]() | Implements `@microsoft/microsoft-graph-client` `AuthenticationProvider` interface using a raw bearer token. |
| `startServer` | `@microsoft/agents-hosting-express` [samples/nodejs/auto-signin/src/index.ts:4]() | Bootstraps the Express web server hosting the agent application. |

Sources:
- [samples/nodejs/auto-signin/src/index.ts:1-47]()
- [samples/nodejs/auto-signin/src/userGraphClient.ts:1-34]()

---

## Configuring User Authentication

### Environment and App Settings Configuration
Configure your service connections and user authorization handlers in `.env` (Node.js) or `appsettings.json` (.NET).

- **Node.js Environment Setup (`env.TEMPLATE`)**:
  ```env
  connections__serviceConnection__settings__clientId=<App ID>
  connections__serviceConnection__settings__clientSecret=<Client Secret>
  connections__serviceConnection__settings__tenantId=<Tenant ID>
  
  AgentApplication__UserAuthorization__Handlers__graph__Settings__title=Graph Sign In
  AgentApplication__UserAuthorization__Handlers__graph__Settings__text=Sign in with Microsoft Graph   
  AgentApplication__UserAuthorization__Handlers__graph__Settings__azureBotOAuthConnectionName=<OAuth Connection Name>
  ``` [samples/nodejs/auto-signin/env.TEMPLATE:1-12]()

- **.NET AppSettings Setup (`appsettings.json`)**:
  ```json
  "AgentApplication": {
    "UserAuthorization": {
      "DefaultHandlerName": "auto",
      "AutoSignIn": true,
      "Handlers": {
        "auto": {
          "Settings": {
            "AzureBotOAuthConnectionName": "{{connection_name}}",
            "Title": "SignIn for Sample",
            "Text": "Please sign in and send the 6-digit code"
          }
        }
      }
    }
  }
  ``` [samples/dotnet/auto-signin/README.md:41-62]()

Sources:
- [samples/nodejs/auto-signin/env.TEMPLATE:1-12]()
- [samples/dotnet/auto-signin/README.md:38-67]()

---

## Using Authentication in Code

### Token Retrieval and Profile Requests
When a user invokes a protected command (such as `-me`), the agent retrieves the user's token via `this.authorization.getToken(context, 'graph')` and passes it to the Microsoft Graph client [samples/nodejs/auto-signin/src/index.ts:36-44]().

```ts
  private _profileRequest = async (context: TurnContext, state: TurnState): Promise<void> => {
    const userTokenResponse = await this.authorization.getToken(context, 'graph')
    const userTemplate = (await import('./userProfileCard.json', { with: { type: 'json' } })).default
    const template = new Template(userTemplate)
    const userInfo = await getUserInfo(userTokenResponse?.token!)
    const card = template.expand(userInfo)
    const activity = MessageFactory.attachment(CardFactory.adaptiveCard(card))
    await context.sendActivity(activity)
  }
``` [samples/nodejs/auto-signin/src/index.ts:36-44]()

### Handling Sign-Out and Sign-In Failures
Agents can register hooks for sign-out and sign-in errors [samples/nodejs/auto-signin/src/index.ts:15-26]():
```ts
    this.authorization.onSignInFailure(this._singinFailure)
    this.onMessage('-logout', this._logout)
``` [samples/nodejs/auto-signin/src/index.ts:15-19]()

```ts
  private _logout = async (context: TurnContext, state: TurnState): Promise<void> => {
    await this.authorization.signOut(context, state)
    await context.sendActivity(MessageFactory.text('user logged out'))
  }
``` [samples/nodejs/auto-signin/src/index.ts:23-26]()

Sources:
- [samples/nodejs/auto-signin/src/index.ts:10-45]()
- [samples/nodejs/auto-signin/src/userGraphClient.ts:7-33]()

---

## Troubleshooting and Local Development

1. **Local Tunneling & Auth Constraints**: When testing locally with tools like `dev tunnels`, ensure anonymous access is allowed (`devtunnel host -p 3978 --allow-anonymous`) and use `ClientSecret` or `Certificate` authentication types [samples/nodejs/auto-signin/README.md:60-64]().
2. **OAuth Redirect URLs**: Ensure your Azure Bot OAuth connection callback URL points correctly to `https://token.botframework.com/.auth/web/redirect` [samples/nodejs/auto-signin/README.md:27-29]().
3. **Scopes**: Verify that the requested scopes match the permissions granted in your Entra ID app registration.

Sources:
- [samples/nodejs/auto-signin/README.md:15-68]()
- [samples/dotnet/auto-signin/README.md:33-80]()

---

# Page: On-Behalf-Of (OBO) Authorization

# On-Behalf-Of (OBO) Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/nodejs/copilotstudio-skill/package-lock.json](samples/nodejs/copilotstudio-skill/package-lock.json)
- [samples/nodejs/copilotstudio-skill/package.json](samples/nodejs/copilotstudio-skill/package.json)
- [samples/nodejs/multi-turn-prompt/package-lock.json](samples/nodejs/multi-turn-prompt/package-lock.json)
- [samples/nodejs/multi-turn-prompt/package.json](samples/nodejs/multi-turn-prompt/package.json)
- [samples/nodejs/obo-authorization/package-lock.json](samples/nodejs/obo-authorization/package-lock.json)
- [samples/nodejs/obo-authorization/package.json](samples/nodejs/obo-authorization/package.json)
- [samples/python/auto-signin/src/agent.py](samples/python/auto-signin/src/agent.py)
- [samples/python/obo-authorization/env.TEMPLATE](samples/python/obo-authorization/env.TEMPLATE)
- [samples/python/obo-authorization/requirements.txt](samples/python/obo-authorization/requirements.txt)
- [samples/python/obo-authorization/src/agent.py](samples/python/obo-authorization/src/agent.py)
- [samples/python/obo-authorization/src/main.py](samples/python/obo-authorization/src/main.py)
- [samples/python/obo-authorization/src/start_server.py](samples/python/obo-authorization/src/start_server.py)

</details>



## Purpose and Scope

This document details the On-Behalf-Of (OBO) token exchange flow for accessing downstream services on behalf of authenticated users in Microsoft 365 Agents. The OBO pattern enables agents to obtain tokens for downstream services (such as Microsoft Graph, Power Platform APIs, or Copilot Studio) using the user's identity context while maintaining proper security boundaries.

Sources: [samples/python/obo-authorization/src/agent.py:1-62]()

---

## Overview

The OBO authorization flow allows an agent to exchange a user token obtained through OAuth for a new token that can access a different service. This is essential when an agent needs to call downstream APIs on behalf of the user while maintaining the user's permissions and identity context using core hosting and authentication classes [samples/python/obo-authorization/src/agent.py:8-24]().

**Key Characteristics:**
- Exchanges a user-delegated token for a service-specific token via `Authorization.exchange_token()` [samples/python/obo-authorization/src/agent.py:58]()
- Maintains user identity and permissions across service boundaries
- Requires specific Azure AD application permissions and scopes configured in environment variables [samples/python/obo-authorization/env.TEMPLATE:1-13]()

Sources: [samples/python/obo-authorization/src/agent.py:45-62]()

---

## Token Exchange Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant AgentApplication as "AgentApplication"
    participant Authorization as "Authorization"
    participant MsalConnectionManager as "MsalConnectionManager"
    participant AAD as "Azure AD"
    participant CopilotClient as "CopilotClient"
    
    User->>AgentApplication: "Send Message Activity"
    AgentApplication->>Authorization: "Check auth / get_token"
    Authorization->>MsalConnectionManager: "Retrieve cached user token"
    
    alt Token Exchange Required
        AgentApplication->>Authorization: "exchange_token(context, scopes, connection_name)"
        Authorization->>AAD: "OBO Token Request (User Token + Target Scopes)"
        AAD->>Authorization: "Issued Downstream OBO Token"
        Authorization->>AgentApplication: "TokenResponse"
    end
    
    AgentApplication->>CopilotClient: "Initialize client with OBO token"
    CopilotClient->>User: "Send API response/activity"
```

**OBO Token Exchange Process**

The sequence above illustrates how components like `AgentApplication`, `Authorization`, `MsalConnectionManager`, and `CopilotClient` interact during the OBO flow:

1. **Activity Receipt**: Incoming messages are intercepted by `AgentApplication` [samples/python/obo-authorization/src/agent.py:77]()
2. **Token Retrieval**: `Authorization` queries `MsalConnectionManager` for the user's session token [samples/python/obo-authorization/src/agent.py:32-34]()
3. **OBO Exchange**: `AGENT_APP.auth.exchange_token()` is invoked with target scopes [samples/python/obo-authorization/src/agent.py:58]()
4. **Downstream Client Binding**: The resulting token is passed to downstream clients like `CopilotClient` [samples/python/obo-authorization/src/agent.py:59]()

Sources: [samples/python/obo-authorization/src/agent.py:32-61](), [samples/python/obo-authorization/src/start_server.py:10-27]()

---

## Configuration Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Deployment Space"]
        BotReg["Bot Identity App Registration"]
        OboReg["OBO App Registration"]
        AzureBot["Azure Bot Service OAuth Connection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EnvConfig["load_configuration_from_env()"]
        MsalMgr["MsalConnectionManager"]
        AuthClass["Authorization"]
        AppClass["AgentApplication"]
        Adapter["CloudAdapter"]
    end

    BotReg -.->|"Environment Config"| EnvConfig
    OboReg -.->|"Environment Config"| EnvConfig
    AzureBot -.->|"OAuth Settings"| EnvConfig

    EnvConfig --> MsalMgr
    MsalMgr --> AuthClass
    AuthClass --> AppClass
    MsalMgr --> Adapter
    AppClass --> AuthClass

    style BotReg fill:#f9f9f9
    style OboReg fill:#f9f9f9
    style AzureBot fill:#f9f9f9
    style EnvConfig fill:#f9f9f9
    style MsalMgr fill:#f9f9f9
    style AuthClass fill:#f9f9f9
    style AppClass fill:#f9f9f9
    style Adapter fill:#f9f9f9
```

**Configuration Component Mapping**

The architecture bridges deployment environment configurations with Python and Node.js hosting classes:

| Component | Configuration Key Pattern | Code Entity / Class |
|-----------|------------------|---------------------|
| Bot Identity | `CONNECTIONS__SERVICE_CONNECTION__SETTINGS__*` | `MsalConnectionManager` [samples/python/obo-authorization/src/agent.py:32]() |
| OBO Connection | `CONNECTIONS__MCS__SETTINGS__*` | `Authorization` [samples/python/obo-authorization/src/agent.py:34]() |
| Auth Handler | `AGENTAPPLICATION__USERAUTHORIZATION__HANDLERS__*` | `AgentApplication` [samples/python/obo-authorization/src/agent.py:36-38]() |

Sources: [samples/python/obo-authorization/env.TEMPLATE:1-13](), [samples/python/obo-authorization/src/agent.py:28-38]()

---

## SDK Implementation

### Python Implementation

The Python SDK implements OBO through the `Authorization` class, `MsalConnectionManager`, and helper functions in `AgentApplication`:

```mermaid
graph LR
    Config["load_configuration_from_env()"] --> Msal["MsalConnectionManager"]
    Msal --> Auth["Authorization"]
    Auth --> App["AgentApplication"]
    App --> Exchange["auth.exchange_token()"]
```

**Initialization and Token Exchange:**

[samples/python/obo-authorization/src/agent.py:28-38]() sets up the storage, connection manager, and application wrapper:
```python
agents_sdk_config = load_configuration_from_env(environ)
STORAGE = MemoryStorage()
CONNECTION_MANAGER = MsalConnectionManager(**agents_sdk_config)
ADAPTER = CloudAdapter(connection_manager=CONNECTION_MANAGER)
AUTHORIZATION = Authorization(STORAGE, CONNECTION_MANAGER, **agents_sdk_config)
AGENT_APP = AgentApplication[TurnState](
    storage=STORAGE, adapter=ADAPTER, authorization=AUTHORIZATION, **agents_sdk_config
)
```

[samples/python/obo-authorization/src/agent.py:45-61]() demonstrates the OBO exchange for Copilot Studio:
```python
async def get_client(context: TurnContext) -> CopilotClient:
    settings = ConnectionSettings(...)
    scope = PowerPlatformEnvironment.get_token_audience(settings)
    token_response = await AGENT_APP.auth.exchange_token(context, [scope], "MCS")
    mcs_client = CopilotClient(settings, token_response.token)
    return mcs_client
```

Sources: [samples/python/obo-authorization/src/agent.py:28-61]()

---

## Common Use Cases

### Accessing Microsoft Copilot Studio

The primary OBO scenario demonstrated in the python and node samples is connecting to downstream Copilot Studio agents using `CopilotClient` and `ConnectionSettings` [samples/python/obo-authorization/src/agent.py:19-24]().

**Required Scopes:**
- Dynamically resolved via `PowerPlatformEnvironment.get_token_audience(settings)` [samples/python/obo-authorization/src/agent.py:55]()
- Exchanged using `AGENT_APP.auth.exchange_token(context, [scope], "MCS")` [samples/python/obo-authorization/src/agent.py:58]()

Sources: [samples/python/obo-authorization/src/agent.py:45-61]()

---

## Configuration Requirements

### Environment Variables Structure

The python and node samples rely on specific environment templates defining connection credentials and authorization settings.

**Python Configuration Template Reference:**
[samples/python/obo-authorization/env.TEMPLATE:1-13]() defines service and MCS connection settings:
```bash
CONNECTIONS__SERVICE_CONNECTION__SETTINGS__CLIENTID=
CONNECTIONS__SERVICE_CONNECTION__SETTINGS__CLIENTSECRET=
CONNECTIONS__SERVICE_CONNECTION__SETTINGS__TENANTID=

CONNECTIONS__MCS__SETTINGS__CLIENTID=
CONNECTIONS__MCS__SETTINGS__CLIENTSECRET=
CONNECTIONS__MCS__SETTINGS__TENANTID=

AGENTAPPLICATION__USERAUTHORIZATION__HANDLERS__MCS__SETTINGS__AZUREBOTOAUTHCONNECTIONNAME=
AGENTAPPLICATION__USERAUTHORIZATION__HANDLERS__MCS__SETTINGS__OBOCONNECTIONNAME=MCS
```

Sources: [samples/python/obo-authorization/env.TEMPLATE:1-13]()

---

## Security Considerations

### Token Scope Minimization

Always request the minimum required scopes for the downstream service. Avoid broad scopes unless required for application features.

### Token Caching and Exchange Frequency

Tokens are managed via `MsalConnectionManager` and `Authorization`, but developers should be mindful of how often `exchange_token` is called:
```python
# where are exchanging the token every time. You can be smarter about this.
token_response = await AGENT_APP.auth.exchange_token(context, [scope], "MCS")
```
Implement caching logic at the application layer or turn state if high-frequency downstream calls occur within a single conversation turn.

Sources: [samples/python/obo-authorization/src/agent.py:32-34](), [samples/python/obo-authorization/src/agent.py:57-58]()

---

## Authentication Handler Registration

Decorators or routing options allow binding specific handlers to auth requirements.

**Python Message Decorator with Auth Handler:**
[samples/python/obo-authorization/src/agent.py:77]() enforces the `"MCS"` auth handler on incoming patterns:
```python
@AGENT_APP.message(re.compile(r".*"), auth_handlers=["MCS"])
async def default_handler(context: TurnContext, _state: TurnState):
    ...
```

Sources: [samples/python/obo-authorization/src/agent.py:77-82]()

---

# Page: Agentic Identity

# Agentic Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/cd-samples.yml](.github/workflows/cd-samples.yml)
- [.github/workflows/pullrequestlabeler-trigger.yml](.github/workflows/pullrequestlabeler-trigger.yml)
- [.github/workflows/pullrequestlabeler.yml](.github/workflows/pullrequestlabeler.yml)
- [samples/dotnet/entra-agent-id-sidecar/.dockerignore](samples/dotnet/entra-agent-id-sidecar/.dockerignore)
- [samples/dotnet/entra-agent-id-sidecar/.gitignore](samples/dotnet/entra-agent-id-sidecar/.gitignore)
- [samples/dotnet/entra-agent-id-sidecar/CallerCard.cs](samples/dotnet/entra-agent-id-sidecar/CallerCard.cs)
- [samples/dotnet/entra-agent-id-sidecar/Dockerfile](samples/dotnet/entra-agent-id-sidecar/Dockerfile)
- [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs](samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs)
- [samples/dotnet/entra-agent-id-sidecar/Program.cs](samples/dotnet/entra-agent-id-sidecar/Program.cs)
- [samples/nodejs/copilotstudio-webchat-react/.gitignore](samples/nodejs/copilotstudio-webchat-react/.gitignore)
- [samples/nodejs/copilotstudio-webchat-react/apphost/tsconfig.apphost.json](samples/nodejs/copilotstudio-webchat-react/apphost/tsconfig.apphost.json)
- [samples/nodejs/copilotstudio-webchat-react/aspire.config.json](samples/nodejs/copilotstudio-webchat-react/aspire.config.json)
- [samples/nodejs/copilotstudio-webchat-react/src/index.tsx](samples/nodejs/copilotstudio-webchat-react/src/index.tsx)
- [samples/nodejs/copilotstudio-webchat-react/tsconfig.json](samples/nodejs/copilotstudio-webchat-react/tsconfig.json)
- [samples/nodejs/entra-agent-id-sidecar/package-lock.json](samples/nodejs/entra-agent-id-sidecar/package-lock.json)
- [samples/nodejs/entra-agent-id-sidecar/package.json](samples/nodejs/entra-agent-id-sidecar/package.json)
- [samples/python/entra-agent-id-sidecar/requirements.txt](samples/python/entra-agent-id-sidecar/requirements.txt)

</details>



## Purpose and Scope

This document explains the three-tier agentic identity architecture used by the Microsoft 365 Agents SDK to enable autonomous agents that can act like users within the Microsoft 365 ecosystem. The architecture consists of Agent ID Blueprints, Agent Identities, and Agentic Users, alongside sidecar sample implementations (`entra-agent-id-sidecar`) across .NET, Node.js, and Python.

This page covers identity concepts specific to autonomous agent operations. For general bot authentication, see [Bot Authentication](#3.1). For user authentication and OAuth flows, see [User Authentication](#3.2). For On-Behalf-Of token exchange, see [On-Behalf-Of (OBO) Authorization](#3.3).

Sources: `samples/dotnet/entra-agent-id-sidecar/Program.cs:1-26]`, `samples/python/entra-agent-id-sidecar/requirements.txt:1-8]()

## Overview: Three-Tier Identity Architecture

The Microsoft 365 Agents SDK implements a hierarchical identity model that allows autonomous agents to operate with user-like privileges while maintaining clear authorization boundaries. This model consists of three distinct identity layers, each with specific capabilities and restrictions.

### Identity Hierarchy

```mermaid
graph TB
    AAD["Azure Active Directory Tenant"]
    Blueprint["Agent ID Blueprint<br/>Application Registration"]
    AI1["Agent Identity<br/>Service Principal 1"]
    AI2["Agent Identity<br/>Service Principal 2"]
    AU1["Agentic User 1<br/>Autonomous Identity"]
    AU2["Agentic User 2<br/>Autonomous Identity"]
    TokenProvider["IAgenticTokenProvider"]
    InstanceToken["Agentic Instance Token"]
    UserToken["Agentic User Token"]

    AAD --> Blueprint
    Blueprint --> AI1
    Blueprint --> AI2
    AI1 --> AU1
    AI2 --> AU2
    Blueprint -. "FIC Impersonation" .-> TokenProvider
    TokenProvider --> InstanceToken
    TokenProvider --> UserToken
```

**Sources:** `samples/dotnet/entra-agent-id-sidecar/Program.cs:1-26]()`

The hierarchy operates as follows:

| Layer | Type | Scope | Purpose |
|-------|------|-------|---------|
| **Agent ID Blueprint** | Application Registration | Single application across tenants | Defines agent logic, creates and manages child Agent Identities |
| **Agent Identity** | Service Principal | Single tenant, multiple per Blueprint | Represents agent instances, derived from Blueprint |
| **Agentic User** | Autonomous Identity | Single tenant, tied to specific Agent Identity | Acts like user account with mailbox, chat participation, etc. |

## Entra Agent ID Sidecar Samples

The repository includes sidecar samples demonstrating how agents integrate with Entra Agent ID authentication and hosting sidecars. In .NET, configuration is handled via `WebApplicationBuilder` extensions in `Program.cs` and subclasses of `AgentApplication` like `EchoAgent` [samples/dotnet/entra-agent-id-sidecar/Program.cs:10-16](), [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:14-24]().

### Code-to-System Architecture Bridge

The following diagram bridges natural language descriptions of the Entra Agent ID sidecar architecture with exact code entities (`Program.cs`, `EchoAgent`, `AgentApplication`) found in the codebase.

```mermaid
graph TB
    subgraph "Hosting Space"
        Prog["Program.cs<br/>WebApplicationBuilder"]
        Builder["builder.AddAgentDefaults()<br/>.AddAgent<EchoAgent>()"]
        Auth["AddAgentAuthorization()<br/>AddAgentAspNetAuthentication()"]
        AppUse["app.UseAgents()<br/>app.MapDefaultAgentEndpoints()"]
    end

    subgraph "Agent Logic Space"
        Echo["EchoAgent.cs<br/>class EchoAgent : AgentApplication"]
        MsgHandler["OnActivity(ActivityTypes.Message)<br/>OnMessageAsync()"]
        Welcome["OnConversationUpdate()<br/>WelcomeMessageAsync()"]
    end

    Prog --> Builder
    Builder --> Auth
    Prog --> AppUse
    Auth --> Echo
    Echo --> MsgHandler
    Echo --> Welcome
```

**Sources:** `samples/dotnet/entra-agent-id-sidecar/Program.cs:10-25]()`, `samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:14-24]()`

### Python and Node.js Sidecar Packaging

Similarly, Python and Node.js samples configure hosting and Entra authentication sidecars through dedicated package dependencies. For instance, Python uses `microsoft-agents-hosting-aiohttp` and `microsoft-agents-authentication-entra-auth-sidecar` [samples/python/entra-agent-id-sidecar/requirements.txt:4-6](), while Node.js relies on `@microsoft/agents-hosting-express` [samples/nodejs/entra-agent-id-sidecar/package.json:14]().

```mermaid
graph LR
    subgraph "Python Package Space"
        ReqPython["requirements.txt<br/>microsoft-agents-authentication-entra-auth-sidecar"]
    end

    subgraph "Node.js Package Space"
        PkgNode["package.json<br/>@microsoft/agents-hosting-express"]
    end

    subgraph ".NET Package Space"
        PkgDotNet["Program.cs<br/>Microsoft.Agents.Hosting.AspNetCore"]
    end

    Sidecar["Entra Agent ID Sidecar Runtime"]
    ReqPython --> Sidecar
    PkgNode --> Sidecar
    PkgDotNet --> Sidecar
```

**Sources:** `samples/python/entra-agent-id-sidecar/requirements.txt:1-8]()`, `samples/nodejs/entra-agent-id-sidecar/package.json:1-23]`, `samples/dotnet/entra-agent-id-sidecar/Program.cs:1-26]()`

## Token Acquisition Flows

The SDK provides distinct token types for agentic operations. These tokens are acquired through the `IAgenticTokenProvider` interface.

### Token Provider Interface

```mermaid
graph TB
    IAgenticTokenProvider["IAgenticTokenProvider"]
    InstanceToken["get_agentic_instance_token()"]
    UserToken["get_agentic_user_token()"]

    IAgenticTokenProvider --> InstanceToken
    IAgenticTokenProvider --> UserToken
```

**Sources:** `samples/dotnet/entra-agent-id-sidecar/Program.cs:1-26]()`

### Agentic Instance Token Acquisition

Agentic instance tokens authenticate a specific agent instance (Agent Identity) for agent-to-agent communication or service access.

```mermaid
sequenceDiagram
    participant App as "EchoAgent"
    participant Provider as "IAgenticTokenProvider"
    participant MSAL as "MSAL Auth Client"
    participant AAD as "Azure AD"

    App->>Provider: "get_agentic_instance_token(instance_id)"
    Provider->>MSAL: "Acquire token with FIC"
    MSAL->>AAD: "Token request"
    AAD->>MSAL: "Agent token"
    Provider->>MSAL: "Exchange for instance token"
    MSAL->>AAD: "Token exchange request"
    AAD->>Provider: "Instance token"
    Provider->>App: "Return instance token"
```

**Sources:** `samples/dotnet/entra-agent-id-sidecar/Program.cs:1-26]()`, `samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:42-65]()`

## Configuration and Setup

In C# implementations like the sidecar sample, authorization is enabled via dependency injection:

```cnet
WebApplicationBuilder builder = WebApplication.CreateBuilder(args);

builder.AddAgentDefaults()
    .AddAgent<EchoAgent>()
    .AddAgentAuthorization(
        authorization => authorization.AddAgentAspNetAuthentication(),
        forceEnable: true);

builder.Services.AddSingleton<IStorage, MemoryStorage>();
```
**Sources:** `samples/dotnet/entra-agent-id-sidecar/Program.cs:10-18]()`

## Error Handling and Troubleshooting

Common troubleshooting steps for Entra Agent ID sidecar and agentic identity:
1. **Verify Token Provider Registration:** Ensure `AddAgentAuthorization` is configured correctly in `Program.cs` [samples/dotnet/entra-agent-id-sidecar/Program.cs:14-16]().
2. **Check Sidecar Dependencies:** Validate Python `requirements.txt` or Node `package.json` contain the proper hosting and authentication sidecar packages [samples/python/entra-agent-id-sidecar/requirements.txt:4-6](), [samples/nodejs/entra-agent-id-sidecar/package.json:14]().
3. **Route Handling:** Ensure activities are correctly routed in agent classes such as `EchoAgent` [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:22-24]().

Sources: `samples/dotnet/entra-agent-id-sidecar/Program.cs:1-26]`, `samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:1-66]`, `samples/python/entra-agent-id-sidecar/requirements.txt:1-8]`

---

# Page: Configuration Schema and Connections

# Configuration Schema and Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-configuration-schema.yml](.github/workflows/validate-configuration-schema.yml)
- [README.md](README.md)
- [samples/dotnet/auto-signin/appsettings.json](samples/dotnet/auto-signin/appsettings.json)
- [samples/dotnet/azure-ai-streaming/appsettings.json](samples/dotnet/azure-ai-streaming/appsettings.json)
- [samples/dotnet/copilotstudio-skill/appsettings.json](samples/dotnet/copilotstudio-skill/appsettings.json)
- [samples/dotnet/obo-authorization/appsettings.json](samples/dotnet/obo-authorization/appsettings.json)
- [samples/dotnet/quickstart/appsettings.json](samples/dotnet/quickstart/appsettings.json)
- [schema/.npmrc](schema/.npmrc)
- [schema/README.md](schema/README.md)
- [schema/agents-configuration.schema.json](schema/agents-configuration.schema.json)
- [schema/examples/host-and-authorization.json](schema/examples/host-and-authorization.json)
- [schema/examples/minimal.json](schema/examples/minimal.json)
- [schema/package-lock.json](schema/package-lock.json)
- [schema/package.json](schema/package.json)
- [schema/tests/configuration-schema.test.mjs](schema/tests/configuration-schema.test.mjs)
- [schema/tests/invalid/cases.json](schema/tests/invalid/cases.json)
- [schema/tests/valid/cases.json](schema/tests/valid/cases.json)

</details>



This page provides full technical documentation for the canonical `agents-configuration` JSON schema (`agents-configuration.schema.json`), its structure, validation logic, supported configuration blocks (`connections`, `connectionsMap`, `cloudAdapterOptions`, `outboundHostValidator`, and `agentApplication.userAuthorization`), and the accompanying test harness and continuous integration pipeline.

Sources: `schema/README.md:1-12` [schema/README.md:1-12](), `schema/agents-configuration.schema.json:1-10` [schema/agents-configuration.schema.json:1-10]()

---

## Canonical Schema Structure (`agents-configuration.schema.json`)

The configuration schema is defined using **JSON Schema Draft 2020-12**. It acts as a self-contained structural contract for agent configurations across platforms. At the root level, the schema validates specific property groups and mandates that at least one of `connections` or `connectionsMap` is present.

```mermaid
graph TD
    Root["agents-configuration.schema.json"] --> Conn["connections"]
    Root --> Map["connectionsMap"]
    Root --> Adapter["cloudAdapterOptions"]
    Root --> HostVal["outboundHostValidator"]
    Root --> App["agentApplication"]
    Conn --> ConnDef["connectionDefinition"]
    ConnDef --> ConnSettings["connectionSettings"]
    App --> UserAuth["userAuthorization"]
    UserAuth --> Handlers["handlers"]
    Handlers --> AuthHandlerDef["authorizationHandlerDefinition"]
    AuthHandlerDef --> AuthHandlerSettings["authorizationHandlerSettings"]
```
Sources: `schema/agents-configuration.schema.json:1-48` [schema/agents-configuration.schema.json:1-48](), `schema/README.md:8-13` [schema/README.md:8-13]()

### Field Inventory and Structural Constraints

| Canonical Path | Type / Structural Constraint | Description |
| --- | --- | --- |
| `connections` | Object | Keyed by nonempty connection names (`safeIdentifier`). |
| `connections.<name>.settings` | Required Object | Authentication settings and provider extensions. |
| `connectionsMap` | Ordered Array | Array of routing rules mapping service URLs to named connections. |
| `cloudAdapterOptions` | Object | Adapter behavior options (e.g., `emitStackTrace`). |
| `outboundHostValidator` | Object | Outbound HTTP host validation rules. |
| `agentApplication` | Object | Container for application extensions like `userAuthorization`. |

Sources: `schema/README.md:14-39` [schema/README.md:14-39](), `schema/agents-configuration.schema.json:7-34` [schema/agents-configuration.schema.json:7-34]()

---

## Authentication Connections and Routing (`connections` & `connectionsMap`)

The `connections` block defines named authentication providers, whereas `connectionsMap` provides ordered route matching.

### Connection Definitions
Each entry under `connections` must provide a `settings` block containing `authType`, optional `tenantId`, `clientId`, `clientSecret`, `authorityEndpoint`, and `scopes`.
- **`clientSecret`**: Annotated with `"writeOnly": true` to denote sensitive material, though validators do not perform automatic log redaction.
- **Provider Extensions**: Modeled core objects reject unknown properties *except* within connection and handler settings. Extension values accept strings, booleans, integers, or arrays of nonempty strings (`extensionValue`).

### Connection Routing (`connectionsMap`)
The `connectionsMap` array routes incoming requests based on the service URL:
- **`serviceUrl`**: Nonempty string pattern (e.g., `*` for default route).
- **`audience`**: Optional string targeting specific token audiences.
- **`connection`**: References a key defined in `connections`.

Sources: `schema/README.md:16-29` [schema/README.md:16-29](), `schema/agents-configuration.schema.json:83-141` [schema/agents-configuration.schema.json:83-141]()

---

## Host Options and User Authorization (`cloudAdapterOptions`, `outboundHostValidator`, `userAuthorization`)

Advanced runtime parameters are governed by adapter options, outbound restrictions, and user authorization handlers.

```mermaid
graph TD
    A["UserConfigurationJSON"] -->|LoadedBy| B["configuration-schema.test.mjs"]
    B -->|CompiledWith| C["Ajv2020"]
    C -->|ValidatesAgainst| D["agents-configuration.schema.json"]
    D -->|Evaluates| E["connectionDefinition"]
    D -->|Evaluates| F["userAuthorization"]
    C -->|ReportsErrorsVia| G["safeErrors"]
```
Sources: `schema/tests/configuration-schema.test.mjs:1-22` [schema/tests/configuration-schema.test.mjs:1-22](), `schema/agents-configuration.schema.json:142-221` [schema/agents-configuration.schema.json:142-221]()

### Cloud Adapter and Host Validation
- **`cloudAdapterOptions`**: Supports `emitStackTrace` (boolean) to control exception stack traces returned in activity responses.
- **`outboundHostValidator`**: Configures `enabled` (boolean), `includeDefaultMicrosoftHosts` (boolean), and a whitelist of `hosts` (array of strings).

### User Authorization Handlers
Located under `agentApplication.userAuthorization.handlers`, each named handler encapsulates OAuth settings:
- **`azureBotOAuthConnectionName`**: Bot service OAuth connection identifier.
- **`title` / `text`**: Prompt text configuration for sign-in cards.
- **`enableSso`**: Boolean flag indicating single sign-on support.
- **`scopes` / `oboScopes`**: Array strings defining required permissions and On-Behalf-Of scopes.
- **`oboConnectionName`**: Connection name used for token exchange.
- **`invalidSignInRetryMax` / `invalidSignInRetryMessage`**: Retry limits and fallback messages for failed authentication turns.

Sources: `schema/README.md:30-38` [schema/README.md:30-38](), `schema/agents-configuration.schema.json:151-241` [schema/agents-configuration.schema.json:151-240]()

---

## Test Harness and CI Validation Pipeline

The configuration schema includes an automated Node.js test harness utilizing **Ajv 2020** to validate schema meta-schemas, example configuration documents, and test fixtures.

### Test Harness Implementation (`configuration-schema.test.mjs`)
The test runner executes the following checks:
1. Validates `agents-configuration.schema.json` against the JSON Schema Draft 2020-12 meta-schema.
2. Ensures `package-lock.json` does not pin explicit registry resolved URLs (`omit-lockfile-registry-resolved=true`).
3. Verifies that all internal references (`$ref`) point locally within the artifact.
4. Asserts that `clientSecret` is marked `writeOnly` and that no runtime defaults are embedded in the schema.
5. Runs test assertions against valid fixtures (`schema/tests/valid/cases.json`) and invalid fixtures (`schema/tests/invalid/cases.json`), ensuring diagnostic outputs (`safeErrors`) never leak configuration secrets.

Sources: `schema/tests/configuration-schema.test.mjs:1-97` [schema/tests/configuration-schema.test.mjs:1-96](), `schema/package.json:1-12` [schema/package.json:1-11]()

### Continuous Integration Workflow (`validate-configuration-schema.yml`)
Schema integrity is enforced on pull requests and pushes affecting the `schema/` directory through GitHub Actions:

```yaml
name: Validate configuration schema
on:
  pull_request:
    branches: [ main ]
    paths: ['schema/**', '.github/workflows/validate-configuration-schema.yml']
  push:
    branches: [ main ]
    paths: ['schema/**', '.github/workflows/validate-configuration-schema.yml']
```

The workflow installs dependencies via `npm ci` under `schema/` using the configured npm registry proxy and executes `npm test` to run the test suite.

Sources: `.github/workflows/validate-configuration-schema.yml:1-43` [.github/workflows/validate-configuration-schema.yml:1-42](), `schema/package-lock.json:1-12` [schema/package-lock.json:1-12]()

---

# Page: Deployment and Hosting

# Deployment and Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/cd-samples.yml](.github/workflows/cd-samples.yml)
- [.github/workflows/pullrequestlabeler-trigger.yml](.github/workflows/pullrequestlabeler-trigger.yml)
- [.github/workflows/pullrequestlabeler.yml](.github/workflows/pullrequestlabeler.yml)
- [samples/dotnet/entra-agent-id-sidecar/.dockerignore](samples/dotnet/entra-agent-id-sidecar/.dockerignore)
- [samples/dotnet/entra-agent-id-sidecar/.gitignore](samples/dotnet/entra-agent-id-sidecar/.gitignore)
- [samples/dotnet/entra-agent-id-sidecar/CallerCard.cs](samples/dotnet/entra-agent-id-sidecar/CallerCard.cs)
- [samples/dotnet/entra-agent-id-sidecar/Dockerfile](samples/dotnet/entra-agent-id-sidecar/Dockerfile)
- [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs](samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs)
- [samples/dotnet/entra-agent-id-sidecar/Program.cs](samples/dotnet/entra-agent-id-sidecar/Program.cs)

</details>



This document covers the high-level deployment and hosting architecture for Microsoft 365 Agents SDK applications. It provides an overview of hosting runtimes, local development workflows, Azure Bot Service connectivity, CI/CD pipelines, production reference architectures, and observability patterns.

As a parent page, this document outlines the overarching strategy. For comprehensive technical instructions, configuration templates, and step-by-step guides, refer to the child pages:
- For Azure Bot Service configuration, OAuth connections, and provisioning scripts, see [Azure Bot Service Integration](#4.1).
- For dev tunnels, agents playground, and anonymous mode, see [Local Development](#4.2).
- For GitHub Actions sample build workflows and dependabot configurations, see [CI/CD and Build Pipeline](#4.3).
- For production-reference samples, bicep infrastructure, and configuration hardening, see [Production Reference Architecture](#4.4).
- For OpenTelemetry instrumentation patterns and Aspire dashboards, see [Observability and OpenTelemetry](#4.5).

---

## Hosting Options and Local Development

Agents built with the Microsoft 365 Agents SDK can be hosted locally for rapid prototyping or deployed to robust cloud environments such as Azure App Service or container orchestrators. During local development, developers can run agents in anonymous mode (`localhost:3978`) and expose endpoints using dev tunnels for channel testing.

For local runtime setup, environment configuration files (`.env`), and testing tools like the Agents Playground, see [Local Development](#4.2).

```mermaid
graph TB
    subgraph "Natural Language: Local Dev & Hosting"
        A["Local Machine"] --> B["Dev Tunnel"]
        B --> C["Azure Bot Service"]
        C --> D["Cloud Hosting"]
    end
    
    subgraph "Code Entity Space"
        E["MemoryStorage"] -.-> F["AgentApplication"]
        G["EntraAgentIdSidecar.Program"] --> F
        H["cd-samples.yml"] -.-> I["GitHub Actions CI"]
    end
```
Sources: [samples/dotnet/entra-agent-id-sidecar/Program.cs:10-25](), [.github/workflows/cd-samples.yml:1-135]()

---

## Azure Bot Service Integration

Production agents rely on Azure Bot Service to manage channel registrations (such as Microsoft Teams and WebChat) and routing. Connecting an agent to the Bot Service requires proper application registration credentials (`clientId`, `clientSecret`, `tenantId`) and configured OAuth connection settings.

For details on channel registration, Bicep provisioning scripts, and secure connection mapping, see [Azure Bot Service Integration](#4.1).

```mermaid
graph LR
    subgraph "Natural Language: Bot Service"
        SBS["Azure Bot Service"] --> SREG["Bot Registration"]
        SREG --> SCHAN["Channels (Teams/WebChat)"]
    end
    
    subgraph "Code Entity Space"
        CNL["connectionsMap"] --> CFG["AgentApplicationOptions"]
        AUT["AddAgentAuthorization()"] --> PRG["samples/dotnet/entra-agent-id-sidecar/Program.cs"]
    end
```
Sources: [samples/dotnet/entra-agent-id-sidecar/Program.cs:12-16](), [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:14-24]()

---

## CI/CD and Build Pipelines

Automated pipelines validate code changes across multiple language implementations (`.NET`, Node.js, and Python). GitHub Actions workflows handle sample compilation, linting, schema validation, pull request labeling, and dependency updates via Dependabot.

For workflow definitions, matrix strategies, and automated testing policies, see [CI/CD and Build Pipeline](#4.3).

```mermaid
graph TB
    subgraph "Natural Language: CI/CD"
        W1["Pull Request"] --> W2["Path Filtering"]
        W2 --> W3["Multi-Language Build"]
    end
    
    subgraph "Code Entity Space"
        GH1[".github/workflows/cd-samples.yml"] --> GH2["build-dotnet"]
        GH1 --> GH3["build-node"]
        GH1 --> GH4["build-python"]
        DEP[".github/dependabot.yml"] --> GHA["github-actions"]
    end
```
Sources: [.github/workflows/cd-samples.yml:15-135](), [.github/dependabot.yml:1-81]()

---

## Production Reference Architecture

Deploying agents to production requires secure infrastructure, versioned storage backends, and hardened configurations. Reference implementations provide production-ready Bicep templates, secure state storage (such as Cosmos DB), and managed identities.

For bicep infrastructure templates, readiness matrices, and configuration hardening guidelines, see [Production Reference Architecture](#4.4).

```mermaid
graph LR
    subgraph "Natural Language: Production"
        P1["Infrastructure as Code"] --> P2["Secret Management"]
        P2 --> P3["Persistent Storage"]
    end
    
    subgraph "Code EntitySpace"
        DOCKER["samples/dotnet/entra-agent-id-sidecar/Dockerfile"] --> APP["ASP.NET Core App"]
        STOR["MemoryStorage"] -.-> PROD["CosmosDbPartitionedStorage"]
    end
```
Sources: [samples/dotnet/entra-agent-id-sidecar/Dockerfile:1-22](), [samples/dotnet/entra-agent-id-sidecar/Program.cs:18-18]()

---

## Observability and OpenTelemetry

Tracing and monitoring agent activities across distributed components is critical for production reliability. The SDK supports OpenTelemetry (OTel) instrumentation patterns, span filtering, and integration with the Aspire dashboard across .NET, Node.js, and Python samples.

For instrumentation code patterns, SDK telemetry signals, and Aspire dashboard integration, see [Observability and OpenTelemetry](#4.5).

```mermaid
graph TB
    subgraph "Natural Language: Telemetry"
        T1["Agent Execution"] --> T2["OpenTelemetry Collector"]
        T2 --> T3["Aspire Dashboard"]
    end
    
    subgraph "Code Entity Space"
        OTEL["otel samples"] --> SDK["TurnContext Activity Tracing"]
        TRC["Span Filtering"] -.-> LOG["Application Insights"]
    end
```
Sources: [.github/dependabot.yml:18-18](), [.github/dependabot.yml:37-37]()

---

# Page: Azure Bot Service Integration

# Azure Bot Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/bicepconfig.json](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/bicepconfig.json)
- [experimental/README.md](experimental/README.md)
- [experimental/agent-provision/add-oauth.ps1](experimental/agent-provision/add-oauth.ps1)
- [experimental/agent-provision/create-azurebot.ps1](experimental/agent-provision/create-azurebot.ps1)
- [experimental/agent-provision/func-create-fic.ps1](experimental/agent-provision/func-create-fic.ps1)
- [experimental/agent-provision/func-create-msi.ps1](experimental/agent-provision/func-create-msi.ps1)
- [experimental/agent-provision/func-create-secret.ps1](experimental/agent-provision/func-create-secret.ps1)

</details>



This page covers the technical configuration, provisioning automation, OAuth connections, and channel integration for Microsoft 365 Agents using Azure Bot Service (ABS). ABS acts as the central router between enterprise communication channels (such as Microsoft Teams, WebChat, and Microsoft 365 Copilot) and the agent application hosting endpoints.

For local development workflows using dev tunnels, refer to [Local Development](#4.2). For automated CI/CD pipelines, see [CI/CD and Build Pipeline](#4.3).

## Azure Bot Service Overview

Azure Bot Service routes incoming activities via HTTP POST to the agent's messaging endpoint (typically `/api/messages`). It handles protocol translation across channels, message serialization, and JWT validation.

```mermaid
graph TB
    subgraph "Channels"
        Teams["MicrosoftTeams"]
        WebChat["WebChat"]
        M365["M365Copilot"]
    end
    
    subgraph "AzureBotService"
        BotResource["BotResource<br/>(Microsoft.BotService/botServices)"]
        JWTValidation["JWTValidation"]
        MessageRouter["MessageRouter"]
        OAuthService["OAuthService"]
    end
    
    subgraph "AgentHosting"
        MessagingEndpoint["/api/messages<br/>HTTP POST"]
        startServer["startServer()<br/>Express/AspNetCore/aiohttp"]
        AgentApplication["AgentApplication<TurnState>"]
    end
    
    Teams --> BotResource
    WebChat --> BotResource
    M365 --> BotResource
    
    BotResource --> JWTValidation
    JWTValidation --> MessageRouter
    MessageRouter --> OAuthService
    
    MessageRouter --> MessagingEndpoint
    MessagingEndpoint --> startServer
    startServer --> AgentApplication
```

Sources: [samples/nodejs/quickstart/src/index.ts:3-43](), [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep:7-24]()

## Bot Resource Creation & Authentication Methods

The M365 Agents SDK supports three primary authentication types for authenticating between ABS and the agent application, configured via Bicep templates and PowerShell provisioning scripts.

| Authentication Type | No Secret | Works Off-Azure | App Registration |
|-------------------|:---------:|:---------------:|:----------------:|
| `UserManagedIdentity` | ✅ | ❌ | ❌ |
| `FederatedCredentials` | ✅ | ✅ | ✅ |
| `ClientSecret` | ❌ | ✅ | ✅ |

```mermaid
graph TB
    subgraph "AuthenticationStrategies"
        UserManagedIdentity["UserManagedIdentity<br/>No secret, Azure-hosted runtime"]
        FederatedCredentials["FederatedCredentials<br/>App Reg + MSI Trust via FIC"]
        ClientSecret["ClientSecret<br/>App Reg + Secret Key"]
    end
    
    subgraph "ProvisioningAssets"
        ProvisionABS["ProvisionABS.bicep"]
        CreateApp["Create_SSO_AppRegistration.bicep"]
        CreateAzureBotScript["create-azurebot.ps1"]
    end
    
    CreateAzureBotScript --> UserManagedIdentity
    CreateAzureBotScript --> FederatedCredentials
    CreateAzureBotScript --> ClientSecret
    
    ProvisionABS --> BotSvc["Microsoft.BotService/botServices"]
    CreateApp --> AppReg["Microsoft.Graph/applications"]
```

Sources: [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md:31-85](), [experimental/agent-provision/create-azurebot.ps1:20-87]()

## Provisioning Infrastructure and Bicep Templates

The SDK provides reusable Bicep templates and provisioning assets under `agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/` and PowerShell helpers under `experimental/agent-provision/`.

### ABS Bicep Provisioning (`ProvisionABS.bicep`)

The core Azure Bot Service resource is defined in `ProvisionABS.bicep` [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep:1-24]():

```bicep
param BOT_NAME string = 'MattBBot01'
param BOT_DEPLOYMENT_TYPE string = 'SingleTenant'
param APP_ID string = '982f1994-71b1-4cea-be76-77e0649f7b16'
param TENANT_ID string = '367c5af9-6300-4248-99bc-72288021c775'
param DEPLOYMENT_AZURE_REGION string = 'global'

resource botService 'Microsoft.BotService/botServices@2023-09-15-preview' = {
  name: BOT_NAME
  location: DEPLOYMENT_AZURE_REGION
  sku: {
    name: 'S1'
  }
  kind: 'azurebot'
  properties: {
    endpoint: ''
    displayName: BOT_NAME
    msaAppType: BOT_DEPLOYMENT_TYPE
    msaAppId: APP_ID
    msaAppTenantId: TENANT_ID
    isStreamingSupported: false
    schemaTransformationVersion: '1.3'
    tenantId: TENANT_ID
  }
}
```

Channels (such as Microsoft Teams) are attached as child resources to the `botService` instance [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep:26-37]():

```bicep
resource symbolicname 'Microsoft.BotService/botServices/channels@2023-09-15-preview' = {
  parent: botService
  name: 'MsTeamsChannel'
  location: DEPLOYMENT_AZURE_REGION
  properties: {
    channelName: 'MsTeamsChannel'
    properties: {
      acceptedTerms: true
      isEnabled: true
    }
  }
}
```

### SSO App Registration (`Create_SSO_AppRegistration.bicep`)

For applications requiring Teams SSO and Graph API access, `Create_SSO_AppRegistration.bicep` provisions the base Microsoft Entra ID application registration using the Microsoft Graph Bicep extension [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep:16-69]():

```bicep
extension microsoftGraph

param APP_NAME string
param OWNER_OBJECT_ID string
param OAUTH_SCOPE_ID string
param ABS_REDIRECTURI string = 'https://token.botframework.com/.auth/web/redirect'

resource botApp 'Microsoft.Graph/applications@v1.0' = {
  uniqueName: APP_NAME
  displayName: APP_NAME
  signInAudience: 'AzureADMyOrg'
  identifierUris: []
  web: {
    redirectUris: [ ABS_REDIRECTURI ]
    implicitGrantSettings: {
      enableAccessTokenIssuance: false
      enableIdTokenIssuance: false
    }
  }
  owners: {
    relationships: [ OWNER_OBJECT_ID ]
  }
  requiredResourceAccess: [
    {
      resourceAppId: '00000003-0000-0000-c000-000000000000'
      resourceAccess: [
        { id: 'e1fe6dd8-ba31-4d61-89e7-88639da4683d', type: 'Scope' } // User.Read
      ]
    }
  ]
}
```

Sources: [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep:1-37](), [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep:16-100]()

## Messaging Endpoint Configuration

The messaging endpoint points ABS to the agent application.

```mermaid
graph LR
    LocalAgent["AgentApplication<br/>localhost:3978"] --> DevTunnel["dev tunnel<br/>Public HTTPS URL"]
    DevTunnel --> MessagingEndpoint["ABS Messaging Endpoint<br/>Configuration"]
    AppService["Azure App Service<br/>https://app.azurewebsites.net"] --> MessagingEndpoint
    ContainerApps["Azure Container Apps<br/>https://container.app"] --> MessagingEndpoint
    MessagingEndpoint --> Route["/api/messages"]
```

### Development vs. Production Endpoints
- **Local Development**: Uses Azure Dev Tunnels (`devtunnel host -p 3978 --allow-anonymous`) to forward public traffic to `localhost:3978/api/messages`.
- **Production Hosting**: Configured directly on Azure App Service or Azure Container Apps at `https://{hostname}/api/messages`.

Sources: [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md:70-84](), [experimental/agent-provision/create-azurebot.ps1:75-87]()

## Agent Application Configuration

Configuration binds connection settings, token validation parameters, and authentication types.

### Node.js Configuration (`.env`)
```env
connections__serviceConnection__settings__clientId=<app-registration-id>
connections__serviceConnection__settings__clientSecret=<client-secret>
connections__serviceConnection__settings__tenantId=<tenant-id>
connectionsMap__0__connection=serviceConnection
connectionsMap__0__serviceUrl=*
```

### .NET Configuration (`appsettings.json`)
```json
{
  "Connections": {
    "ServiceConnection": {
      "Settings": {
        "AuthType": "ClientSecret",
        "ClientId": "{{bot-app-id}}",
        "ClientSecret": "{{bot-secret}}",
        "TenantId": "{{tenant-id}}"
      }
    }
  },
  "ConnectionsMap": [
    { "ServiceUrl": "*", "Connection": "ServiceConnection" }
  ]
}
```

Sources: [experimental/agent-provision/func-create-secret.ps1:34-58](), [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md:103-124]()

## OAuth Connection Setup

ABS OAuth connections manage downstream user token exchange for Microsoft Graph, Dynamics 365, or custom APIs. The `add-oauth.ps1` script automates creating OAuth connections and configuring application identifiers [experimental/agent-provision/add-oauth.ps1:60-173]().

```mermaid
sequenceDiagram
    participant User
    participant AgentApplication["AgentApplication"]
    participant BotService["AzureBotService<br/>OAuthService"]
    participant AAD["Microsoft Entra ID"]
    
    User->>AgentApplication: "Activity Message"
    AgentApplication->>BotService: "GetUserTokenAsync(connectionName)"
    alt Token Cached
        BotService->>AgentApplication: "AccessToken"
    else Token Expired/Missing
        BotService->>AAD: "Authorization Request"
        AAD->>User: "Consent / Sign-in Card"
        User->>AAD: "Grant Consent"
        AAD->>BotService: "Auth Code -> Token Exchange"
        BotService->>AgentApplication: "AccessToken"
    end
```

Sources: [experimental/agent-provision/add-oauth.ps1:60-173]()

## JWT Token Validation & Anonymous Mode

Incoming HTTP requests to `/api/messages` are validated via middleware verifying the Bearer token against expected issuer, audience (`clientId`), and tenant claims.

- **Authenticated Mode**: Requires valid JWT signed by Microsoft Entra ID with appropriate audience claims.
- **Anonymous Mode**: Enabled in development by omitting `clientId` configuration, allowing local testing without active ABS registration [agent-plugins/agents-sdk-common/SKILL.md]() (see local run guides).

Sources: [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md:118-122]()

---

# Page: Local Development

# Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [samples/dotnet/auto-signin/Properties/launchSettings.json](samples/dotnet/auto-signin/Properties/launchSettings.json)
- [samples/dotnet/copilotstudio-skill/Properties/launchSettings.json](samples/dotnet/copilotstudio-skill/Properties/launchSettings.json)
- [samples/dotnet/obo-authorization/Properties/launchSettings.json](samples/dotnet/obo-authorization/Properties/launchSettings.json)
- [samples/dotnet/quickstart/Properties/launchSettings.json](samples/dotnet/quickstart/Properties/launchSettings.json)
- [samples/nodejs/copilotstudio-webchat-react/public/index.html](samples/nodejs/copilotstudio-webchat-react/public/index.html)
- [samples/nodejs/quickstart/README.md](samples/nodejs/quickstart/README.md)
- [samples/nodejs/quickstart/env.TEMPLATE](samples/nodejs/quickstart/env.TEMPLATE)
- [samples/nodejs/quickstart/package-lock.json](samples/nodejs/quickstart/package-lock.json)
- [samples/nodejs/quickstart/package.json](samples/nodejs/quickstart/package.json)
- [samples/nodejs/quickstart/src/index.ts](samples/nodejs/quickstart/src/index.ts)
- [samples/nodejs/quickstart/tsconfig.json](samples/nodejs/quickstart/tsconfig.json)

</details>



This page covers setting up and running Microsoft 365 Agents locally during development. It explains the tools, configuration files such as `env.TEMPLATE` and `launchSettings.json`, the Agents Playground, dev tunnels, and anonymous execution modes needed to test and debug agents before production deployment.

For information about deploying agents to production environments, see [Azure Bot Service Integration](#4.1). For details about automated build pipelines, see [CI/CD and Build Pipeline](#4.3).

## Development Environment Overview

Local development of Microsoft 365 Agents involves running the agent application on a local port (typically `3978`) while forwarding traffic through a dev tunnel or connecting directly via a local test runner. The agent server processes incoming `Activity` payloads at `/api/messages` using `AgentApplication` and `startServer` [samples/nodejs/quickstart/src/index.ts:3-43](), [samples/nodejs/quickstart/README.md:38]().

**Local Development Architecture**

```mermaid
graph TB
    subgraph LocalMachine["Local Development Machine"]
        IDE["IDE / Editor<br/>Visual Studio / VS Code"]
        AgentApp["AgentApplication<br/>samples/nodejs/quickstart/src/index.ts"]
        Server["startServer<br/>@microsoft/agents-hosting-express"]
        Config["Configuration<br/>env.TEMPLATE / launchSettings.json"]
        Storage["MemoryStorage<br/>samples/nodejs/quickstart/src/index.ts:19"]
        TestTool["Agents Playground<br/>@microsoft/m365agentsplayground"]
    end
    
    subgraph TunnelInfra["Tunneling Infrastructure"]
        DevTunnel["devtunnel host -p 3978<br/>--allow-anonymous"]
        PublicURL["Public Tunnel URL<br/>https://xxx.devtunnels.ms"]
    end
    
    subgraph AzureServices["Azure Services"]
        AzureBot["Azure Bot Service<br/>Messaging Endpoint"]
        AppReg["App Registration<br/>clientId / clientSecret / tenantId"]
    end
    
    IDE --> AgentApp
    AgentApp --> Server
    Config --> AgentApp
    AgentApp --> Storage
    Server --> DevTunnel
    DevTunnel --> PublicURL
    PublicURL --> AzureBot
    AzureBot --> AppReg
    
    TestTool --> AgentApp
```

Sources: [samples/nodejs/quickstart/README.md:35-41](), [samples/nodejs/quickstart/src/index.ts:19-43](), [samples/nodejs/quickstart/env.TEMPLATE:1-9]()

## Development Tools and Architecture

The local development lifecycle is driven by task runners, configuration templates, and framework hosting packages.

**Code Entity Architecture Flow**

```mermaid
graph TB
    subgraph CodeSpace["Code Entity Space"]
        PkgJson["package.json<br/>samples/nodejs/quickstart/package.json"]
        TsIndex["src/index.ts<br/>samples/nodejs/quickstart/src/index.ts"]
        ExpressHosting["@microsoft/agents-hosting-express<br/>startServer()"]
        HostingAgent["@microsoft/agents-hosting<br/>AgentApplication"]
        ActivityModule["@microsoft/agents-activity<br/>ActivityTypes.Message"]
    end
    
    subgraph CommandSpace["Execution & Testing Space"]
        NpmStart["npm start / start:anon"]
        TestToolCmd["agentsplayground<br/>@microsoft/m365agentsplayground"]
        LaunchSettings["launchSettings.json<br/>Properties/launchSettings.json"]
    end
    
    PkgJson --> NpmStart
    NpmStart --> ExpressHosting
    ExpressHosting --> TsIndex
    TsIndex --> HostingAgent
    HostingAgent --> ActivityModule
    LaunchSettings --> ExpressHosting
    TestToolCmd --> HostingAgent
```

Sources: [samples/nodejs/quickstart/package.json:8-18](), [samples/nodejs/quickstart/src/index.ts:3-6](), [samples/dotnet/quickstart/Properties/launchSettings.json:1-12]()

## Setting Up Local Development

### Prerequisites by Language

**Node.js Development:**
- Node.js version 22 or higher (`node --version`) [samples/nodejs/quickstart/README.md:9-14]()
- TypeScript compiler and Express hosting modules [`@microsoft/agents-hosting-express`] [samples/nodejs/quickstart/package.json:11-20]()
- Dev tunnel CLI tool [samples/nodejs/quickstart/README.md:81-86]()

**.NET Development:**
- .NET 8.0 SDK
- Visual Studio or VS Code with C# extensions
- Project profiles configured via `launchSettings.json` [samples/dotnet/quickstart/Properties/launchSettings.json:1-11]()

Sources: [samples/nodejs/quickstart/README.md:9-14](), [samples/dotnet/quickstart/Properties/launchSettings.json:1-11]()

### Configuration Files and Templates

#### Node.js Environment Template (`env.TEMPLATE`)
Node.js samples provide an `env.TEMPLATE` file that must be copied to `.env` [samples/nodejs/quickstart/README.md:76](). It uses double-underscore notation for nested configuration keys consumed by the agent configuration provider:

```env
connections__serviceConnection__settings__clientId=
connections__serviceConnection__settings__clientSecret=
connections__serviceConnection__settings__tenantId=

connectionsMap__0__connection=serviceConnection
connectionsMap__0__serviceUrl=*

DEBUG=agents:*:error
```

Sources: [samples/nodejs/quickstart/env.TEMPLATE:1-9]()

#### .NET Launch Settings (`launchSettings.json`)
.NET applications configure local execution profiles, environment variables, and ports via `Properties/launchSettings.json`:

```json
{
  "profiles": {
    "QuickStart": {
      "commandName": "Project",
      "launchBrowser": true,
      "environmentVariables": {
        "ASPNETCORE_ENVIRONMENT": "Development"
      },
      "applicationUrl": "https://localhost:3979;http://localhost:3978"
    }
  }
}
```

Sources: [samples/dotnet/quickstart/Properties/launchSettings.json:1-11](), [samples/dotnet/auto-signin/Properties/launchSettings.json:1-11]()

Sources: [samples/nodejs/quickstart/env.TEMPLATE:1-9](), [samples/dotnet/quickstart/Properties/launchSettings.json:1-11]()

## Running Agents Locally

### Anonymous Mode and Agents Playground
For rapid iteration without setting up Azure Bot registrations, agents can be run in **anonymous mode** alongside `@microsoft/m365agentsplayground` [samples/nodejs/quickstart/README.md:26-67](), [samples/nodejs/quickstart/package.json:13-17]().

**Local Execution Sequence**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "npm test<br/>package.json"
    participant Agent as "AgentApplication<br/>port 3978"
    participant Playground as "agentsplayground<br/>port 5173"
    
    Dev->>Script: npm test
    Script->>Agent: npm run start:anon (node ./dist/index.js)
    Script->>Playground: agentsplayground CLI
    Playground->>Agent: POST /api/messages (Anonymous Activity)
    Agent->>Playground: TurnContext.sendActivity() Response
    Playground->>Dev: Browser UI Interaction
```

Sources: [samples/nodejs/quickstart/package.json:13-17](), [samples/nodejs/quickstart/README.md:26-67]()

### Azure-Connected Mode with Dev Tunnels
To connect the local agent to Azure Bot Service and test authenticated channels:
1. Install and host the dev tunnel [samples/nodejs/quickstart/README.md:81-86]()`:
   ```bash
   devtunnel host -p 3978 --allow-anonymous
   ```
2. Update the Azure Bot **Messaging endpoint** in the Azure Portal to `{tunnel-url}/api/messages` [samples/nodejs/quickstart/README.md:90]().
3. Run the agent with configuration credentials loaded via `npm start` [samples/nodejs/quickstart/README.md:15](), [samples/nodejs/quickstart/README.md:92]().

Sources: [samples/nodejs/quickstart/README.md:70-96]()

## Common Development Commands

### Node.js Scripts (`package.json`)
The quickstart package defines standard npm lifecycle scripts for building, running, and testing [samples/nodejs/quickstart/package.json:9-18]():

| Script Name | Command | Description |
|---|---|---|
| `prebuild` | `npm ci` | Installs clean dependencies before compilation [samples/nodejs/quickstart/package.json:10]() |
| `build` | `tsc --build` | Compiles TypeScript sources in `src/` to `dist/` [samples/nodejs/quickstart/package.json:11]() |
| `start` | `node --env-file .env ./dist/index.js` | Starts agent loading environment variables [samples/nodejs/quickstart/package.json:15]() |
| `start:anon` | `node ./dist/index.js` | Starts agent anonymously without `.env` [samples/nodejs/quickstart/package.json:14]() |
| `test-tool` | `agentsplayground` | Launches the local test playground [samples/nodejs/quickstart/package.json:16]() |
| `test` | `npm-run-all -p -r start:anon test-tool` | Runs agent and playground in parallel [samples/nodejs/quickstart/package.json:17]() |

Sources: [samples/nodejs/quickstart/package.json:9-18]()

Sources: [samples/nodejs/quickstart/package.json:9-18](), [samples/nodejs/quickstart/README.md:23-41]()

---

# Page: CI/CD and Build Pipeline

# CI/CD and Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/cd-samples.yml](.github/workflows/cd-samples.yml)
- [.github/workflows/pullrequestlabeler-trigger.yml](.github/workflows/pullrequestlabeler-trigger.yml)
- [.github/workflows/pullrequestlabeler.yml](.github/workflows/pullrequestlabeler.yml)
- [.github/workflows/validate-configuration-schema.yml](.github/workflows/validate-configuration-schema.yml)
- [README.md](README.md)
- [agent-plugins/agents-for-js/.claude-plugin/plugin.json](agent-plugins/agents-for-js/.claude-plugin/plugin.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [samples/dotnet/entra-agent-id-sidecar/.dockerignore](samples/dotnet/entra-agent-id-sidecar/.dockerignore)
- [samples/dotnet/entra-agent-id-sidecar/.gitignore](samples/dotnet/entra-agent-id-sidecar/.gitignore)
- [samples/dotnet/entra-agent-id-sidecar/CallerCard.cs](samples/dotnet/entra-agent-id-sidecar/CallerCard.cs)
- [samples/dotnet/entra-agent-id-sidecar/Dockerfile](samples/dotnet/entra-agent-id-sidecar/Dockerfile)
- [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs](samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs)
- [samples/dotnet/entra-agent-id-sidecar/Program.cs](samples/dotnet/entra-agent-id-sidecar/Program.cs)
- [samples/nodejs/copilot-sdk/package-lock.json](samples/nodejs/copilot-sdk/package-lock.json)
- [schema/.npmrc](schema/.npmrc)
- [schema/README.md](schema/README.md)
- [schema/agents-configuration.schema.json](schema/agents-configuration.schema.json)
- [schema/examples/host-and-authorization.json](schema/examples/host-and-authorization.json)
- [schema/examples/minimal.json](schema/examples/minimal.json)
- [schema/package-lock.json](schema/package-lock.json)
- [schema/package.json](schema/package.json)
- [schema/tests/configuration-schema.test.mjs](schema/tests/configuration-schema.test.mjs)
- [schema/tests/invalid/cases.json](schema/tests/invalid/cases.json)

</details>



## Purpose and Scope

This document covers the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline that builds, tests, and validates the Microsoft 365 Agents SDK sample applications, configuration schemas, and repository workflows [.github/workflows/cd-samples.yml:1-135](). The pipeline ensures code quality through automated linting, intelligent path filtering [/.github/workflows/cd-samples.yml:15-55](), cross-language sample compilation (.NET, Node.js, and Python) [.github/workflows/cd-samples.yml:56-135](), automated dependency updates [.github/dependabot.yml:1-81](), and pull request labeling [.github/workflows/pullrequestlabeler.yml:1-62]().

For local development workflows and tooling, see [Local Development](#4.2). For deployment scripts and production architecture, see [Azure Bot Service Integration](#4.1) and [Production Reference Architecture](#4.4).

Sources: [.github/workflows/cd-samples.yml:1-135](), [.github/dependabot.yml:1-81](), [.github/workflows/pullrequestlabeler.yml:1-62]()

## Pipeline Overview and Workflow Architecture

The CI/CD orchestration is implemented via GitHub Actions workflows. The primary sample validation workflow (`CI-samples`) runs on pull requests targeting the `main` branch [.github/workflows/cd-samples.yml:1-6](). To optimize resource utilization, the workflow executes a path-checking job (`check_path`) that inspects changed files via `git diff` [.github/workflows/cd-samples.yml:15-55](). If and only if changes exist within the `samples/` directory (`samples_changed == 'true'`), downstream language-specific build jobs (`build-dotnet`, `build-node`, `build-python`) are triggered [.github/workflows/cd-samples.yml:56-135]().

```mermaid
flowchart TD
    trigger["pull_request"] --> checkpath["check_path"]
    checkpath -->|"samples_changed=true"| builddotnet["build-dotnet"]
    checkpath -->|"samples_changed=true"| buildnode["build-node"]
    checkpath -->|"samples_changed=true"| buildpython["build-python"]
    
    builddotnet -->|"dotnet build"| dotnetproj["samples/dotnet"]
    buildnode -->|"npm ci && npm run lint && npm run build"| nodeproj["samples/nodejs/*"]
    buildpython -->|"pip install & compileall"| pythonproj["samples/python/*"]
    
    subgraph "Code Entity Space"
      checkpath
      builddotnet
      buildnode
      buildpython
    end
```

**Pipeline Job Execution Flow Bridging Natural Language Space to Code Entity Space**

Sources: [.github/workflows/cd-samples.yml:1-135]()

## Workflow Triggers, Labeling, and Dependency Maintenance

Beyond sample compilation, repository automation encompasses automated pull request labeling and dependency vulnerability/version management via Dependabot [.github/dependabot.yml:1-81](), [.github/workflows/pullrequestlabeler.yml:1-62]().

The Pull Request Labeler workflow (`Pull request Labeler`) runs on `workflow_run` completion of the trigger workflow, using PowerShell (`pwsh`) to query open pull requests and apply appropriate labels (including `From Fork` for community contributions) [.github/workflows/pullrequestlabeler.yml:1-62]().

Dependabot manages monthly updates for `npm`, `pip`, and `nuget` ecosystems across all sample directories, as well as weekly updates for `github-actions` [.github/dependabot.yml:1-81]().

```mermaid
flowchart TD
    dependabot["dependabot.yml"] --> npm["npm Ecosystem"]
    dependabot --> pip["pip Ecosystem"]
    dependabot --> nuget["nuget Ecosystem"]
    dependabot --> actions["github-actions Ecosystem"]
    
    prtrigger["Pull request Labeler trigger"] --> prlabeler["pullrequestlabeler.yml"]
    prlabeler --> ghapi["GitHub API /pulls"]
    prlabeler --> labeleract["actions/labeler@bf12e9b"]
    prlabeler --> forkcheck["Label community contribution"]
    
    subgraph "Automation Code Entities"
      dependabot
      prlabeler
      ghapi
      labeleract
      forkcheck
    end
```

**Dependabot and PR Labeler Automation Architecture**

Sources: [.github/dependabot.yml:1-81](), [.github/workflows/pullrequestlabeler.yml:1-62]()

## Path Filtering and Build Environment Setup

The `check_path` job evaluates whether any modified files reside in the `samples/` directory [.github/workflows/cd-samples.yml:15-55](). It handles both pull requests (comparing against the base branch SHA) and push events [.github/workflows/cd-samples.yml:32-43]().

```bash
CHANGED_FILES=$(git diff --name-only ${{ github.event.pull_request.base.sha }}...HEAD)
```

The build jobs run on `ubuntu-latest` environments [.github/workflows/cd-samples.yml:60](), utilizing specified minimum runtime versions defined in workflow environment variables (`NODE_MINVERSION: '22'`, `PYTHON_MINVERSION: '3.10'`) [.github/workflows/cd-samples.yml:10-12]().

Sources: [.github/workflows/cd-samples.yml:10-55]()

## Code Quality and Linting

The Node.js build job (`build-node`) enforces code style rules prior to building samples [.github/workflows/cd-samples.yml:71-106](). Root and sample dependencies are installed using clean installs (`npm ci`), followed by execution of the lint script [.github/workflows/cd-samples.yml:91-95]().

- **Lint Script**: Defined in `package.json` as `"lint": "eslint"` [package.json:1-6]().
- **Config & Tooling**: Uses ESLint with `neostandard` and `typescript-eslint` [package.json:7-13]().
- **Plugin Validation**: Supports local plugin checks via `claude plugin validate .` [package.json:5]().

Sources: [.github/workflows/cd-samples.yml:91-95](), [package.json:1-14]()

## Multi-Language Sample Application Builds

When `samples_changed` evaluates to `true`, the pipeline builds samples across three language SDK runtimes [.github/workflows/cd-samples.yml:56-135]().

### .NET Sample Builds (`build-dotnet`)
Navigates to `./samples/dotnet` and executes `dotnet build`, which resolves NuGet packages and compiles all C# agent solutions and projects [.github/workflows/cd-samples.yml:56-70]().

### Node.js Sample Builds (`build-node`)
Runs under a matrix strategy supporting Node.js version `22` and `latest` [.github/workflows/cd-samples.yml:77-81](). It iterates over every directory inside `samples/nodejs/*/`, verifying `package.json` presence, running `npm ci`, and executing `npm run build` [.github/workflows/cd-samples.yml:97-105]().

### Python Sample Builds (`build-python`)
Runs under a matrix strategy supporting Python versions `3.10` and `3.x` [.github/workflows/cd-samples.yml:113-117](). It iterates over `samples/python/*/`, installs dependencies via `pip install -r requirements.txt`, and verifies syntactic correctness and compilation using `python -m compileall src/ -q` [.github/workflows/cd-samples.yml:127-135]().

| Job Name | SDK / Ecosystem | Execution Target | Validation Command |
|----------|-----------------|------------------|-------------------|
| `build-dotnet` | C# / .NET | `./samples/dotnet` | `dotnet build` [.github/workflows/cd-samples.yml:66-69]() |
| `build-node` | TypeScript / JS | `samples/nodejs/*/` | `npm ci && npm run lint && npm run build` [.github/workflows/cd-samples.yml:91-105]() |
| `build-python` | Python 3.x | `samples/python/*/` | `pip install -r requirements.txt && python -m compileall src/ -q` [.github/workflows/cd-samples.yml:127-135]() |

Sources: [.github/workflows/cd-samples.yml:56-135]()

## Build Failure Detection and Validation

The CI pipeline enforces a fail-fast policy across all jobs:
- If `npm run lint` detects style violations, the `build-node` job fails [.github/workflows/cd-samples.yml:94-95]().
- If any .NET, TypeScript, or Python sample fails compilation or dependency resolution, GitHub Actions marks the workflow run as failed, blocking pull request merges.

Sources: [.github/workflows/cd-samples.yml:1-135]()

---

# Page: Production Reference Architecture

# Production Reference Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-js/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-net/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-python/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-python/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [docs/README.md](docs/README.md)
- [samples/dotnet/production-reference/AppConfig.cs](samples/dotnet/production-reference/AppConfig.cs)
- [samples/dotnet/production-reference/AppHost.cs](samples/dotnet/production-reference/AppHost.cs)
- [samples/dotnet/production-reference/IssueCapture.cs](samples/dotnet/production-reference/IssueCapture.cs)
- [samples/dotnet/production-reference/Program.cs](samples/dotnet/production-reference/Program.cs)
- [samples/dotnet/production-reference/README.md](samples/dotnet/production-reference/README.md)
- [samples/dotnet/production-reference/SafeAdapterErrorHandler.cs](samples/dotnet/production-reference/SafeAdapterErrorHandler.cs)
- [samples/dotnet/production-reference/SupportAgent.cs](samples/dotnet/production-reference/SupportAgent.cs)
- [samples/dotnet/production-reference/Telemetry.cs](samples/dotnet/production-reference/Telemetry.cs)
- [samples/dotnet/production-reference/VersionedStorage.cs](samples/dotnet/production-reference/VersionedStorage.cs)
- [samples/dotnet/production-reference/infra/main.bicep](samples/dotnet/production-reference/infra/main.bicep)
- [samples/nodejs/production-reference/DEPLOYMENT.md](samples/nodejs/production-reference/DEPLOYMENT.md)
- [samples/nodejs/production-reference/README.md](samples/nodejs/production-reference/README.md)
- [samples/nodejs/production-reference/RUNBOOK.md](samples/nodejs/production-reference/RUNBOOK.md)
- [samples/nodejs/production-reference/env.TEMPLATE](samples/nodejs/production-reference/env.TEMPLATE)
- [samples/nodejs/production-reference/infra/main.bicep](samples/nodejs/production-reference/infra/main.bicep)
- [samples/nodejs/production-reference/package-lock.json](samples/nodejs/production-reference/package-lock.json)
- [samples/nodejs/production-reference/package.json](samples/nodejs/production-reference/package.json)
- [samples/nodejs/production-reference/src/config.ts](samples/nodejs/production-reference/src/config.ts)
- [samples/python/production-reference/README.md](samples/python/production-reference/README.md)
- [samples/shared/production-reference/readiness-matrix.md](samples/shared/production-reference/readiness-matrix.md)
- [samples/shared/production-reference/scripts/check-parity.py](samples/shared/production-reference/scripts/check-parity.py)

</details>



## Purpose and Scope

This section defines the production reference architecture for agents built with the Microsoft 365 Agents SDK. It establishes deployable patterns across supported language runtimes (.NET, Node.js/TypeScript, and Python) covering infrastructure provisioning via Bicep, configuration hardening, versioned durable storage, telemetry instrumentation, and operational readiness [docs/README.md:1-6](), [samples/nodejs/production-reference/README.md:1-16](), [samples/dotnet/production-reference/README.md:1-13](), [samples/python/production-reference/README.md:1-20](). The reference architectures implement a deterministic Web Chat support issue capture agent that demonstrates enterprise-grade security and operational constraints [samples/nodejs/production-reference/README.md:1-5](), [samples/dotnet/production-reference/README.md:1-8](), [samples/python/production-reference/README.md:1-15]().

Sources: [docs/README.md:1-6](), [samples/nodejs/production-reference/README.md:1-16](), [samples/dotnet/production-reference/README.md:1-13](), [samples/python/production-reference/README.md:1-20]()

---

## Production Readiness Matrix and Controls

Production deployment of an Agents SDK agent requires a systematic assessment against required and conditional controls. The readiness matrix defines control statuses (`verified`, `implemented`, `missing`, `not applicable`, `blocked`) and minimum evidence requirements [samples/shared/production-reference/readiness-matrix.md:1-39]().

### Required and Conditional Controls

| Control ID | Control Name | Description | Minimum Evidence |
| :--- | :--- | :--- | :--- |
| `BOUNDARY` | Deployment Boundary | Explicit channel, cloud, host, identities, callers, outbound hosts, data, and retention [samples/shared/production-reference/readiness-matrix.md:25-25](). | Deployment docs and rejected out-of-bound callers [samples/shared/production-reference/readiness-matrix.md:25-25](). |
| `CONFIG` | Configuration Hardening | Production configuration is typed/validated; startup fails if required values are absent [samples/shared/production-reference/readiness-matrix.md:26-26](). | Negative configuration tests [samples/shared/production-reference/readiness-matrix.md:26-26](). |
| `INBOUND_AUTHENTICATION` | Inbound Auth | Validates token signature, lifetime, exact audience, issuer, tenant, and cloud [samples/shared/production-reference/readiness-matrix.md:27-27](). | Unsigned, malformed, expired, and wrong-tenant checks [samples/shared/production-reference/readiness-matrix.md:27-27](). |
| `CALLER_AUTHORIZATION` | Caller Authorization | Validates trusted-app and agent-to-agent endpoints allow only expected `azp` or `appid` claims [samples/shared/production-reference/readiness-matrix.md:28-28](). | Authorized/unauthorized caller tests [samples/shared/production-reference/readiness-matrix.md:28-28](). |
| `OUTBOUND_HOSTS` | Outbound Host Policy | Least-privilege outbound host policy for token-bearing SDK calls [samples/shared/production-reference/readiness-matrix.md:29-29](). | Disallowed-host and service-URL claim mismatch checks [samples/shared/production-reference/readiness-matrix.md:29-29](). |
| `SECRETS` | Secret Management | Credentials excluded from source; secretless or managed secret paths with least privilege [samples/shared/production-reference/readiness-matrix.md:30-30](). | Infrastructure config evidence and secret scanning [samples/shared/production-reference/readiness-matrix.md:30-30](). |
| `HTTP` | HTTP Pipeline | Payload limits, safe middleware order, timeouts, and protected non-health routes [samples/shared/production-reference/readiness-matrix.md:31-31](). | HTTP integration tests for rejection and safe responses [samples/shared/production-reference/readiness-matrix.md:31-31](). |
| `OBSERVABILITY` | Telemetry & Observability | Traces, metrics, logs, sampling, redaction, retention, and alerts [samples/shared/production-reference/readiness-matrix.md:36-36](). | Telemetry inspection and alert checks [samples/shared/production-reference/readiness-matrix.md:36-36](). |

Sources: [samples/shared/production-reference/readiness-matrix.md:1-54]()

---

## Language Stacks and Entity Mapping

The reference architectures are implemented consistently across JavaScript/TypeScript, .NET, and Python. Each runtime establishes a secure hosting envelope, custom routing, middleware pipelines, and structured telemetry exporters.

```mermaid
graph TD
    User["User/WebChat"] -->|HTTPS| HostLayer["Hosting Layer"]
    
    subgraph "Language Implementations"
        HostLayer -->|Node.js| NodeApp["Express App samples/nodejs/production-reference/src/config.ts"]
        HostLayer -->|.NET 10| DotNetApp["AspNetCore sample samples/dotnet/production-reference/Program.cs"]
        HostLayer -->|Python 3.12| PyApp["Aiohttp App samples/python/production-reference/README.md"]
    end

    NodeApp --> SecPipeline["Security & JWT Middleware"]
    DotNetApp --> SecPipeline
    PyApp --> SecPipeline

    SecPipeline --> CoreSDK["CloudAdapter & AgentApplication"]
    CoreSDK --> Storage["Versioned Storage samples/dotnet/production-reference/VersionedStorage.cs"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping protocol boundaries to runtime host implementations.*

Sources: [samples/nodejs/production-reference/README.md:1-25](), [samples/dotnet/production-reference/README.md:1-50](), [samples/python/production-reference/README.md:1-35]()

---

## Infrastructure Provisioning and Bicep

Production deployments utilize Azure Bicep templates to provision required cloud resources with strict isolation and managed identity principles. The reference Bicep infrastructure provisions an Azure App Service plan, a Linux Web App instance configured with a user-assigned managed identity, an Azure Bot Service registration, and an Azure Blob Storage account [samples/nodejs/production-reference/README.md:70-75]().

### Resource Topology
1. **Azure App Service**: Hosts the agent container with system or user-assigned managed identity (`samples/nodejs/production-reference/infra/main.bicep`).
2. **Azure Bot Service**: Registers the agent endpoint, configuring OAuth connections and managed identity linkage [samples/nodejs/production-reference/README.md:70-71]().
3. **Azure Blob Storage**: Provides durable conversation state persistence with `Storage Blob Data Contributor` role assignments granted to the agent's managed identity [samples/nodejs/production-reference/README.md:71-75]().

Sources: [samples/nodejs/production-reference/README.md:70-75](), [samples/nodejs/production-reference/infra/main.bicep:1-27](), [samples/dotnet/production-reference/infra/main.bicep:1-27]()

---

## Configuration Hardening and Security Pipeline

Production configurations enforce strict startup validation, rejecting insecure defaults such as `MemoryStorage` or hardcoded secrets [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md:125-145](), [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md:110-132]().

```mermaid
graph TD
    Incoming["Incoming Request"] -->|HTTP POST| JwtVal["JWT & Token Validation"]
    JwtVal -->|Valid Issuer/Audience| HostPol["Outbound Host Validator"]
    HostPol -->|Allowed Service URL| RouteHandler["Agent Request Handler"]
    RouteHandler -->|Turn Context| AppLogic["Support Agent Logic"]
    
    subgraph "Security Controls"
        JwtVal
        HostPol
    end
```
*Diagram 2: Security pipeline validating inbound tokens and outbound host policies prior to agent turn execution.*

### Inbound and Outbound Security Controls
- **JWT Validation**: Inbound message endpoints validate token signatures, exact audience, lifetimes, issuers, and tenants [samples/shared/production-reference/readiness-matrix.md:27-27]().
- **Outbound Host Validator**: Restricts token-bearing SDK calls to explicitly allowed domains (e.g., `webchat.botframework.com`), disabling default broad Microsoft host inclusion when operating within a bounded single-channel profile [samples/nodejs/production-reference/README.md:72-73]().

Sources: [samples/nodejs/production-reference/README.md:70-77](), [samples/dotnet/production-reference/README.md:54-67](), [samples/python/production-reference/README.md:57-65]()

---

## Versioned Durable Storage and Concurrency

Production agents must persist conversation, user, and dialog state across replicas and service restarts using durable state stores [samples/shared/production-reference/readiness-matrix.md:44-44](). 

- **Versioned Blob Storage**: In .NET, `VersionedStorage` wraps the Azure Blob client to handle conditional updates, ETag versioning per turn, and create-only first writes [samples/dotnet/production-reference/README.md:71-75](), [samples/dotnet/production-reference/VersionedStorage.cs:1-50]().
- **Conflict Management**: Concurrent modifications trigger optimistic concurrency exceptions that fail safely or re-evaluate state at the domain boundary without replaying duplicate side effects [samples/nodejs/production-reference/README.md:83](), [samples/dotnet/production-reference/README.md:71-76](), [samples/python/production-reference/README.md:64-66]().

Sources: [samples/dotnet/production-reference/README.md:71-76](), [samples/dotnet/production-reference/VersionedStorage.cs:1-50](), [samples/python/production-reference/README.md:64-66]()

---

## Telemetry and Observability

Production reference agents integrate OpenTelemetry (OTel) to export structured metrics, traces, and logs while ensuring sensitive user content and tokens are redacted [samples/nodejs/production-reference/README.md:13-24](), [samples/dotnet/production-reference/README.md:68-70]().

- **Exporter Configuration**: In Node.js, `@azure/monitor-opentelemetry` is preloaded before application bootstrap (`samples/nodejs/production-reference/package.json:13-14]`).
- **Span Filtering**: In .NET and Python reference implementations, verbose internal SDK spans are filtered, exporting only reviewed application-specific telemetry spans and bounded counters to prevent data leakage and control ingestion costs [samples/dotnet/production-reference/README.md:68-70](), [samples/python/production-reference/README.md:70-72]().

Sources: [samples/nodejs/production-reference/README.md:13-24](), [samples/dotnet/production-reference/README.md:68-70](), [samples/python/production-reference/README.md:70-72](), [samples/dotnet/production-reference/Telemetry.cs:1-40]()

---

## Operational Readiness and Runbooks

Deploying the reference architecture requires strict adherence to operational runbooks covering deployment validation, smoke testing, and health probing [samples/nodejs/production-reference/README.md:50-67]().

- **Health Probes**: Hosts expose dependency-independent liveness checks (`/health/live`) and dependency-aware readiness checks (`/health/ready`) [samples/shared/production-reference/readiness-matrix.md:34-34](), [samples/nodejs/production-reference/README.md:52-55]().
- **Graceful Lifecycle**: Application hosting runtimes support request draining and telemetry flushing upon termination signals [samples/shared/production-reference/readiness-matrix.md:35-35]().

Sources: [samples/nodejs/production-reference/README.md:50-67](), [samples/shared/production-reference/readiness-matrix.md:34-38]()

---

# Page: Observability and OpenTelemetry

# Observability and OpenTelemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-for-js/skills/agents-sdk-typescript-otel/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript-otel/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript-otel/assets/start-aspire-dashboard.ps1](agent-plugins/agents-for-js/skills/agents-sdk-typescript-otel/assets/start-aspire-dashboard.ps1)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript-otel/references/sdk-signals.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript-otel/references/sdk-signals.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/SKILL.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/assets/start-aspire-dashboard.ps1](agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/assets/start-aspire-dashboard.ps1)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/references/sdk-signals.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/references/sdk-signals.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/SKILL.md](agent-plugins/agents-for-python/skills/agents-sdk-python-otel/SKILL.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/assets/start-aspire-dashboard.ps1](agent-plugins/agents-for-python/skills/agents-sdk-python-otel/assets/start-aspire-dashboard.ps1)
- [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md](agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md)
- [samples/dotnet/otel/AgentOtelExtension.cs](samples/dotnet/otel/AgentOtelExtension.cs)
- [samples/dotnet/otel/Program.cs](samples/dotnet/otel/Program.cs)
- [samples/dotnet/otel/README.md](samples/dotnet/otel/README.md)
- [samples/dotnet/otel/appsettings.json](samples/dotnet/otel/appsettings.json)
- [samples/nodejs/otel/README.md](samples/nodejs/otel/README.md)
- [samples/nodejs/otel/env.TEMPLATE](samples/nodejs/otel/env.TEMPLATE)
- [samples/nodejs/otel/package-lock.json](samples/nodejs/otel/package-lock.json)
- [samples/nodejs/otel/package.json](samples/nodejs/otel/package.json)
- [samples/nodejs/otel/src/agent.ts](samples/nodejs/otel/src/agent.ts)
- [samples/nodejs/otel/src/agentTelemetry.ts](samples/nodejs/otel/src/agentTelemetry.ts)
- [samples/nodejs/otel/src/instrumentation.ts](samples/nodejs/otel/src/instrumentation.ts)
- [samples/python/otel/README.md](samples/python/otel/README.md)
- [samples/python/otel/src/agent.py](samples/python/otel/src/agent.py)
- [samples/python/otel/src/agent_telemetry.py](samples/python/otel/src/agent_telemetry.py)
- [samples/python/otel/src/instrumentation.py](samples/python/otel/src/instrumentation.py)
- [samples/python/otel/src/main.py](samples/python/otel/src/main.py)
- [samples/python/otel/src/start_server.py](samples/python/otel/src/start_server.py)
- [samples/python/otel/start_dashboard.ps1](samples/python/otel/start_dashboard.ps1)

</details>



## Purpose and Scope

This document details the OpenTelemetry (OTel) instrumentation patterns, SDK telemetry signals, span filtering techniques, and Aspire dashboard integration implemented across the Microsoft 365 Agents SDK samples in .NET, Node.js, and Python. It covers implementation specifics for distributed tracing, metric collection, structured logging, and local visualization workflows.

Sources: [samples/dotnet/otel/AgentOtelExtension.cs:1-110](), [samples/nodejs/otel/src/instrumentation.ts:1-105](), [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/SKILL.md:1-50]()

---

## 1. OTel Instrumentation Patterns Across Languages

The Agents SDK relies on standard OpenTelemetry APIs to export traces, metrics, and logs via OpenTelemetry Protocol (OTLP) over gRPC. Each language ecosystem utilizes distinct initialization strategies to hook into the hosting environment before processing inbound requests.

### .NET Hosting and Service Configuration
In .NET applications, observability providers are registered through an extension method `ConfigureOtelProviders` defined in [samples/dotnet/otel/AgentOtelExtension.cs:17-110](). This extension configures resource attributes using `AgentsTelemetry.SourceName` and `AgentsTelemetry.SourceVersion` [samples/dotnet/otel/AgentOtelExtension.cs:24-27](), enables tracing sources (`Microsoft.AspNetCore`, `System.Net.Http`, and `AgentsTelemetry.SourceName`) [samples/dotnet/otel/AgentOtelExtension.cs:29-33](), and attaches ASP.NET Core and HTTP client instrumentation with enrichment hooks [samples/dotnet/otel/AgentOtelExtension.cs:35-82]().

The application entry point `Program.cs` invokes this extension during host construction [samples/dotnet/otel/Program.cs:10-13]():

```csharp
WebApplicationBuilder builder = WebApplication.CreateBuilder(args);
builder.ConfigureOtelProviders();
```

### Node.js Preload Instrumentation
In Node.js applications, the OpenTelemetry `NodeSDK` must be initialized prior to importing application modules or the HTTP framework. This is managed in `src/instrumentation.ts` [samples/nodejs/otel/src/instrumentation.ts:54-73]() and loaded via Node's `--import` flag during startup [samples/nodejs/otel/package.json:14-14](). The Node SDK configures OTLP gRPC exporters for traces, metrics, and logs along with `HttpInstrumentation` and `UndiciInstrumentation` [samples/nodejs/otel/src/instrumentation.ts:27-72]().

### Natural Language to Code Entity Mapping (.NET / Node.js Initialization)

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    
    NL_AgentStartup[""Initialize Agent Host""] --> CC_ProgramCsharp[""Program.cs (WebApplicationBuilder)""]
    NL_OtelConfig[""Configure Traces, Metrics & Logs""] --> CC_AgentOtelExtension[""AgentOtelExtension.ConfigureOtelProviders()""]
    NL_NodePreload[""Preload OTel NodeSDK""] --> CC_InstrumentationTs[""src/instrumentation.ts (NodeSDK)""]
    NL_ExportOTLP[""Export via OTLP gRPC""] --> CC_Exporters[""OTLPTraceExporter / OTLPMetricExporter""]

    CC_ProgramCsharp --> CC_AgentOtelExtension
    CC_InstrumentationTs --> CC_Exporters

    style sub0 fill:none,stroke:#000,stroke-width:2px
    style sub1 fill:none,stroke:#000,stroke-width:2px
```

Sources: [samples/dotnet/otel/AgentOtelExtension.cs:17-110](), [samples/dotnet/otel/Program.cs:10-13](), [samples/nodejs/otel/src/instrumentation.ts:54-73](), [samples/nodejs/otel/package.json:14-14]()

---

## 2. SDK Signals and Span Filtering

The Agents SDK emits standardized telemetry signals across tracing, metrics, and logging subsystems. These signals track the end-to-end lifecycle of inbound activities, turn processing, state storage operations, and connector requests.

### Core Telemetry Categories
- **Adapter Spans**: Track incoming activity processing and response delivery (`agents.adapter.process`, `agents.adapter.send_activities`) [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md:20-28]().
- **Application Spans**: Measure turn execution bounds (`agents.app.run`, `agents.app.route_handler`, `agents.app.before_turn`) [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md:21-21]().
- **Storage Spans**: Measure persistence overhead (`agents.storage.read`, `agents.storage.write`, `agents.storage.delete`) [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md:24-24]().
- **Connector and Auth Spans**: Capture outbound Bot Framework Connector API invocations and token acquisitions [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md:23-27]().

### Custom Span Filtering (Node.js)
To prevent telemetry pollution or reduce ingestion costs for high-frequency low-value operations (such as storage reads and writes), the Node.js sample implements a custom sampler `SpanNameFilteringSampler` [samples/nodejs/otel/src/instrumentation.ts:32-51](). This sampler checks span names against a filtered set and returns `SamplingDecision.NOT_RECORD` for matching operations while delegating other spans to a `ParentBasedSampler` [samples/nodejs/otel/src/instrumentation.ts:42-46]():

```typescript
class SpanNameFilteringSampler implements Sampler {
  private readonly filteredSpanNames: ReadonlySet<string>
  private readonly parentBased = new ParentBasedSampler({
    root: new AlwaysOnSampler(),
  })
  // ...
}
```

This sampler is supplied directly to the `NodeSDK` configuration [samples/nodejs/otel/src/instrumentation.ts:54-57]():
```typescript
const sdk = new NodeSDK({
  sampler: new SpanNameFilteringSampler([
    SpanNames.STORAGE_READ, SpanNames.STORAGE_WRITE, SpanNames.STORAGE_DELETE
  ]),
  // ...
})
```

### Natural Language to Code Entity Mapping (Span Filtering & Execution Flow)

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    
    NL_ActivityReceived[""Receive Inbound Activity""] --> CC_AdapterProcess[""agents.adapter.process""]
    NL_TurnExecution[""Execute Agent Turn""] --> CC_AppRun[""agents.app.run""]
    NL_StorageOperation[""Perform State Storage""] --> CC_StorageSpan[""SpanNames.STORAGE_READ / WRITE""]
    NL_FilteringDecision[""Filter Unwanted Spans""] --> CC_FilteringSampler[""SpanNameFilteringSampler.shouldSample()""]

    CC_AdapterProcess --> CC_AppRun
    CC_AppRun --> CC_StorageSpan
    CC_StorageSpan --> CC_FilteringSampler

    style sub0 fill:none,stroke:#000,stroke-width:2px
    style sub1 fill:none,stroke:#000,stroke-width:2px
```

Sources: [agent-plugins/agents-for-python/skills/agents-sdk-python-otel/references/sdk-signals.md:1-53](), [samples/nodejs/otel/src/instrumentation.ts:32-57]()

---

## 3. Local Visualization with the .NET Aspire Dashboard

For local development and debugging, samples across .NET, Node.js, and Python integrate seamlessly with the .NET Aspire Dashboard. The dashboard provides a unified UI for inspecting distributed traces, metrics, and structured log entries.

### Dashboard Container Deployment
The Aspire dashboard can be started locally via Docker or using helper scripts [samples/python/otel/README.md:20-37](), [samples/nodejs/otel/README.md:20-38]()`:

```bash
docker run --rm -it -p 18888:18888 -p 4317:18889 --name aspire-dashboard mcr.microsoft.com/dotnet/aspire-dashboard:9.2
```

This configuration exposes two primary ports:
- **Port 18888**: Dashboard Web UI for visualization.
- **Port 4317**: OTLP gRPC endpoint used by the agent SDK exporters to ingest telemetry [samples/python/otel/README.md:28-30]().

### Endpoint Configuration
Agents connect to the Aspire dashboard by setting environment variables in the local `.env` file or launch configuration [samples/nodejs/otel/env.TEMPLATE:9-9](), [samples/python/otel/README.md:57-61]():

```dotenv
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
```

Sources: [samples/nodejs/otel/README.md:20-38](), [samples/python/otel/README.md:20-37](), [samples/nodejs/otel/env.TEMPLATE:1-11]()

---

# Page: Integration Options

# Integration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)

</details>



This page provides an overview of the integration options available in the Microsoft 365 Agents SDK. Agents built with the SDK can be surfaced across multiple Microsoft platforms, AI stacks, and external systems while maintaining a unified programming model. For detailed technical instructions, configuration guides, and code implementations, refer to the respective child pages.

For information about building core agent logic, see [Building Agents](#2). For deployment and provisioning details, see [Deployment and Hosting](#4).

## Integration Architecture Overview

The Microsoft 365 Agents SDK abstracts channel-specific communication protocols, allowing a single `AgentApplication` instance to interact with diverse ecosystems, ranging from native Microsoft productivity apps to custom external services and AI orchestrators.

```mermaid
flowchart TD
    subgraph "Agent Runtime"
        Agent["AgentApplication"]
        State["TurnState"]
    end

    subgraph "Microsoft Services"
        Teams["Microsoft Teams (#5.1)"]
        M365["M365 Copilot (#5.2)"]
        Studio["Copilot Studio (#5.3)"]
    end

    subgraph "AI & External Ecosystems"
        AI["AI Services (#5.4)\nSemantic Kernel / Azure AI"]
        Ext["External Systems (#5.5)\nSlack / Genesys / SharePoint"]
    end

    Agent --> Teams
    Agent --> M365
    Agent --> Studio
    Agent --> AI
    Agent --> Ext
```

Sources:
- [README.md:3-11]()
- [samples/README.md:5-9]()

---

## 5.1 Microsoft Teams Integration

Microsoft Teams integration enables agents to participate in personal chats, group chats, and channel conversations. The SDK provides specialized handlers and card rendering support for Teams-specific features such as adaptive cards, task modules, message extensions, and meeting bots.

For complete implementation details, code samples, and channel configurations, see [Microsoft Teams Integration](#5.1).

Sources:
- [README.md:3-11]()

---

## 5.2 Microsoft 365 Copilot Integration

Integrating with Microsoft 365 Copilot allows your agent to function as a declarative agent or plugin within the broader Microsoft 365 ecosystem. Agents leverage Microsoft Graph and M365 context to assist users directly inside productivity apps like Word, Excel, and Teams-based Copilot chats.

For deployment guidelines, Copilot SDK samples, and ecosystem links, see [Microsoft 365 Copilot Integration](#5.2).

Sources:
- [README.md:3-11]()

---

## 5.3 Copilot Studio Integration

Copilot Studio integration connects your agent to low-code/no-code orchestration workflows. The SDK provides client libraries (`@microsoft/agents-copilotstudio-client`) and web chat components that authenticate via Microsoft Entra ID (MSAL) and interface with Power Platform APIs and Direct Line backends [samples/basic/copilotstudio-webchat-react/package.json:15-21](), [samples/basic/copilotstudio-webchat-react/src/acquireToken.ts:8-40]().

### Copilot Studio Client Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        React["React Chat Component"]
        MSAL["PublicClientApplication\n@azure/msal-browser"]
    end

    subgraph "Connection Layer"
        Client["CopilotStudioClient"]
        WebChat["CopilotStudioWebChat"]
    end

    subgraph "Service Backend"
        PPAPI["Power Platform / Copilot Studio API"]
        Agent["AgentApplication (/api/messages)"]
    end

    React --> MSAL
    React --> Client
    MSAL --> PPAPI
    Client --> WebChat
    WebChat --> PPAPI
    PPAPI --> Agent
```

For client setup, web chat integration, and server-to-server authentication details, see [Copilot Studio Integration](#5.3).

Sources:
- [samples/basic/copilotstudio-webchat-react/package.json:15-21]()
- [samples/basic/copilotstudio-webchat-react/src/acquireToken.ts:8-40]()
- [samples/basic/copilotstudio-webchat-react/src/Chat.tsx:9-53]()

---

## 5.4 AI Services Integration

The Agents SDK bridges traditional bot messaging with advanced AI frameworks. It supports integration patterns for Semantic Kernel, Azure AI Foundry, Agent Framework, and LangChain/LangGraph, enabling tool calling, structured outputs, and multi-agent orchestration.

For integration patterns, AI streaming setups, and prompt orchestration guides, see [AI Services Integration](#5.4).

Sources:
- [README.md:3-11]()

---

## 5.5 External Service Integration

Beyond Microsoft channels, agents can integrate with third-party messaging platforms and enterprise data sources. This includes connectors for Slack, Genesys customer service handoffs, named pipe communication, and document retrieval over SharePoint and external repositories.

For third-party platform connectors, handoff protocols, and enterprise retrieval examples, see [External Service Integration](#5.5).

Sources:
- [README.md:3-11]()

---

# Page: Microsoft Teams Integration

# Microsoft Teams Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-for-net/skills/teams-sdk-to-agents-sdk-dotnet-migration/SKILL.md](agent-plugins/agents-for-net/skills/teams-sdk-to-agents-sdk-dotnet-migration/SKILL.md)
- [automation/teams-sample-sync/src/report.ts](automation/teams-sample-sync/src/report.ts)
- [automation/teams-sample-sync/src/validate.ts](automation/teams-sample-sync/src/validate.ts)
- [automation/teams-sample-sync/tests/unit/report.test.ts](automation/teams-sample-sync/tests/unit/report.test.ts)
- [automation/teams-sample-sync/tests/unit/validation-path.test.ts](automation/teams-sample-sync/tests/unit/validation-path.test.ts)
- [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs](samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs)
- [samples/dotnet/teams/agent-targeted-messages/README.md](samples/dotnet/teams/agent-targeted-messages/README.md)
- [samples/dotnet/teams/bot-ai-messages/README.md](samples/dotnet/teams/bot-ai-messages/README.md)
- [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs](samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs)
- [samples/dotnet/teams/bot-attachments/README.md](samples/dotnet/teams/bot-attachments/README.md)
- [samples/dotnet/teams/bot-attachments/Services/PendingUploadStore.cs](samples/dotnet/teams/bot-attachments/Services/PendingUploadStore.cs)
- [samples/dotnet/teams/bot-cards/README.md](samples/dotnet/teams/bot-cards/README.md)
- [samples/dotnet/teams/bot-meetings/README.md](samples/dotnet/teams/bot-meetings/README.md)
- [samples/dotnet/teams/bot-message-extensions/README.md](samples/dotnet/teams/bot-message-extensions/README.md)
- [samples/dotnet/teams/bot-task-modules/README.md](samples/dotnet/teams/bot-task-modules/README.md)

</details>



## Purpose and Scope

This page documents how agents built with the Microsoft 365 Agents SDK integrate with Microsoft Teams as a deployment channel. It covers Teams-specific architecture, activity protocols, channel features, route attributes, file attachments, meetings, and configuration requirements. For information about deploying to M365 Copilot, see [Microsoft 365 Copilot Integration](#5.2). For general deployment and hosting concepts, see [Azure Bot Service Integration](#4.1).

Sources: [README.md:1-11](), [samples/dotnet/teams/agent-targeted-messages/README.md:1-4]()

---

## Integration Overview

Microsoft Teams serves as a primary deployment channel for agents built with the M365 Agents SDK. The SDK provides a channel-agnostic architecture where agent code can deploy across platforms, while leveraging specialized extensions such as `Microsoft.Agents.Extensions.MSTeams` for Teams-specific capabilities. Integration occurs through Azure Bot Service, which acts as the messaging gateway between Teams clients and agent endpoints.

The SDK's `AgentApplication` class processes incoming payloads using the Activity Protocol. In .NET, agents are decorated with `[TeamsExtension]` and subclass `AgentApplication`, mapping incoming messages and invokes using specialized attributes like `[TeamsMessageRoute]` and `[TeamsActivityRoute]` [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs:26-37]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TeamsUser["Teams User"]
        TeamsClient["Teams Desktop/Mobile/Web Client"]
    end

    subgraph "MessagingInfrastructure"
        TeamsService["Microsoft Teams Service"]
        BotConnector["Bot Framework Connector Service"]
        AzureBotService["Azure Bot Service"]
    end

    subgraph "CodeEntitySpace"
        AgentHost["AspNetCore WebHost"]
        AgentApp["AgentTargetedMessagesAgent : AgentApplication"]
        RouteHandler["OnMessageAsync(ITeamsTurnContext)"]
    end

    TeamsUser -->|"Input Message"| TeamsClient
    TeamsClient -->|"Teams Protocol"| TeamsService
    TeamsService -->|"Activity Payload"| BotConnector
    BotConnector -->|"HTTPS POST /api/messages"| AzureBotService
    AzureBotService -->|"Authenticated Request"| AgentHost
    AgentHost -->|"Invoke"| AgentApp
    AgentApp -->|"Dispatch Route"| RouteHandler
```
**Diagram: Teams Integration Natural Language to Code Entity Mapping**

Sources: [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs:26-40](), [samples/dotnet/teams/bot-attachments/README.md:1-5]()

---

## Activity Protocol and Teams Route Attributes

### Route Attributes and Handlers

The Microsoft 365 Agents SDK provides specialized routing attributes for handling Teams payloads cleanly within an `AgentApplication` subclass. For example, `[TeamsMessageRoute]` handles incoming channel messages, while file consent and invoke actions use dedicated attributes like `[TeamsFileConsentAcceptRoute]` and `[ActionExecuteRoute]` [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs:35-37](), [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs:54-56](), [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs:89-91]().

```mermaid
sequenceDiagram
    participant TeamsClient as "Teams Client"
    participant BotConnector as "Bot Framework Connector"
    participant AgentHost as "AgentTargetedMessagesAgent"
    participant RouteHandler as "OnMessageAsync"
    participant ActionRoute as "OnCancelReminderActionAsync"

    TeamsClient->>BotConnector: Send Activity / Card Action
    BotConnector->>AgentHost: HTTP POST /api/messages
    Note over AgentHost: JWT Validation & Deserialization
    AgentHost->>RouteHandler: Dispatch [TeamsMessageRoute] or [ActionExecuteRoute]
    RouteHandler->>AgentHost: Process TurnContext & State
    AgentHost->>BotConnector: Return Response / Invoke Response
    BotConnector->>TeamsClient: Render Message / Card Update
```
**Diagram: Teams Activity and Action Routing Flow**

Sources: [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs:30-145](), [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs:29-100]()

---

## Teams-Specific Features and Capabilities

### Targeted Messages

Targeted messages allow agents to send private responses or notifications within a shared channel or group chat that are visible only to a specific user. The agent uses `turnContext.Activity.IsTargetedActivity()` to detect targeted requests and routes replies accordingly [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs:41-47]().

Sources: [samples/dotnet/teams/agent-targeted-messages/README.md:1-10]()

### File Attachments and Consent Flows

Agents can receive file downloads (`application/vnd.microsoft.teams.file.download.info`) and initiate file consent cards (`application/vnd.microsoft.teams.card.file.consent`) before uploading accepted files to OneDrive [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs:32-35](). Handlers such as `OnFileConsentAcceptAsync` and `OnFileConsentDeclineAsync` manage user permissions and queue authorized uploads [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs:89-150]().

Sources: [samples/dotnet/teams/bot-attachments/README.md:1-14]()

### AI-Generated Content, Citations, and Feedback

Agents interacting via AI models can decorate messages with AI labels, citations, sensitivity markers, and feedback collection buttons. These features enrich the Teams interface with governance metadata and user response loops [samples/dotnet/teams/bot-ai-messages/README.md:1-10]().

Sources: [samples/dotnet/teams/bot-ai-messages/README.md:1-12]()

### Meeting Events and Transcripts

When integrated with Teams-managed bots and Microsoft Graph application permissions (`OnlineMeetings.Read.All`, `OnlineMeetingTranscript.Read.All`), agents can subscribe to meeting lifecycle events, participant joins/leaves, and retrieve meeting transcripts upon completion [samples/dotnet/teams/bot-meetings/README.md:1-15]().

Sources: [samples/dotnet/teams/bot-meetings/README.md:1-15]()

---

## Package Dependencies and Migration

When developing or migrating .NET bots from legacy Teams SDK (`teams.net`) packages to the Microsoft 365 Agents SDK, projects must reference the correct hosting, authentication, and Teams extension packages [agent-plugins/agents-for-net/skills/teams-sdk-to-agents-sdk-dotnet-migration/SKILL.md:15-84]().

| Legacy Package (Teams SDK) | Modern Agents SDK Equivalent |
|----------------------------|----------------------------|
| `Microsoft.Teams.Plugins.AspNetCore` | `Microsoft.Agents.Hosting.AspNetCore` + `Microsoft.Agents.Authentication.Msal` |
| Teams Routing Surface | `Microsoft.Agents.Extensions.MSTeams` |
| `Microsoft.Teams.Cards` | `Microsoft.Teams.Cards` (retained for card definitions) |

Sources: [agent-plugins/agents-for-net/skills/teams-sdk-to-agents-sdk-dotnet-migration/SKILL.md:65-84]()

---

## Configuration and Deployment

### Bot Manifest and App Registration

Teams integration requires a bot registration (Azure Bot or Teams Developer Portal) and a valid app manifest (`manifest.json`) defining bot scopes (`personal`, `team`, `groupchat`), valid domains, and resource-specific consent (RSC) permissions where required [samples/dotnet/teams/agent-targeted-messages/README.md:18-73](), [samples/dotnet/teams/bot-meetings/README.md:83-110]().

Sources: [samples/dotnet/teams/agent-targeted-messages/README.md:18-73](), [samples/dotnet/teams/bot-meetings/README.md:83-110]()

---

## Cross-Reference

- For general hosting concepts: [Local Development](#4.2)
- For Azure deployment: [Azure Bot Service Integration](#4.1)
- For authentication patterns: [User Authentication](#3.2) and [On-Behalf-Of (OBO) Authorization](#3.3)
- For M365 Copilot specifics: [Microsoft 365 Copilot Integration](#5.2)

Sources: README.md table of contents

---

# Page: Microsoft 365 Copilot Integration

# Microsoft 365 Copilot Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCSandAgentsEcosystemLinks.md](MCSandAgentsEcosystemLinks.md)
- [samples/dotnet/copilot-sdk/DungeonScribeAgent.cs](samples/dotnet/copilot-sdk/DungeonScribeAgent.cs)
- [samples/dotnet/copilot-sdk/Program.cs](samples/dotnet/copilot-sdk/Program.cs)
- [samples/dotnet/copilot-sdk/Properties/launchSettings.json](samples/dotnet/copilot-sdk/Properties/launchSettings.json)
- [samples/dotnet/copilot-sdk/README.md](samples/dotnet/copilot-sdk/README.md)
- [samples/dotnet/copilot-sdk/Tools/DiceRoller.cs](samples/dotnet/copilot-sdk/Tools/DiceRoller.cs)
- [samples/dotnet/copilot-sdk/Tools/InventoryManager.cs](samples/dotnet/copilot-sdk/Tools/InventoryManager.cs)
- [samples/dotnet/copilot-sdk/appsettings.json](samples/dotnet/copilot-sdk/appsettings.json)

</details>



This page explains how to deploy agents built with the Microsoft 365 Agents SDK to Microsoft 365 Copilot, focusing on M365 Copilot-specific features, ecosystem links, and Copilot SDK samples such as the Dungeon Scribe agent [samples/dotnet/copilot-sdk/README.md:1-12]().

For information about integrating with Microsoft Teams, see page 5.1. For Copilot Studio integration patterns, see page 5.3. For general deployment concepts, see page 4.1.

## Integration Overview

Microsoft 365 Copilot acts as a powerful deployment channel for agents built using the Microsoft 365 Agents SDK. The SDK provides channel management capabilities allowing agents to be deployed across M365 Copilot, Microsoft Teams, and WebChat without requiring core platform-specific rewrites.

### Copilot SDK Samples and Ecosystem Links

Pro-code extensions and Copilot SDK samples bridge local logic with cloud services. The M365 Agents and Copilot Studio ecosystem spans multiple repositories and tools:

```mermaid
graph TB
    subgraph "Ecosystem_Repositories"
        AgentsRepo["Agents Repository (github.com/Microsoft/Agents)"]
        AgentsForNet["Agents-for-net Repository"]
        CopilotStudioSamples["Copilot Studio Samples"]
        WebChatSamples["WebChat Samples"]
    end
    
    subgraph "Copilot_SDK_Integration"
        DungeonScribe["Dungeon Scribe Agent (samples/dotnet/copilot-sdk)"]
        GitHubCopilotSDK["GitHub.Copilot.SDK (.NET Preview)"]
        AzureBotOAuth["Azure Bot OAuth Connection (GitHub)"]
    end
    
    AgentsRepo --> AgentsForNet
    AgentsForNet --> DungeonScribe
    DungeonScribe --> GitHubCopilotSDK
    DungeonScribe --> AzureBotOAuth
    CopilotStudioSamples -.- DungeonScribe
    WebChatSamples -.- DungeonScribe
```

The table below outlines key ecosystem repositories and resources relevant to M365 Copilot and Copilot SDK integration:

| Area / Resource | Reference / Link | Description |
| :--- | :--- | :--- |
| **M365 Agents SDK Samples** | `Agents SDK Samples` | Samples and training material for the M365 Agents SDK, including Copilot Studio Skills. |
| **Copilot Studio Samples** | `Copilot Studio Samples` | Samples for extending Copilot Studio with code and external services [MCSandAgentsEcosystemLinks.md:18](). |
| **WebChat Samples** | `WebChat Samples` | Customizing WebChat, branding, multi-modal support [MCSandAgentsEcosystemLinks.md:20](). |
| **GitHub Copilot SDK** | `GitHub.Copilot.SDK` | .NET library for embedding GitHub Copilot sessions within agent workflows [samples/dotnet/copilot-sdk/README.md:3](). |

Sources: [MCSandAgentsEcosystemLinks.md:6-23](), [samples/dotnet/copilot-sdk/README.md:1-15]()

## Copilot SDK Integration Architecture

The `samples/dotnet/copilot-sdk` directory contains the **Dungeon Scribe** sample, which demonstrates how to embed the GitHub Copilot SDK inside a Microsoft 365 Agent with per-user GitHub OAuth authentication [samples/dotnet/copilot-sdk/README.md:1-3]().

### Request and Session Data Flow

```mermaid
graph TB
    subgraph "Chat_Client"
        UserMessage["User Activity (-signout or Prompt)"]
        ApiMessages["POST /api/messages"]
    end
    
    subgraph "Agent_Hosting_Layer"
        AgentsMiddleware["app.UseAgents()"]
        DungeonScribeAgent["DungeonScribeAgent : AgentApplication"]
        UserAuth["UserAuthorization.GetTurnTokenAsync()"]
    end
    
    subgraph "GitHub_Copilot_SDK"
        CopilotClient["CopilotClient.GetCopilotClientAsync()"]
        CopilotSession["ConcurrentDictionary<string, CopilotSession> _sessions"]
        ToolExecution["AIFunctions: roll_dice / manage_inventory"]
    end
    
    subgraph "Streaming_Response"
        StreamingResponse["turnContext.StreamingResponse.QueueTextChunk()"]
        ClientOutput["Token-by-Token UI Output"]
    end
    
    UserMessage --> ApiMessages
    ApiMessages --> AgentsMiddleware
    AgentsMiddleware --> DungeonScribeAgent
    DungeonScribeAgent --> UserAuth
    UserAuth --> CopilotClient
    CopilotClient --> CopilotSession
    CopilotSession --> ToolExecution
    CopilotSession --> StreamingResponse
    StreamingResponse --> ClientOutput
```

The agent hosts an `AgentApplication` implementation within ASP.NET Core (`Program.cs`), managing state via `MemoryStorage` and configuring endpoints through `MapDefaultAgentEndpoints()` [samples/dotnet/copilot-sdk/Program.cs:15-31]().

Sources: [samples/dotnet/copilot-sdk/README.md:8-17](), [samples/dotnet/copilot-sdk/Program.cs:11-33]()

## Authentication and Per-User Identity

The Dungeon Scribe sample implements per-user GitHub authentication via Azure Bot Service and the SDK's `UserAuthorization` framework [samples/dotnet/copilot-sdk/README.md:112-119]().

### OAuth Flow and Token Handling

```mermaid
graph TB
    subgraph "Authentication_Flow"
        FirstMessage["User Sends First Message"]
        AutoSignIn["UserAuthorization AutoSignIn (Azure Bot OAuth)"]
        GitHubOAuthPrompt["GitHub Device Flow / OAuth Redirect"]
        TokenAcquisition["GetTurnTokenAsync('github')"]
    end
    
    subgraph "Session_Initialization"
        GitHubToken["gho_ OAuth Token"]
        SessionConfig["SessionConfig.GitHubToken"]
        IsolatedIdentity["Per-User Copilot Session Isolation"]
    end
    
    FirstMessage --> AutoSignIn
    AutoSignIn --> GitHubOAuthPrompt
    GitHubOAuthPrompt --> TokenAcquisition
    TokenAcquisition --> GitHubToken
    GitHubToken --> SessionConfig
    SessionConfig --> IsolatedIdentity
```

1. **Trigger**: When an unauthenticated user sends a message, `UserAuthorization` automatically initiates the configured OAuth flow [samples/dotnet/copilot-sdk/README.md:116]().
2. **Token Retrieval**: The agent calls `await UserAuthorization.GetTurnTokenAsync(turnContext, UserAuthorization.DefaultHandlerName)` to acquire the `gho_` token [samples/dotnet/copilot-sdk/DungeonScribeAgent.cs:91]().
3. **Identity Isolation**: The token is bound to the Copilot session configuration, providing individual rate-limiting, quota tracking, and content filtering per user [samples/dotnet/copilot-sdk/README.md:118-119]().
4. **Sign-out Command**: Users can issue `-signout` to clear credentials and cached session maps [samples/dotnet/copilot-sdk/DungeonScribeAgent.cs:40-50]().

Sources: [samples/dotnet/copilot-sdk/README.md:114-120](), [samples/dotnet/copilot-sdk/DungeonScribeAgent.cs:39-51,91]()

## Tooling and Streaming Responses

The agent integrates tools using Microsoft.Extensions.AI abstractions (`AIFunction`) alongside real-time token streaming.

### Tool Registration and Execution

- **Dice Roller (`DiceRoller.cs`)**: Exposes `roll_dice` using standard notation (e.g., `2d6+3`) [samples/dotnet/copilot-sdk/Tools/DiceRoller.cs:15-21]().
- **Inventory Manager (`InventoryManager.cs`)**: Exposes `manage_inventory` keyed on conversation and user identifiers to maintain dynamic bag state [samples/dotnet/copilot-sdk/Tools/InventoryManager.cs:17-25]().

### Streaming Response Architecture

When the agent processes an incoming message, it queues an informative update and listens to incremental model deltas:

```csharp
await turnContext.StreamingResponse.QueueInformativeUpdateAsync("The gods confer… stand fast a moment.").ConfigureAwait(false);
// ...
using var subscription = session.On<SessionEvent>(evt =>
{
    switch (evt)
    {
        case AssistantMessageDeltaEvent deltaEvent:
            if (deltaEvent.Data?.DeltaContent is string delta && delta.Length > 0)
            {
                turnContext.StreamingResponse.QueueTextChunk(delta);
            }
            break;
        // ...
    }
});
```

Sources: [samples/dotnet/copilot-sdk/DungeonScribeAgent.cs:87-117](), [samples/dotnet/copilot-sdk/Tools/DiceRoller.cs:15-21](), [samples/dotnet/copilot-sdk/Tools/InventoryManager.cs:17-25]()

Sources: [MCSandAgentsEcosystemLinks.md](), [samples/dotnet/copilot-sdk/README.md](), [samples/dotnet/copilot-sdk/appsettings.json](), [samples/dotnet/copilot-sdk/Program.cs](), [samples/dotnet/copilot-sdk/DungeonScribeAgent.cs](), [samples/dotnet/copilot-sdk/Properties/launchSettings.json](), [samples/dotnet/copilot-sdk/Tools/InventoryManager.cs](), [samples/dotnet/copilot-sdk/Tools/DiceRoller.cs]()

---

# Page: Copilot Studio Integration

# Copilot Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/copilot-studio-client-s2s-doc.md](docs/copilot-studio-client-s2s-doc.md)
- [samples/dotnet/copilotstudio-client/README.md](samples/dotnet/copilotstudio-client/README.md)
- [samples/dotnet/copilotstudio-client/appsettings.json](samples/dotnet/copilotstudio-client/appsettings.json)
- [samples/nodejs/cards/env.TEMPLATE](samples/nodejs/cards/env.TEMPLATE)
- [samples/nodejs/cards/src/cardMessages.ts](samples/nodejs/cards/src/cardMessages.ts)
- [samples/nodejs/cards/src/index.ts](samples/nodejs/cards/src/index.ts)
- [samples/nodejs/copilotstudio-client/README.md](samples/nodejs/copilotstudio-client/README.md)
- [samples/nodejs/copilotstudio-client/env.TEMPLATE](samples/nodejs/copilotstudio-client/env.TEMPLATE)
- [samples/nodejs/copilotstudio-client/package.json](samples/nodejs/copilotstudio-client/package.json)
- [samples/nodejs/copilotstudio-client/src/index.ts](samples/nodejs/copilotstudio-client/src/index.ts)
- [samples/nodejs/copilotstudio-client/src/sampleConnectionSettings.ts](samples/nodejs/copilotstudio-client/src/sampleConnectionSettings.ts)
- [samples/nodejs/copilotstudio-skill/env.TEMPLATE](samples/nodejs/copilotstudio-skill/env.TEMPLATE)
- [samples/nodejs/copilotstudio-skill/src/agent.ts](samples/nodejs/copilotstudio-skill/src/agent.ts)
- [samples/nodejs/multi-turn-prompt/env.TEMPLATE](samples/nodejs/multi-turn-prompt/env.TEMPLATE)
- [samples/nodejs/obo-authorization/env.TEMPLATE](samples/nodejs/obo-authorization/env.TEMPLATE)
- [samples/nodejs/obo-authorization/src/index.ts](samples/nodejs/obo-authorization/src/index.ts)
- [samples/python/auto-signin/README.md](samples/python/auto-signin/README.md)
- [samples/python/cards/README.md](samples/python/cards/README.md)
- [samples/python/copilotstudio-client/README.md](samples/python/copilotstudio-client/README.md)
- [samples/python/copilotstudio-skill/README.md](samples/python/copilotstudio-skill/README.md)
- [samples/python/obo-authorization/README.md](samples/python/obo-authorization/README.md)
- [samples/python/quickstart/README.md](samples/python/quickstart/README.md)

</details>



This page documents the integration architecture and patterns between the Microsoft 365 Agents SDK and Microsoft Copilot Studio. It details three primary integration flows: building skill agents that Copilot Studio can invoke via manifest discovery, implementing client applications using `@microsoft/agents-copilotstudio-client` with interactive or Server-to-Server (S2S) authentication, and embedding conversational WebChat interfaces.

Sources: [samples/nodejs/copilotstudio-client/src/index.ts:1-41](), [samples/nodejs/copilotstudio-skill/src/agent.ts:1-26](), [samples/python/copilotstudio-client/README.md:1-24]()

## Integration Patterns

The Microsoft 365 Agents SDK supports multiple integration vectors for Copilot Studio, bridging custom bot code, client SDKs, and chat runtimes.

Title: "Integration Patterns Overview"
```mermaid
graph TB
    subgraph "Pattern 1: Skills"
        CS1["CopilotStudioAgent"]
        Skill["AgentApplication<br/>samples/nodejs/copilotstudio-skill/src/agent.ts"]
        Manifest["/manifest/echoskill-manifest-1.0.json"]
        
        CS1 -->|"1. Discover via manifest URL"| Manifest
        CS1 -->|"2. POST /api/messages"| Skill
        Skill -->|"3. Activity responses"| CS1
    end
    
    subgraph "Pattern 2: Clients"
        ClientApp["ConsoleClient<br/>samples/nodejs/copilotstudio-client/src/index.ts"]
        CSClient["CopilotStudioClient<br/>@microsoft/agents-copilotstudio-client"]
        CS2["CopilotStudioService"]
        
        ClientApp -->|"startConversationStreaming()"| CSClient
        ClientApp -->|"sendActivityStreaming()"| CSClient
        CSClient -->|"Power Platform API"| CS2
    end
    
    subgraph "Pattern 3: WebChat"
        Browser["BrowserApp"]
        WebChat["ReactWebChat<br/>botframework-webchat"]
        DirectLine["DirectLineAPI"]
        CS3["CopilotStudioService"]
        
        Browser -->|"React.render()"| WebChat
        WebChat -->|"Direct Line Protocol"| DirectLine
        DirectLine -->|"Activities"| CS3
    end
    
    subgraph "Authentication Layer"
        MSAL["ConfidentialClientApplication<br/>PublicClientApplication"]
        BotService["AzureBotService"]
        PowerPlatform["PowerPlatformAPI"]
    end
    
    Skill --> BotService
    CSClient --> MSAL
    CSClient --> PowerPlatform
    WebChat --> MSAL
```

| Pattern | Package / Module | Use Case | Authentication |
|---------|------------------|----------|----------------|
| Skills | `@microsoft/agents-hosting-express` | Extend Copilot Studio with custom backend logic / actions | Azure Bot Service JWT validation via `authorizeJWT` |
| Clients | `@microsoft/agents-copilotstudio-client` | Programmatically invoke Copilot Studio agents via S2S or delegated user auth | MSAL (`@azure/msal-node`) + Power Platform API |
| WebChat | `botframework-webchat` + `@microsoft/agents-copilotstudio-client` | Embed conversational UI in web applications | MSAL + Direct Line / Copilot Studio endpoints |

Sources: [samples/nodejs/copilotstudio-skill/src/agent.ts:1-38](), [samples/nodejs/copilotstudio-client/src/index.ts:1-94](), [samples/python/obo-authorization/README.md:1-7]()

## Building Skills for Copilot Studio

### Skill Architecture and Routing

Skills are standard `AgentApplication` instances built using `@microsoft/agents-hosting` that expose an incoming webhook endpoint protected by JWT verification and accompanied by a discoverable skill manifest.

Title: "Skill Code Entity Space Architecture"
```mermaid
graph TB
    subgraph "Code Entity Space"
        ExpressApp["express()<br/>samples/nodejs/copilotstudio-skill/src/agent.ts"]
        AuthMiddleware["authorizeJWT(authConfig)<br/>@microsoft/agents-hosting"]
        Adapter["CloudAdapter.process()<br/>@microsoft/agents-hosting"]
        AgentApp["AgentApplication.run()<br/>samples/nodejs/copilotstudio-skill/src/agent.ts"]
        MsgHandler["onActivity('message')<br/>samples/nodejs/copilotstudio-skill/src/agent.ts"]
        StaticServe["express.static('public')<br/>samples/nodejs/copilotstudio-skill/src/agent.ts"]
    end
    
    subgraph "Natural Language Space"
        CopilotStudio["Copilot Studio Agent"]
        ManifestReq["Fetch /manifest/echoskill-manifest-1.0.json"]
        PostMsg["POST /api/messages"]
    end
    
    CopilotStudio -->|"1. Request"| ManifestReq
    ManifestReq -->|"Served publicly"| StaticServe
    CopilotStudio -->|"2. Send Activity"| PostMsg
    PostMsg -->|"Route /api/messages"| AuthMiddleware
    AuthMiddleware -->|"Valid token"| Adapter
    Adapter -->|"TurnContext"| AgentApp
    AgentApp -->|"Dispatch message"| MsgHandler
```

In `samples/nodejs/copilotstudio-skill/src/agent.ts`, the Express server mounts static files unauthenticated so that Copilot Studio can read the manifest, while protecting `/api/messages` with `authorizeJWT(authConfig)` [samples/nodejs/copilotstudio-skill/src/agent.ts:32-38]():

```typescript
// Serve static files BEFORE auth so /manifest.json is publicly accessible
server.use(express.static(path.join(__dirname, '..', 'public')))

// Auth only on the messages endpoint
server.post('/api/messages', authorizeJWT(authConfig), (req, res) =>
  adapter.process(req, res, (context) => skillAgent.run(context))
)
```

Sources: [samples/nodejs/copilotstudio-skill/src/agent.ts:26-38]()

### Skill Manifest and Environment Configuration

Skills require a static manifest file describing endpoints, protocol versions (`BotFrameworkV3`), and application IDs. Additionally, environment variables configure the service connection:

[samples/nodejs/cards/env.TEMPLATE:1-7]()

Configuration keys map service connections and allow wildcard service URL matching (`connectionsMap__0__serviceUrl=*`) for inbound message validation.

Sources: [samples/nodejs/cards/env.TEMPLATE:1-7](), [samples/nodejs/copilotstudio-skill/src/agent.ts:1-26]()

## Creating Copilot Studio Clients

### Client SDK Implementation

The `@microsoft/agents-copilotstudio-client` package provides `CopilotStudioClient`, `ScopeHelper`, and `UserAgentHelper` to communicate directly with Copilot Studio agents [samples/nodejs/copilotstudio-client/src/index.ts:1-117]().

Title: "Client Authentication and Streaming Data Flow"
```mermaid
graph TB
    subgraph "Code Entity Space"
        MainFn["main()<br/>samples/nodejs/copilotstudio-client/src/index.ts"]
        GetToken["getToken()<br/>samples/nodejs/copilotstudio-client/src/index.ts"]
        S2SToken["acquireS2SToken()<br/>samples/nodejs/copilotstudio-client/src/index.ts"]
        UserToken["acquireToken()<br/>samples/nodejs/copilotstudio-client/src/index.ts"]
        ClientInit["new CopilotStudioClient()<br/>@microsoft/agents-copilotstudio-client"]
        StartStream["copilotClient.startConversationStreaming()<br/>@microsoft/agents-copilotstudio-client"]
        SendStream["copilotClient.sendActivityStreaming()<br/>@microsoft/agents-copilotstudio-client"]
    end
    
    subgraph "External Systems"
        MSALNode["@azure/msal-node<br/>Confidential / Public Client"]
        PowerPlatformAPI["Power Platform API<br/>https://api.powerplatform.com"]
    end
    
    MainFn -->|"Determine Auth"| GetToken
    GetToken -->|"useS2SConnection"| S2SToken
    GetToken -->|"Interactive user"| UserToken
    S2SToken -->|"acquireTokenByClientCredential()"| MSALNode
    UserToken -->|"acquireTokenInteractive()"| MSALNode
    MSALNode -->|"Access Token"| ClientInit
    ClientInit -->|"Initialize"| StartStream
    StartStream -->|"HTTPS Stream"| PowerPlatformAPI
    MainFn -->|"User input"| SendStream
    SendStream -->|"POST Activities"| PowerPlatformAPI
```

### Authentication Modes: S2S vs. Delegated

The client supports both User Interactive (delegated) and Server-to-Server (S2S / client credentials) token acquisition flows [samples/nodejs/copilotstudio-client/src/index.ts:21-67]():

- **S2S Authentication**: Uses `ConfidentialClientApplication` with `appClientSecret` to acquire tokens via client credentials [samples/nodejs/copilotstudio-client/src/index.ts:21-41]().
- **User Interactive Authentication**: Uses `PublicClientApplication` with interactive browser login and local MSAL token caching [samples/nodejs/copilotstudio-client/src/index.ts:43-67](), [samples/nodejs/copilotstudio-client/src/index.ts:75-77]().

Sources: [samples/nodejs/copilotstudio-client/src/index.ts:1-94](), [samples/nodejs/copilotstudio-client/package.json:16-20]()

## WebChat and OBO Authorization Integration

### On-Behalf-Of (OBO) Authorization Flow

When an agent needs to invoke Copilot Studio or downstream APIs on behalf of an authenticated user, the Agents SDK utilizes Azure Bot Service OAuth connections coupled with OBO token exchanges [samples/python/obo-authorization/README.md:1-7]().

The configuration specifies dual connections (`serviceConnection` and `oboConnection`) mapped via `connectionsMap` [samples/nodejs/obo-authorization/env.TEMPLATE:1-20]():

```env
connections__serviceConnection__settings__clientId= # Bot App ID
connections__serviceConnection__settings__clientSecret= # Bot Secret
connections__serviceConnection__settings__tenantId= # Tenant ID

connections__oboConnection__settings__clientId= # OBO App ID
connections__oboConnection__settings__clientSecret= # OBO Secret
connections__oboConnection__settings__tenantId= # Tenant ID

connectionsMap__0__connection=serviceConnection
connectionsMap__0__serviceUrl=*
connectionsMap__1__connection=oboConnection
connectionsMap__1__serviceUrl=obo
```

Sources: [samples/nodejs/obo-authorization/env.TEMPLATE:1-20](), [samples/python/obo-authorization/README.md:1-45]()

---

# Page: AI Services Integration

# AI Services Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs](samples/dotnet/Agent Framework/Agent/WeatherAgent.cs)
- [samples/dotnet/Agent Framework/Program.cs](samples/dotnet/Agent Framework/Program.cs)
- [samples/dotnet/Agent Framework/README.md](samples/dotnet/Agent Framework/README.md)
- [samples/dotnet/Agent Framework/Tools/DateTimeFunctionTool.cs](samples/dotnet/Agent Framework/Tools/DateTimeFunctionTool.cs)
- [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs](samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs)
- [samples/dotnet/Agent Framework/appPackage/manifest.json](samples/dotnet/Agent Framework/appPackage/manifest.json)
- [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs](samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs)
- [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgentResponse.cs](samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgentResponse.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/AdaptiveCardPlugin.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/AdaptiveCardPlugin.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/DateTimePlugin.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/DateTimePlugin.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecast.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecast.cs)
- [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs](samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs)
- [samples/dotnet/semantic-kernel-multiturn/Program.cs](samples/dotnet/semantic-kernel-multiturn/Program.cs)
- [samples/dotnet/semantic-kernel-multiturn/README.md](samples/dotnet/semantic-kernel-multiturn/README.md)
- [samples/dotnet/semantic-kernel-multiturn/WeatherAgent.cs](samples/dotnet/semantic-kernel-multiturn/WeatherAgent.cs)
- [samples/dotnet/semantic-kernel-multiturn/appManifest/manifest.json](samples/dotnet/semantic-kernel-multiturn/appManifest/manifest.json)
- [samples/nodejs/langchain-multiturn/README.md](samples/nodejs/langchain-multiturn/README.md)
- [samples/nodejs/langchain-multiturn/env.TEMPLATE](samples/nodejs/langchain-multiturn/env.TEMPLATE)
- [samples/nodejs/langchain-multiturn/package-lock.json](samples/nodejs/langchain-multiturn/package-lock.json)
- [samples/nodejs/langchain-multiturn/package.json](samples/nodejs/langchain-multiturn/package.json)
- [samples/nodejs/langchain-multiturn/src/index.ts](samples/nodejs/langchain-multiturn/src/index.ts)
- [samples/nodejs/langchain-multiturn/src/tools/adaptiveCardTool.ts](samples/nodejs/langchain-multiturn/src/tools/adaptiveCardTool.ts)
- [samples/nodejs/langchain-multiturn/src/tools/dateTimeTool.ts](samples/nodejs/langchain-multiturn/src/tools/dateTimeTool.ts)
- [samples/nodejs/langchain-multiturn/src/tools/progressContext.ts](samples/nodejs/langchain-multiturn/src/tools/progressContext.ts)
- [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts](samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts)
- [samples/nodejs/langchain-multiturn/src/weatherAgent.ts](samples/nodejs/langchain-multiturn/src/weatherAgent.ts)
- [samples/python/agent-framework/README.md](samples/python/agent-framework/README.md)
- [samples/python/agent-framework/env.TEMPLATE](samples/python/agent-framework/env.TEMPLATE)
- [samples/python/agent-framework/src/agent.py](samples/python/agent-framework/src/agent.py)
- [samples/python/agent-framework/src/tools/progress.py](samples/python/agent-framework/src/tools/progress.py)
- [samples/python/agent-framework/src/tools/weather_lookup.py](samples/python/agent-framework/src/tools/weather_lookup.py)
- [samples/python/semantic-kernel-multiturn/README.md](samples/python/semantic-kernel-multiturn/README.md)
- [samples/python/semantic-kernel-multiturn/env.TEMPLATE](samples/python/semantic-kernel-multiturn/env.TEMPLATE)
- [samples/python/semantic-kernel-multiturn/requirements.txt](samples/python/semantic-kernel-multiturn/requirements.txt)
- [samples/python/semantic-kernel-multiturn/src/agent.py](samples/python/semantic-kernel-multiturn/src/agent.py)
- [samples/python/semantic-kernel-multiturn/src/app.py](samples/python/semantic-kernel-multiturn/src/app.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/__init__.py](samples/python/semantic-kernel-multiturn/src/plugins/__init__.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/adaptive_card_plugin.py](samples/python/semantic-kernel-multiturn/src/plugins/adaptive_card_plugin.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/date_time_plugin.py](samples/python/semantic-kernel-multiturn/src/plugins/date_time_plugin.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast.py](samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast_plugin.py](samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast_plugin.py)
- [samples/python/semantic-kernel-multiturn/src/start_server.py](samples/python/semantic-kernel-multiturn/src/start_server.py)

</details>



## Purpose and Scope

This document explains how to integrate AI services, LLM providers, and orchestration frameworks into agents built with the Microsoft 365 Agents SDK. The SDK is designed to be AI-agnostic, allowing developers to bring their preferred AI integration stack—including Semantic Kernel, Microsoft Agent Framework, Azure AI Foundry, LangChain, or LangGraph. This page details implementation patterns, data flows, and code entity mappings across .NET, Node.js, and Python samples.

Sources: [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:1-49](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:1-31](), [samples/python/semantic-kernel-multiturn/src/agent.py:1-15]()

## Integration Architecture Overview

The Microsoft 365 Agents SDK decouples protocol handling from AI orchestration. Incoming activities are received by the host adapter (`CloudAdapter`), dispatched to the `AgentApplication` base class or application builder, and then passed to the chosen AI execution engine (such as `ChatClientAgent`, Semantic Kernel `ChatCompletionAgent`, or a LangGraph agent workflow).

```mermaid
graph TB
    subgraph "Code Entity Space: Agent Application Layer"
        TurnHandler["WeatherAgent / on_message<br/>samples/dotnet/Agent Framework/Agent/WeatherAgent.cs"]
        StreamResp["ITurnContext.StreamingResponse<br/>QueueInformativeUpdateAsync"]
        
        subgraph "AI Orchestration Engines"
            SK["ChatCompletionAgent<br/>Semantic Kernel (.NET/Python)"]
            AF["Agent Framework / AIAgent<br/>samples/dotnet/Agent Framework/Agent/WeatherAgent.cs"]
            LC["createAgent<br/>LangGraph Node.js<br/>samples/nodejs/langchain-multiturn/src/weatherAgent.ts"]
        end
    end
    
    subgraph "Agents SDK Infrastructure"
        AgentApp["AgentApplication<br/>TurnContext / TurnState"]
        Storage["MemoryStorage / IStorage"]
    end
    
    subgraph "LLM and Tool Providers"
        AzureOpenAI["AzureOpenAIClient / OpenAIChatClient"]
        OpenWeather["WeatherLookupTool / OpenWeatherMapService"]
    end
    
    TurnHandler --> StreamResp
    TurnHandler --> AF
    TurnHandler --> SK
    TurnHandler --> LC
    
    AF --> AzureOpenAI
    SK --> AzureOpenAI
    LC --> AzureOpenAI
    
    AF --> WeatherLookupTool["WeatherLookupTool.GetCurrentWeatherForLocation"]
    SK --> WeatherForecastPlugin["WeatherForecastPlugin"]
    LC --> weatherForecastTool["weatherForecastTool"]
    
    TurnHandler --> AgentApp
    AgentApp --> Storage
```

Sources: [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:61-98](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:183-189](), [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:18-53]()

## Microsoft Agent Framework Integration

The Microsoft Agent Framework (`Microsoft.Agents.AI` in .NET and `agent-framework` in Python) provides native agent abstractions that integrate directly with `AgentApplication` and `ITurnContext`. 

### .NET Agent Framework Implementation

In the .NET Agent Framework sample, `WeatherAgent` inherits from `AgentApplication` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:18-19]() and manages turn processing inside `OnMessageAsync` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:61-98](). Tool execution leverages `WeatherLookupTool`, which dynamically interacts with the active `ITurnContext` to queue informative progress updates before sending final answers [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:18-152]().

```mermaid
graph LR
    subgraph "Code Entity Space: .NET"
        Prog["Program.cs<br/>WebApplicationBuilder"] --> WA["WeatherAgent<br/>AgentApplication"]
        WA --> GC["GetClientAgent<br/>ChatClientAgent"]
        GC --> CC["IChatClient<br/>AzureOpenAIClient"]
        WA --> WLT["WeatherLookupTool<br/>ITurnContext"]
    end
    
    subgraph "Execution Flow"
        Activity["ActivityTypes.Message"] --> OnMsg["OnMessageAsync"]
        OnMsg --> QueueUpdate["StreamingResponse.QueueInformativeUpdateAsync"]
        OnMsg --> RunStream["_agent.RunStreamingAsync"]
        RunStream --> Chunk["QueueTextChunk"]
    end
```

Sources: [samples/dotnet/Agent Framework/Program.cs:34-42](), [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:39-98](), [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:140-152]()

### Python Agent Framework Implementation

The Python Agent Framework sample configures an `AgentApplication` instance alongside an `Agent` runner powered by `OpenAIChatClient` [samples/python/agent-framework/src/agent.py:55-92](). Tools are decorated with `@tool` and can report progress back via the `ITurnContext` proxy [samples/python/agent-framework/src/tools/weather_lookup.py:45-80]().

```mermaid
graph LR
    subgraph "Code Entity Space: Python"
        Main["app.py / start_server.py"] --> AgentApp["AGENT_APP<br/>AgentApplication"]
        AgentApp --> Decorator["@AGENT_APP.activity('message')<br/>on_message"]
        Decorator --> WeatherAgent["WEATHER_AGENT<br/>Agent"]
        WeatherAgent --> Client["OpenAIChatClient"]
        WeatherAgent --> Tools["get_current_weather<br/>@tool"]
    end
```

Sources: [samples/python/agent-framework/src/agent.py:55-151](), [samples/python/agent-framework/src/tools/weather_lookup.py:45-80]()

Sources: [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:1-131](), [samples/python/agent-framework/src/agent.py:1-156]()

## Semantic Kernel Integration

Semantic Kernel integration is implemented across .NET and Python samples (`semantic-kernel-multiturn`), utilizing `ChatCompletionAgent` with kernel plugins for date-time lookup, weather forecasting, and Adaptive Card generation.

### Semantic Kernel .NET Flow

In the .NET sample, `WeatherForecastAgent` clones a root `Kernel`, injects instance plugins, and invokes the chat completion agent within a multi-turn history loop [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:38-61]().

```mermaid
graph TB
    subgraph "Code Entity Space: .NET Semantic Kernel"
        Program["Program.cs"] --> AgentSetup["WeatherForecastAgent<br/>Constructor"]
        AgentSetup --> KernelClone["Kernel.Clone()"]
        KernelClone --> AddPlugins["KernelPlugins.Add<br/>DateTimePlugin, WeatherForecastPlugin, AdaptiveCardPlugin"]
        AddPlugins --> CCA["ChatCompletionAgent<br/>_agent"]
        
        Invoke["InvokeAgentAsync"] --> AddHist["chatHistory.Add()"]
        AddHist --> InvokeAsync["_agent.InvokeAsync()"]
        InvokeAsync --> TryParse["TryParseResponse"]
    end
```

Sources: [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:38-106]()

### Semantic Kernel Python Flow

The Python Semantic Kernel sample instantiates a `Kernel()`, registers plugins (`DateTimePlugin`, `WeatherForecastPlugin`, `AdaptiveCardPlugin`), and uses a `ChatCompletionAgent` with `FunctionChoiceBehavior.Auto()` [samples/python/semantic-kernel-multiturn/src/agent.py:116-144]().

```mermaid
graph TB
    subgraph "Code Entity Space: Python Semantic Kernel"
        WFA["WeatherForecastAgent<br/>invoke_agent"] --> KernelInit["Kernel()"]
        KernelInit --> RegPlugins["kernel.add_plugin()<br/>DateTimePlugin, WeatherForecastPlugin, AdaptiveCardPlugin"]
        RegPlugins --> Agent["ChatCompletionAgent"]
        Agent --> RunAgent["agent.invoke()"]
        RunAgent --> Validate["RESPONSE_ADAPTER.validate_python()"]
    end
```

Sources: [samples/python/semantic-kernel-multiturn/src/agent.py:116-168]()

Sources: [samples/dotnet/semantic-kernel-multiturn/Agents/WeatherForecastAgent.cs:1-172](), [samples/python/semantic-kernel-multiturn/src/agent.py:100-176]()

## LangChain and LangGraph Integration

The Node.js `langchain-multiturn` sample demonstrates integration with LangChain and LangGraph (`@langchain/langgraph`), utilizing middleware for message bound limits and Zod schemas for structured tool outputs [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:167-189]().

```mermaid
graph TB
    subgraph "Code Entity Space: Node.js LangGraph"
        Index["index.ts"] --> App["AgentApplicationBuilder"]
        App --> AgentDef["weatherForecastAgent<br/>createAgent"]
        AgentDef --> Model["AzureChatOpenAI / ChatOpenAI"]
        AgentDef --> MW["boundedHistoryMiddleware<br/>RemoveMessage"]
        AgentDef --> Tools["weatherForecastTool, adaptiveCardTool, dateTimeTools"]
        
        TurnProc["ActivityHandler"] --> RunAgent["weatherForecastAgent.invoke()"]
        RunAgent --> ZodVal["weatherForecastAgentTransportSchema<br/>z.object()"]
    end
```

Sources: [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:133-189]()

Sources: [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:1-263](), [samples/nodejs/langchain-multiturn/package.json:1-43]()

## Integration Pattern Comparison

| Orchestration Stack | Supported Languages | State Persistence Mechanism | Tool Declaration & Validation | Streaming & Progress Support |
|---|---|---|---|---|
| **Microsoft Agent Framework** | .NET, Python | `TurnState` conversation values / `AgentSession` | Native delegates / `@tool` decorators | `StreamingResponse.QueueInformativeUpdateAsync` |
| **Semantic Kernel** | .NET, Python | `ChatHistory` / custom checkpointers | `KernelPlugin` classes & methods | Custom chunk iteration / streaming handlers |
| **LangChain / LangGraph** | Node.js, Python | LangGraph checkpointers (`MemorySaver`) | LangChain tool definitions / Zod schemas | Turn-context proxy or event listeners |
| **Direct LLM Client** | All | `TurnState` storage layers | Native provider function calling | Direct chunk streaming from `IChatClient` |

Sources: [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:61-98](), [samples/python/semantic-kernel-multiturn/src/agent.py:125-152](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:167-189]()

---

# Page: External Service Integration

# External Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/genesys-handoff/Genesys/GenesysConnectionSetting.cs](samples/dotnet/genesys-handoff/Genesys/GenesysConnectionSetting.cs)
- [samples/dotnet/genesys-handoff/Genesys/GenesysMessageSender.cs](samples/dotnet/genesys-handoff/Genesys/GenesysMessageSender.cs)
- [samples/dotnet/genesys-handoff/Genesys/GenesysNotificationService.cs](samples/dotnet/genesys-handoff/Genesys/GenesysNotificationService.cs)
- [samples/dotnet/genesys-handoff/Genesys/GenesysWebhookHandler.cs](samples/dotnet/genesys-handoff/Genesys/GenesysWebhookHandler.cs)
- [samples/dotnet/genesys-handoff/Genesys/IGenesysConnectionSettings.cs](samples/dotnet/genesys-handoff/Genesys/IGenesysConnectionSettings.cs)
- [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs](samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs)
- [samples/dotnet/genesys-handoff/Program.cs](samples/dotnet/genesys-handoff/Program.cs)
- [samples/dotnet/genesys-handoff/README.md](samples/dotnet/genesys-handoff/README.md)
- [samples/dotnet/genesys-handoff/Services/ActivityResponseProcessor.cs](samples/dotnet/genesys-handoff/Services/ActivityResponseProcessor.cs)
- [samples/dotnet/genesys-handoff/Services/CitationEntityProcessor.cs](samples/dotnet/genesys-handoff/Services/CitationEntityProcessor.cs)
- [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs](samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs)
- [samples/dotnet/genesys-handoff/appsettings.json](samples/dotnet/genesys-handoff/appsettings.json)
- [samples/dotnet/named-pipe-agent/MyAgent.cs](samples/dotnet/named-pipe-agent/MyAgent.cs)
- [samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj](samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj)
- [samples/dotnet/named-pipe-agent/Program.cs](samples/dotnet/named-pipe-agent/Program.cs)
- [samples/dotnet/named-pipe-agent/Properties/launchSettings.json](samples/dotnet/named-pipe-agent/Properties/launchSettings.json)
- [samples/dotnet/named-pipe-agent/README.md](samples/dotnet/named-pipe-agent/README.md)
- [samples/dotnet/named-pipe-agent/appsettings.json](samples/dotnet/named-pipe-agent/appsettings.json)
- [samples/dotnet/retrieval-agent/tests/RetrievalAgent.Tests/RetrievalAgent.Tests.csproj](samples/dotnet/retrieval-agent/tests/RetrievalAgent.Tests/RetrievalAgent.Tests.csproj)
- [samples/dotnet/slackagent/Program.cs](samples/dotnet/slackagent/Program.cs)
- [samples/dotnet/slackagent/SlackAgent.csproj](samples/dotnet/slackagent/SlackAgent.csproj)
- [samples/nodejs/README.md](samples/nodejs/README.md)
- [samples/nodejs/named-pipe-agent/README.md](samples/nodejs/named-pipe-agent/README.md)
- [samples/nodejs/named-pipe-agent/env.TEMPLATE](samples/nodejs/named-pipe-agent/env.TEMPLATE)
- [samples/nodejs/named-pipe-agent/package-lock.json](samples/nodejs/named-pipe-agent/package-lock.json)
- [samples/nodejs/named-pipe-agent/package.json](samples/nodejs/named-pipe-agent/package.json)
- [samples/nodejs/retrieval-agent/src/index.ts](samples/nodejs/retrieval-agent/src/index.ts)
- [samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts](samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts)
- [samples/python/retrieval-agent/README.md](samples/python/retrieval-agent/README.md)
- [samples/python/retrieval-agent/src/__init__.py](samples/python/retrieval-agent/src/__init__.py)
- [samples/python/retrieval-agent/src/agent.py](samples/python/retrieval-agent/src/agent.py)
- [samples/python/retrieval-agent/src/main.py](samples/python/retrieval-agent/src/main.py)
- [samples/python/retrieval-agent/src/start_server.py](samples/python/retrieval-agent/src/start_server.py)

</details>



## Purpose and Scope

This document describes patterns and practices for integrating Microsoft Agents with external third-party services, contact center platforms, enterprise repositories, and local transport mechanisms. Specifically, this page covers **Genesys Cloud live agent handoff** [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:23-86](), **Slack agent integrations** [samples/dotnet/slackagent/SlackAgent.csproj:1-1()](), **Named Pipe hosting via DirectLine** (`Microsoft.Agents.Hosting.DirectLine.NamedPipes`) [samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj:1-22](), and **SharePoint retrieval over delegated permissions** [samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts:1-53]().

---

## Integration Architecture Overview

External service integrations follow bidirectional message flow patterns where the agent acts as an intermediary or endpoint handler, translating protocol activities into external payloads and authenticating via OAuth or HMAC signatures.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Channel Space"
        USER["User<br/>ITurnContext"]
    end
    
    subgraph "Agent SDK Hosting Space"
        AGENT["GenesysHandoffAgent<br/>AgentApplication"]
        ADAPTER["IChannelAdapter<br/>ProcessProactiveAsync"]
        STORAGE["IStorage<br/>MemoryStorage"]
    end
    
    subgraph "External Service Space"
        EXTAPI["Genesys Cloud API<br/>GenesysService"]
        WEBHOOK["WebhookEndpoint<br/>/api/outbound"]
        SHAREPOINT["SharePoint Retrieval<br/>retrieveSharePoint"]
    end
    
    USER -->|"Activity"| AGENT
    AGENT -->|"Process Activity"| EXTAPI
    EXTAPI -->|"OAuth / Token"| SHAREPOINT
    EXTAPI -->|"Store State"| STORAGE
    
    WEBHOOK -->|"HTTP POST"| EXTAPI
    EXTAPI -->|"Retrieve Ref"| STORAGE
    STORAGE -->|"Get Reference"| ADAPTER
    ADAPTER -->|"Reply Activity"| USER
    
    style AGENT fill:none
    style EXTAPI fill:none
    style STORAGE fill:none
```

**Sources:** [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:23-86](), [samples/dotnet/genesys-handoff/Program.cs:17-135](), [samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts:1-53]()

---

## Authentication and Security Patterns

External integrations require robust machine-to-machine security and incoming webhook validation.

### OAuth Client Credentials and Token Caching
Clients use OAuth 2.0 Client Credentials configuration (`Connections` section in [samples/dotnet/genesys-handoff/appsettings.json:38-59]()) to acquire tokens for downstream APIs and Copilot Studio (`MCSConnection`).

### Webhook Signature Validation
Inbound webhook endpoints (e.g., `/api/outbound`) receive external event callbacks and validate requests using HMAC-SHA256 signatures (`WebhookSignatureSecret`) [samples/dotnet/genesys-handoff/Program.cs:37-42](). If validation fails, the application returns `401 Unauthorized`.

**Sources:** [samples/dotnet/genesys-handoff/appsettings.json:38-59](), [samples/dotnet/genesys-handoff/Program.cs:37-42]()

---

## Specific External Integrations

### 1. Genesys Cloud Live Agent Handoff
The Genesys handoff sample routes conversations from Microsoft Copilot Studio (MCS) to a human agent in Genesys Cloud when an escalation event occurs.

```mermaid
sequenceDiagram
    participant User as "User (Teams)"
    participant Agent as "GenesysHandoffAgent"
    participant StateMgr as "ConversationStateManager"
    participant GenesysApi as "GenesysService"
    
    User->>Agent: "Talk to person" (Activity)
    Agent->>StateMgr: IsEscalated(turnState)
    StateMgr-->>Agent: false
    Agent->>GenesysApi: SendMessageToGenesysAsync()
    GenesysApi->>GenesysApi: AuthenticateAsync()
    GenesysApi-->>Agent: Escalation initiated
```

- **Agent Class:** `GenesysHandoffAgent` extends `AgentApplication` [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:23-24]() and sets up routes [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:78-86]().
- **State Management:** `ConversationStateManager` handles `MCSConversationId`, `IsEscalated`, and `GenesysConversationId` values inside `ITurnState` [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs:17-41]().
- **Webhooks & Reset:** `Program.cs` registers `/api/outbound` for inbound agent events and `/api/conversations/reset` for clearing conversation escalation states [samples/dotnet/genesys-handoff/Program.cs:83-136]().

**Sources:** [samples/dotnet/genesys-handoff/appsettings.json:1-92](), [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:23-86](), [samples/dotnet/genesys-handoff/Services/ConversationStateManager.cs:17-41](), [samples/dotnet/genesys-handoff/Program.cs:17-136]()

### 2. Named Pipe Agent Hosting (DirectLineFlex)
For local or high-throughput out-of-process IPC channels, agents can utilize named pipes rather than standard HTTP loops.
- **Project Structure:** C# and Node.js samples use specialized hosting packages like `Microsoft.Agents.Hosting.DirectLine.NamedPipes` [samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj:19-19]() and `@microsoft/agents-hosting-directline-namedpipes` [samples/nodejs/named-pipe-agent/package.json:18-18]().
- **Execution:** The agent starts a pipe-only transport runner to receive activity batches locally.

**Sources:** [samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj:1-22](), [samples/nodejs/named-pipe-agent/package.json:1-28]()

### 3. SharePoint Retrieval Agents
Agents designed to fetch enterprise context leverage delegated tokens to query SharePoint sources.
- **Retrieval Logic:** The `retrieveSharePoint` function applies filter expressions (`createFilterExpression`) and injects delegated Authorization headers [samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts:7-27]().
- **Status Mapping:** Responses map token expirations (`notSignedIn`), missing results (`noResults`), and server errors (`serviceUnavailable`) safely into structured `RetrievalResult` objects [samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts:29-33]().

**Sources:** [samples/nodejs/retrieval-agent/src/tests/retrieval.test.ts:1-53]()

### 4. Slack Agent Integration
Slack-hosted agents connect via `SlackAgent.csproj` [samples/dotnet/slackagent/SlackAgent.csproj:1-1](), utilizing specialized channel connectors and socket mode or webhook controllers to translate Bot Framework activities into Slack interactive messages.

**Sources:** [samples/dotnet/slackagent/SlackAgent.csproj:1-1]()

---

## Best Practices and Security

- **Storage Durability:** Use persistent storage implementations like `CosmosDbPartitionedStorage` in production clusters instead of development `MemoryStorage` instances [samples/dotnet/genesys-handoff/Program.cs:25-25]().
- **Webhook Signature Enforcement:** Always configure `WebhookSignatureSecret` to prevent spoofed calls on anonymous endpoints like `/api/outbound` [samples/dotnet/genesys-handoff/Program.cs:37-42]().
- **Idempotency Protection:** Verify incoming activity identifiers against storage caches to avoid duplicate processing of retried external payloads [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:107-121]().

**Sources:** [samples/dotnet/genesys-handoff/Program.cs:25-42](), [samples/dotnet/genesys-handoff/GenesysHandoffAgent.cs:107-121]()

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/dotnet/README.md](samples/dotnet/README.md)
- [samples/dotnet/Samples.sln](samples/dotnet/Samples.sln)
- [samples/dotnet/cards/AspNetExtensions.cs](samples/dotnet/cards/AspNetExtensions.cs)
- [samples/dotnet/cards/CardMessages.cs](samples/dotnet/cards/CardMessages.cs)
- [samples/dotnet/cards/Cards.csproj](samples/dotnet/cards/Cards.csproj)
- [samples/dotnet/cards/CardsAgent.cs](samples/dotnet/cards/CardsAgent.cs)
- [samples/dotnet/cards/Program.cs](samples/dotnet/cards/Program.cs)
- [samples/dotnet/cards/Properties/launchSettings.json](samples/dotnet/cards/Properties/launchSettings.json)
- [samples/dotnet/cards/README.md](samples/dotnet/cards/README.md)
- [samples/dotnet/cards/Resources/adaptive_card.json](samples/dotnet/cards/Resources/adaptive_card.json)
- [samples/dotnet/cards/appManifest/color.png](samples/dotnet/cards/appManifest/color.png)

</details>



This page serves as the master index for all sample applications included in the Microsoft 365 Agents SDK repository. The samples demonstrate core agent features, AI integrations, rich UI cards, authentication flows, streaming responses, and platform integrations across .NET, Node.js, and Python implementations. All samples are cataloged within the `samples/` directory and managed via solutions like `samples/dotnet/Samples.sln` [samples/dotnet/Samples.sln:1-43, samples/README.md:1-9].

```mermaid
graph TB
    subgraph "Natural Language Space"
        Quickstarts["Quickstart Echo Agents"]
        AIAGents["AI-Powered Agents"]
        CardsUI["Cards and Rich UI"]
        StreamingResp["Streaming & Real-time"]
        AuthFlows["Authentication & OBO"]
        CopilotIntegration["Copilot Studio & Skills"]
        AdvancedInt["Advanced Integrations"]
    end

    subgraph "Code Entity Space"
        QuickStartDotNet["samples/dotnet/quickstart/QuickStart.csproj"]
        SemanticKernelDotNet["samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj"]
        CardsAgentDotNet["samples/dotnet/cards/CardsAgent.cs"]
        StreamingDotNet["samples/dotnet/azure-ai-streaming/AzureAIStreaming.csproj"]
        AutoSignInDotNet["samples/dotnet/auto-signin/"]
        CopilotSkillDotNet["samples/dotnet/copilotstudio-skill/CopilotStudioEchoSkill.csproj"]
        RetrievalAgentDotNet["samples/dotnet/retrieval-agent/RetrievalAgent.csproj"]
    end

    Quickstarts --> QuickStartDotNet
    AIAGents --> SemanticKernelDotNet
    CardsUI --> CardsAgentDotNet
    StreamingResp --> StreamingDotNet
    AuthFlows --> AutoSignInDotNet
    CopilotIntegration --> CopilotSkillDotNet
    AdvancedInt --> RetrievalAgentDotNet
```
Sources: [samples/dotnet/Samples.sln:5-43](), [samples/dotnet/README.md:1-22]()

## 6.1 Quickstart Samples

The quickstart samples provide the absolute simplest starting point for building an agent across all supported language runtimes. These minimal echo agents demonstrate how to bootstrap an `AgentApplication`, configure endpoints, and process incoming text activities without external dependencies.

For details, see [Quickstart Samples](#6.1).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        QuickstartConcept["Minimal Echo Agent Setup"]
    end
    
    subgraph "CodeEntitySpace"
        QuickStartProj["samples/dotnet/quickstart/QuickStart.csproj"]
        ProgramCs["samples/dotnet/cards/Program.cs"]
        AppRegistration["AgentApplication base class"]
    end

    QuickstartConcept --> QuickStartProj
    QuickstartProj --> ProgramCs
    ProgramCs --> AppRegistration
```
Sources: [samples/dotnet/Samples.sln:11-12](), [samples/dotnet/cards/Program.cs:10-23]()

## 6.2 AI-Powered Agent Samples

AI-powered samples showcase how to integrate advanced language models and orchestration frameworks into agents. These include implementations using Semantic Kernel, Microsoft Agent Framework, Azure AI Foundry, and LangChain for multi-turn conversations and context management.

For details, see [AI-Powered Agent Samples](#6.2).

Sources: [samples/dotnet/README.md:10-18](), [samples/dotnet/Samples.sln:20-27]()

## 6.3 Cards and Rich UI Samples

Rich UI samples demonstrate how to construct engaging user experiences using Adaptive Cards, Hero Cards, Receipt Cards, and Animation Cards. They include complete card definitions, layout resources, and channel-specific app manifests [samples/dotnet/cards/CardMessages.cs:16-168, samples/dotnet/cards/Resources/adaptive_card.json:1-204].

For details, see [Cards and Rich UI Samples](#6.3).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CardInteraction["Rich Card Layouts & App Manifests"]
    end
    
    subgraph "CodeEntitySpace"
        CardsProj["samples/dotnet/cards/Cards.csproj"]
        CardMessagesClass["samples/dotnet/cards/CardMessages.cs"]
        AdaptiveCardJson["samples/dotnet/cards/Resources/adaptive_card.json"]
        CardsAgentClass["samples/dotnet/cards/CardsAgent.cs"]
    end

    CardInteraction --> CardsProj
    CardsProj --> CardsAgentClass
    CardsAgentClass --> CardMessagesClass
    CardMessagesClass --> AdaptiveCardJson
```
Sources: [samples/dotnet/cards/Cards.csproj:1-14](), [samples/dotnet/cards/CardMessages.cs:14-87](), [samples/dotnet/cards/Resources/adaptive_card.json:1-10]()

## 6.4 Streaming and Real-time Samples

Streaming samples implement real-time response generation using Azure AI services. They manage server-sent events, token chunking, feedback loops, and informative updates to deliver low-latency conversational feedback.

For details, see [Streaming and Real-time Samples](#6.4).

Sources: [samples/dotnet/README.md:11](), [samples/dotnet/Samples.sln:5]()

## 6.5 Authentication Samples

Authentication samples cover bot authentication validation, user sign-in flows, OAuth provider connections, On-Behalf-Of (OBO) token exchanges, and Entra Agent ID sidecar integration patterns. They rely on token validation extensions and MSAL libraries [samples/dotnet/cards/AspNetExtensions.cs:42-108].

For details, see [Authentication Samples](#6.5).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AuthVerification["OAuth & Token Validation Flows"]
    end
    
    subgraph "CodeEntitySpace"
        AspNetExtensionsClass["samples/dotnet/cards/AspNetExtensions.cs"]
        AutoSignInProj["samples/dotnet/auto-signin/"]
        OBOProj["samples/dotnet/obo-authorization/"]
        EntraSidecarProj["samples/dotnet/entra-agent-id-sidecar/"]
    end

    AuthVerification --> AspNetExtensionsClass
    AspNetExtensionsClass --> AutoSignInProj
    AspNetExtensionsClass --> OBOProj
    AspNetExtensionsClass --> EntraSidecarProj
```
Sources: [samples/dotnet/cards/AspNetExtensions.cs:23-108](), [samples/dotnet/README.md:8-9](), [samples/dotnet/Samples.sln:22-25,42]()

## 6.6 Copilot Studio Integration Samples

Copilot Studio samples illustrate interoperability with Microsoft Copilot Studio through skill definitions, S2S authentication, client applications, and React-based web chat clients.

For details, see [Copilot Studio Integration Samples](#6.6).

Sources: [samples/dotnet/README.md:12-13](), [samples/dotnet/Samples.sln:7-9]()

## 6.7 Advanced Integration Samples

Advanced integration samples feature complex enterprise scenarios including Genesys live agent handoffs, multi-agent hosting in a single process, retrieval-augmented generation (RAG) over SharePoint, named pipe communication, Slack integration, and OpenTelemetry observability instrumentation.

For details, see [Advanced Integration Samples](#6.7).

Sources: [samples/dotnet/README.md:14-22](), [samples/dotnet/Samples.sln:13,28-41]()

---

# Page: Quickstart Samples

# Quickstart Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/auto-signin/AutoSignIn.csproj](samples/dotnet/auto-signin/AutoSignIn.csproj)
- [samples/dotnet/copilotstudio-skill/CopilotStudioEchoSkill.csproj](samples/dotnet/copilotstudio-skill/CopilotStudioEchoSkill.csproj)
- [samples/dotnet/genesys-handoff/GenesysHandoff.csproj](samples/dotnet/genesys-handoff/GenesysHandoff.csproj)
- [samples/dotnet/multiagent/MultiAgent.csproj](samples/dotnet/multiagent/MultiAgent.csproj)
- [samples/dotnet/obo-authorization/OBOAuthorization.csproj](samples/dotnet/obo-authorization/OBOAuthorization.csproj)
- [samples/dotnet/proactive/Proactive.csproj](samples/dotnet/proactive/Proactive.csproj)
- [samples/dotnet/quickstart/QuickStart.csproj](samples/dotnet/quickstart/QuickStart.csproj)
- [samples/nodejs/quickstart/README.md](samples/nodejs/quickstart/README.md)
- [samples/nodejs/quickstart/env.TEMPLATE](samples/nodejs/quickstart/env.TEMPLATE)
- [samples/nodejs/quickstart/package-lock.json](samples/nodejs/quickstart/package-lock.json)
- [samples/nodejs/quickstart/package.json](samples/nodejs/quickstart/package.json)
- [samples/nodejs/quickstart/src/index.ts](samples/nodejs/quickstart/src/index.ts)
- [samples/nodejs/quickstart/tsconfig.json](samples/nodejs/quickstart/tsconfig.json)
- [samples/python/quickstart/src/agent.py](samples/python/quickstart/src/agent.py)

</details>



The quickstart samples provide minimal echo agent implementations across all three SDK languages (.NET, Node.js, Python) demonstrating the fundamental patterns for creating and running M365 agents. These samples serve as starting points for developers new to the SDK and as templates for building custom agents.

For AI-integrated agents using Semantic Kernel or Azure AI, see [AI-Powered Agent Samples](#6.2). For authentication patterns beyond basic service authentication, see [Authentication Samples](#6.5).

## Overview

Each quickstart sample implements the same basic functionality: an echo agent that receives messages, maintains conversation state with a message counter, and responds by echoing the user's input prefixed with the count. The samples demonstrate:

- **AgentApplication initialization** with minimal configuration
- **Activity handler registration** for processing incoming messages
- **Conversation state management** using in-memory storage
- **Anonymous and authenticated modes** for local development and Azure deployment
- **Basic testing workflows** using the Teams App Test Tool or Azure Bot Service WebChat

All quickstart samples support two execution modes:
1. **Anonymous mode**: No authentication, suitable for local testing with the Teams App Test Tool
2. **Authenticated mode**: Uses MSAL for bot service authentication, required for Azure Bot Service integration

## Sample Organization

```mermaid
graph TB
    subgraph "Quickstart Samples Structure"
        NODEJS["samples/nodejs/quickstart/"]
        DOTNET["samples/dotnet/quickstart/"]
        PYTHON["samples/python/quickstart/"]
        
        NODEJS --> NODEJS_SRC["src/index.ts"]
        NODEJS --> NODEJS_PKG["package.json"]
        NODEJS --> NODEJS_ENV["env.TEMPLATE"]
        NODEJS --> NODEJS_TS["tsconfig.json"]
        
        DOTNET --> DOTNET_PROG["Program.cs"]
        DOTNET --> DOTNET_PROJ["QuickStart.csproj"]
        DOTNET --> DOTNET_APP["appsettings.json"]
        
        PYTHON --> PYTHON_MAIN["src/agent.py"]
        PYTHON --> PYTHON_REQ["requirements.txt"]
        PYTHON --> PYTHON_ENV["env.template"]
    end
    
    subgraph "Core Dependencies"
        NODEJS_PKG --> HOSTING_EXP["@microsoft/agents-hosting-express"]
        NODEJS_PKG --> PLAYGROUND["@microsoft/m365agentsplayground"]
        
        DOTNET_PROJ --> HOSTING_ASPNET["Microsoft.Agents.Hosting.AspNetCore"]
        DOTNET_PROJ --> AUTH_MSAL["Microsoft.Agents.Authentication.Msal"]
    end
    
    subgraph "Execution Modes"
        ANON["Anonymous Mode<br/>npm run start:anon / dotnet run"]
        AUTH["Authenticated Mode<br/>npm start / dotnet run with config"]
        
        ANON --> TESTTOOL["Teams App Test Tool<br/>localhost:3978"]
        AUTH --> DEVTUNNEL["dev tunnel"]
        DEVTUNNEL --> AZUREBOT["Azure Bot Service<br/>WebChat"]
    end
    
    NODEJS_SRC -.runs in.-> ANON
    NODEJS_SRC -.runs in.-> AUTH
    DOTNET_PROG -.runs in.-> ANON
    DOTNET_PROG -.runs in.-> AUTH
    PYTHON_MAIN -.runs in.-> ANON
    PYTHON_MAIN -.runs in.-> AUTH
```

**Purpose**: This diagram shows the file structure of quickstart samples across languages and their relationship to core dependencies and execution modes.

Sources: [samples/nodejs/quickstart/package.json:1-32](), [samples/nodejs/quickstart/src/index.ts:1-43](), [samples/dotnet/quickstart/QuickStart.csproj:1-15](), [samples/python/quickstart/src/agent.py:1-64](), [samples/nodejs/quickstart/README.md:1-104]()

## Key Components Demonstrated

### AgentApplication Initialization

All quickstart samples initialize an `AgentApplication` instance with minimal configuration:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **Storage** | Persist conversation state | `MemoryStorage` for development; production should use CosmosDB or Blob storage |
| **FileDownloaders** | Handle attachment downloads | `AttachmentDownloader` instance (Node.js only in provided samples) |
| **TurnState** | Type-safe state management | Custom interface defining conversation properties (e.g., `count`) |

### Event Handlers

The samples demonstrate two primary activity handler patterns:

1. **Conversation Update Handler**: `onConversationUpdate('membersAdded')` (Node.js) or `@AGENT_APP.conversation_update("membersAdded")` (Python) - Sends welcome message when users join
2. **Message Handler**: `onActivity(ActivityTypes.Message)` (Node.js) or `@AGENT_APP.activity("message")` (Python) - Processes all incoming text messages

### State Management

Each sample maintains conversation state with properties that persist across turns within a conversation. This demonstrates:
- State access via `state.conversation` property
- State mutation and automatic persistence
- Default value handling (e.g., `count ?? 0`)

Sources: [samples/nodejs/quickstart/src/index.ts:8-41](), [samples/python/quickstart/src/agent.py:31-54](), [samples/nodejs/quickstart/README.md:1-104]()

## Node.js Quickstart Architecture

```mermaid
graph TB
    subgraph "Natural Language Space: Express Hosting & Event Routing"
        NL_INIT["Initialize Express Server & Storage"]
        NL_WELCOME["Handle New Member Greeting"]
        NL_MSG["Process Incoming Echo Message"]
    end

    subgraph "Code Entity Space: samples/nodejs/quickstart/src/index.ts"
        IMPORT["import { startServer } from '@microsoft/agents-hosting-express'<br/>import { AgentApplication, MemoryStorage, TurnContext, TurnState, AttachmentDownloader } from '@microsoft/agents-hosting'"]
        
        STORAGE["const storage = new MemoryStorage()<br/>[samples/nodejs/quickstart/src/index.ts:19]"]
        DOWNLOADER["const downloader = new AttachmentDownloader()<br/>[samples/nodejs/quickstart/src/index.ts:21]"]
        
        AGENTAPP["const agentApp = new AgentApplication&lt;ApplicationTurnState&gt;({ storage, fileDownloaders: [downloader] })<br/>[samples/nodejs/quickstart/src/index.ts:23-26]"]
        
        HANDLER1["agentApp.onConversationUpdate('membersAdded', async (context: TurnContext, state: ApplicationTurnState) => {<br/>  await context.sendActivity('Hello and Welcome!')<br/>})<br/>[samples/nodejs/quickstart/src/index.ts:29-31]"]
        
        HANDLER2["agentApp.onActivity(ActivityTypes.Message, async (context: TurnContext, state: ApplicationTurnState) => {<br/>  let count = state.conversation.count ?? 0<br/>  state.conversation.count = ++count<br/>  await context.sendActivity(`[${count}] You said: ${context.activity.text}`)<br/>})<br/>[samples/nodejs/quickstart/src/index.ts:34-41]"]
        
        SERVER["startServer(agentApp)<br/>[samples/nodejs/quickstart/src/index.ts:43]"]
    end

    NL_INIT --> IMPORT
    IMPORT --> STORAGE
    IMPORT --> DOWNLOADER
    STORAGE --> AGENTAPP
    DOWNLOADER --> AGENTAPP
    
    NL_WELCOME --> HANDLER1
    AGENTAPP --> HANDLER1
    
    NL_MSG --> HANDLER2
    AGENTAPP --> HANDLER2
    
    HANDLER1 --> SERVER
    HANDLER2 --> SERVER
```

**Purpose**: Bridges natural language operations in Node.js to specific code symbols in `src/index.ts`.

Sources: [samples/nodejs/quickstart/src/index.ts:1-43]()

### Node.js Implementation Details

The Node.js quickstart at [samples/nodejs/quickstart/src/index.ts:1-43]() demonstrates:

1. **Type Safety**: Custom `ConversationState` interface [samples/nodejs/quickstart/src/index.ts:10-12]() with type parameter `ApplicationTurnState` [samples/nodejs/quickstart/src/index.ts:13]()

2. **Storage Configuration**: `MemoryStorage` instance [samples/nodejs/quickstart/src/index.ts:19]() passed to `AgentApplication` constructor [samples/nodejs/quickstart/src/index.ts:23-26]()

3. **Welcome Handler**: `onConversationUpdate('membersAdded')` [samples/nodejs/quickstart/src/index.ts:29-31]() sends greeting when users join conversation

4. **Message Processing**: `onActivity(ActivityTypes.Message)` [samples/nodejs/quickstart/src/index.ts:34-41]() handler:
   - Accesses state: `state.conversation.count ?? 0` [samples/nodejs/quickstart/src/index.ts:36]()
   - Increments counter: `state.conversation.count = ++count` [samples/nodejs/quickstart/src/index.ts:37]()
   - Sends response: `context.sendActivity()` [samples/nodejs/quickstart/src/index.ts:40]()

5. **Server Initialization**: `startServer(agentApp)` [samples/nodejs/quickstart/src/index.ts:43]() from `@microsoft/agents-hosting-express` package

Sources: [samples/nodejs/quickstart/src/index.ts:1-43](), [samples/nodejs/quickstart/package.json:1-32]()

## .NET Quickstart Architecture

```mermaid
graph TB
    subgraph ".NET Project Structure"
        CSPROJ["QuickStart.csproj<br/>TargetFramework: net8.0"]
        PROGRAM["Program.cs<br/>Main entry point"]
        APPSETTINGS["appsettings.json<br/>Configuration"]
    end
    
    subgraph "NuGet Dependencies"
        HOSTING["Microsoft.Agents.Hosting.AspNetCore<br/>Version 1.8.*"]
        AUTH["Microsoft.Agents.Authentication.Msal<br/>Version 1.8.*"]
    end
    
    CSPROJ --> HOSTING
    CSPROJ --> AUTH
    
    subgraph "Program.cs Components"
        BUILDER["WebApplicationBuilder<br/>builder.Services.AddAgentApplication"]
        STORAGE_REG["IStorage Registration<br/>MemoryStorage or CosmosDB"]
        AUTH_CONFIG["Authentication Configuration<br/>MSAL settings"]
        
        APP["WebApplication<br/>app.UseAgentApplication"]
        HANDLERS["Event Handlers<br/>OnMessage, OnConversationUpdate"]
        RUN["app.Run()<br/>Start Kestrel server"]
    end
    
    PROGRAM --> BUILDER
    BUILDER --> STORAGE_REG
    BUILDER --> AUTH_CONFIG
    BUILDER --> APP
    APP --> HANDLERS
    APP --> RUN
    
    APPSETTINGS --> AUTH_CONFIG
```

**Purpose**: This diagram illustrates the .NET quickstart's dependency injection and configuration patterns using AspNetCore.

Sources: [samples/dotnet/quickstart/QuickStart.csproj:1-15]()

### .NET Implementation Details

The .NET quickstart at [samples/dotnet/quickstart/QuickStart.csproj:1-15]() demonstrates AspNetCore hosting patterns:

1. **Target Framework**: .NET 8.0 [samples/dotnet/quickstart/QuickStart.csproj:4]()

2. **Language Settings**: 
   - Latest C# version [samples/dotnet/quickstart/QuickStart.csproj:5]()
   - Disabled implicit usings [samples/dotnet/quickstart/QuickStart.csproj:6]()
   - Nullable reference types enabled [samples/dotnet/quickstart/QuickStart.csproj:7]()

3. **Core Packages**:
   - `Microsoft.Agents.Hosting.AspNetCore` [samples/dotnet/quickstart/QuickStart.csproj:12]() provides AspNetCore integration
   - `Microsoft.Agents.Authentication.Msal` [samples/dotnet/quickstart/QuickStart.csproj:11]() provides MSAL-based authentication

Sources: [samples/dotnet/quickstart/QuickStart.csproj:1-15]()

## Python Quickstart Architecture

```mermaid
graph TB
    subgraph "Natural Language Space: Python AIOHTTP Hosting"
        NL_PY_INIT["Load Env & Configure Connection Manager"]
        NL_PY_WELCOME["Handle Conversation Update membersAdded"]
        NL_PY_MSG["Process Message Activity & Error Handling"]
    end

    subgraph "Code Entity Space: samples/python/quickstart/src/agent.py"
        IMPORTS["from microsoft_agents.hosting.aiohttp import CloudAdapter<br/>from microsoft_agents.hosting.core import AgentApplication, TurnState, TurnContext, MemoryStorage, Authorization<br/>from microsoft_agents.authentication.msal import MsalConnectionManager"]
        
        CONFIG["agents_sdk_config = load_configuration_from_env(environ)<br/>[samples/python/quickstart/src/agent.py:23]"]
        
        INFRA["STORAGE = MemoryStorage()<br/>CONNECTION_MANAGER = MsalConnectionManager(**agents_sdk_config)<br/>ADAPTER = CloudAdapter(connection_manager=CONNECTION_MANAGER)<br/>AUTHORIZATION = Authorization(STORAGE, CONNECTION_MANAGER, **agents_sdk_config)<br/>[samples/python/quickstart/src/agent.py:25-28]"]
        
        AGENTAPP["AGENT_APP = AgentApplication[TurnState](storage=STORAGE, adapter=ADAPTER, authorization=AUTHORIZATION, **agents_sdk_config)<br/>[samples/python/quickstart/src/agent.py:31-33]"]
        
        DECOR1["@AGENT_APP.conversation_update('membersAdded')<br/>async def on_members_added(context: TurnContext, _state: TurnState):<br/>    await context.send_activity('Welcome...')<br/>[samples/python/quickstart/src/agent.py:36-42]"]
        
        DECOR2["@AGENT_APP.activity('message')<br/>async def on_message(context: TurnContext, _state: TurnState):<br/>    await context.send_activity(f'you said: {context.activity.text}')<br/>[samples/python/quickstart/src/agent.py:50-52]"]
        
        ERROR["@AGENT_APP.error<br/>async def on_error(context: TurnContext, error: Exception):<br/>    await context.send_activity('The bot encountered an error or bug.')<br/>[samples/python/quickstart/src/agent.py:55-64]"]
    end

    NL_PY_INIT --> IMPORTS
    IMPORTS --> CONFIG
    CONFIG --> INFRA
    INFRA --> AGENTAPP
    
    NL_PY_WELCOME --> DECOR1
    AGENTAPP --> DECOR1
    
    NL_PY_MSG --> DECOR2
    NL_PY_MSG --> ERROR
    AGENTAPP --> DECOR2
    AGENTAPP --> ERROR
```

**Purpose**: Bridges natural language concepts in Python to explicit classes, decorators, and functions in `src/agent.py`.

Sources: [samples/python/quickstart/src/agent.py:1-64]()

### Python Implementation Details

The Python quickstart at [samples/python/quickstart/src/agent.py:1-64]() demonstrates:

1. **Environment Loading**: Uses `load_dotenv()` and `load_configuration_from_env()` [samples/python/quickstart/src/agent.py:8-23]()
2. **Adapter & Auth Setup**: Configures `MemoryStorage`, `MsalConnectionManager`, `CloudAdapter`, and `Authorization` [samples/python/quickstart/src/agent.py:25-28]()
3. **Application Instance**: Instantiates `AgentApplication[TurnState]` [samples/python/quickstart/src/agent.py:31-33]()
4. **Decorators for Handlers**: 
   - `@AGENT_APP.conversation_update("membersAdded")` [samples/python/quickstart/src/agent.py:36-42]()
   - `@AGENT_APP.message(re.compile(r"^hello$"))` [samples/python/quickstart/src/agent.py:45-47]()
   - `@AGENT_APP.activity("message")` [samples/python/quickstart/src/agent.py:50-52]()
   - `@AGENT_APP.error` [samples/python/quickstart/src/agent.py:55-64]()

Sources: [samples/python/quickstart/src/agent.py:1-64]()

## Running Quickstart Samples

### Anonymous Mode (Local Development)

Anonymous mode runs the agent without authentication, suitable for local testing with the Teams App Test Tool.

#### Node.js Anonymous Mode

```bash
# Install dependencies
npm install

# Build TypeScript
npm run build

# Start in anonymous mode
npm run start:anon
```

The agent listens on `localhost:3978` with no `appId` configured. Expected output:
```
Server listening to port 3978 for appId  debug undefined
```

To run with the test tool in a single command:
```bash
npm test
```

This executes `npm-run-all -p -r start:anon test-tool` [samples/nodejs/quickstart/package.json:17](), which starts both the agent and the `agentsplayground` test tool [samples/nodejs/quickstart/package.json:16]() in parallel.

Sources: [samples/nodejs/quickstart/README.md:26-62](), [samples/nodejs/quickstart/package.json:9-18]()

### Authenticated Mode (Azure Bot Service)

Authenticated mode requires Azure Bot Service registration and MSAL configuration for production deployments.

#### Configuration Steps

1. **Create Azure Bot**: Follow [Azure Bot Service setup](https://learn.microsoft.com/en-us/microsoft-365/agents-sdk/azure-bot-create-single-secret) to obtain:
   - Application ID (Client ID)
   - Tenant ID
   - Client Secret

2. **Configure Environment Variables**:
   Node.js uses [samples/nodejs/quickstart/env.TEMPLATE](). Rename `env.TEMPLATE` to `.env` and configure `connections__serviceConnection__settings__clientId`, `clientSecret`, and `tenantId` [samples/nodejs/quickstart/README.md:75-79]().

3. **Configure Dev Tunnel**:
   ```bash
   devtunnel host -p 3978 --allow-anonymous
   ```
   Note the tunnel URL displayed after `Connect via browser:` [samples/nodejs/quickstart/README.md:81-87]().

4. **Update Azure Bot Endpoint**:
   Set **Messaging endpoint** in Azure portal to `{tunnel-url}/api/messages` [samples/nodejs/quickstart/README.md:90]().

5. **Start Agent**:
   ```bash
   npm start
   ```
   This runs `node --env-file .env ./dist/index.js` [samples/nodejs/quickstart/package.json:15]().

6. **Test in WebChat**: Access **Test in WebChat** from Azure portal [samples/nodejs/quickstart/README.md:94]().

Sources: [samples/nodejs/quickstart/README.md:69-95](), [samples/nodejs/quickstart/package.json:15]()

## Testing and Interaction

### Teams App Test Tool

The Teams App Test Tool (`@microsoft/m365agentsplayground`) provides a browser-based interface for testing agents in anonymous mode.

**Launch test tool**:
```bash
npm run test-tool
```

This executes the `agentsplayground` CLI [samples/nodejs/quickstart/package.json:16](), which opens a web browser with the test interface connected to `localhost:3978`.

**Important**: The test tool supports anonymous mode without `clientId` [samples/nodejs/quickstart/README.md:47-48](), or with client secret auth when passed parameters [samples/nodejs/quickstart/README.md:49]().

**Expected Behavior**:
1. Tool displays Teams-like chat interface
2. Agent sends welcome message: `Hello and Welcome!` [samples/nodejs/quickstart/README.md:67]()
3. User sends message
4. Agent responds with: `[1] You said: <message text>`
5. Counter increments with each message

Sources: [samples/nodejs/quickstart/README.md:43-68](), [samples/nodejs/quickstart/package.json:16]()

### Azure Bot Service WebChat

For authenticated testing, use Azure Bot Service's WebChat:

1. Complete authenticated mode configuration
2. Navigate to Azure portal > Bot resource > **Test in WebChat**
3. Send messages through the WebChat interface

Sources: [samples/nodejs/quickstart/README.md:69-95]()

## Sample Comparison

The following table compares implementation details across language samples:

| Aspect | Node.js | .NET | Python |
|--------|---------|------|--------|
| **Primary Package** | `@microsoft/agents-hosting-express` | `Microsoft.Agents.Hosting.AspNetCore` | `microsoft-agents.hosting.aiohttp` |
| **Runtime** | Node.js >=22 [samples/nodejs/quickstart/package.json:30]() | .NET 8.0 [samples/dotnet/quickstart/QuickStart.csproj:4]() | Python 3.8+ |
| **Server Framework** | Express.js | AspNetCore Kestrel | aiohttp |
| **Config File** | `.env` (renamed from `env.TEMPLATE`) | `appsettings.json` | `.env` |
| **Build Command** | `npm run build` (TypeScript) | `dotnet build` | N/A (interpreted) |
| **Anonymous Run** | `npm run start:anon` | `dotnet run` | `python src/agent.py` |
| **Authenticated Run** | `npm start` (loads `.env`) | `dotnet run` | `python src/agent.py` |
| **Test Tool** | `agentsplayground` via `npm run test-tool` | Agents Playground | Agents Playground |
| **State Type Safety** | TypeScript interfaces | C# classes | Python type hints |
| **Storage Default** | `MemoryStorage` | `MemoryStorage` | `MemoryStorage` [samples/python/quickstart/src/agent.py:25]() |

Sources: [samples/nodejs/quickstart/package.json:1-32](), [samples/dotnet/quickstart/QuickStart.csproj:1-15](), [samples/python/quickstart/src/agent.py:1-64](), [samples/nodejs/quickstart/README.md:1-104]()

## Next Steps

After running a quickstart sample, developers can explore:

- **AI Integration**: Add LLM capabilities using samples in [AI-Powered Agent Samples](#6.2)
- **Rich UI**: Implement Adaptive Cards and interactive elements via [Cards and Rich UI Samples](#6.3)
- **Streaming**: Enable real-time responses through [Streaming and Real-time Samples](#6.4)
- **Authentication**: Implement user OAuth flows using [Authentication Samples](#6.5)
- **Multi-turn Dialogs**: Build complex conversation flows documented in [Managing State](#2.3) and [Multi-turn Dialogs](#2.6)
- **Production Deployment**: Configure persistent storage and deploy to Azure using [Deployment and Hosting](#4)

Sources: [samples/nodejs/quickstart/README.md:102-104]()

---

# Page: AI-Powered Agent Samples

# AI-Powered Agent Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj](samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj)
- [samples/dotnet/copilot-sdk/CopilotSdk.csproj](samples/dotnet/copilot-sdk/CopilotSdk.csproj)
- [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj](samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj)
- [samples/dotnet/otel/Otel.csproj](samples/dotnet/otel/Otel.csproj)
- [samples/dotnet/retrieval-agent/RetrievalAgent.csproj](samples/dotnet/retrieval-agent/RetrievalAgent.csproj)
- [samples/dotnet/retrieval-agent/appsettings.json](samples/dotnet/retrieval-agent/appsettings.json)
- [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj](samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj)
- [samples/nodejs/auto-signin/package-lock.json](samples/nodejs/auto-signin/package-lock.json)
- [samples/nodejs/auto-signin/package.json](samples/nodejs/auto-signin/package.json)
- [samples/nodejs/azure-ai-streaming/package-lock.json](samples/nodejs/azure-ai-streaming/package-lock.json)
- [samples/nodejs/azure-ai-streaming/package.json](samples/nodejs/azure-ai-streaming/package.json)
- [samples/nodejs/copilotstudio-client/package-lock.json](samples/nodejs/copilotstudio-client/package-lock.json)
- [samples/python/agent-framework/pyproject.toml](samples/python/agent-framework/pyproject.toml)
- [samples/python/agent-framework/requirements.txt](samples/python/agent-framework/requirements.txt)
- [samples/python/agent-framework/src/__init__.py](samples/python/agent-framework/src/__init__.py)
- [samples/python/agent-framework/src/main.py](samples/python/agent-framework/src/main.py)
- [samples/python/agent-framework/src/start_server.py](samples/python/agent-framework/src/start_server.py)
- [samples/python/agent-framework/src/tools/__init__.py](samples/python/agent-framework/src/tools/__init__.py)
- [samples/python/agent-framework/src/tools/date_time.py](samples/python/agent-framework/src/tools/date_time.py)

</details>



This page covers advanced agent samples that integrate artificial intelligence services and frameworks to create sophisticated conversational experiences. These samples demonstrate how to build agents that leverage large language models (LLMs), AI frameworks like Semantic Kernel, Agent Framework, LangChain, GitHub Copilot SDK, and advanced features such as streaming responses and multi-turn conversations.

For basic agent functionality without AI integration, see [Quickstart Samples](#6.1). For authentication patterns used with AI-powered agents, see [Authentication Samples](#6.5). For streaming capabilities without AI focus, see [Streaming and Real-time Samples](#6.4).

## Sample Categories by AI Integration

The AI-powered samples are organized by the AI frameworks and capabilities they demonstrate:

| Category | Languages | Key Features | Sample Names / Projects |
|----------|-----------|--------------|-------------------------|
| LangChain Integration | Node.js | Multi-turn conversations, JSON output | `langchain-multiturn` [samples/nodejs/langchain-multiturn/README.md:1-75]() |
| Semantic Kernel Integration | .NET, Python | Plugin architecture, function calling | `semantic-kernel-multiturn` [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj:1-29]() |  
| Agent Framework Integration | .NET, Python | Microsoft.Agents.AI abstraction, OpenAI, Weather tool | `AgentFrameworkWeather.csproj` [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:1-46]() |
| Copilot SDK & Copilot Studio | .NET, Node.js | GitHub Copilot SDK, Copilot Studio client | `CopilotSdk.csproj` [samples/dotnet/copilot-sdk/CopilotSdk.csproj:1-15](), `CopilotStudioClient.csproj` [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj:1-15]() |
| Streaming AI Responses | Node.js | Real-time content generation, feedback loops | `azure-ai-streaming` [samples/nodejs/azure-ai-streaming/package.json:1-26]() |

Sources: [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:1-46](), [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj:1-29](), [samples/nodejs/azure-ai-streaming/package.json:1-26]()

## AI-Powered Agent Architecture (Code Entity Space)

```mermaid
graph TB
    subgraph "Agent Application Layer"
        AgentApp["AgentApplication<TurnState>"]
        TurnContext["TurnContext"]
        StreamingResponse["StreamingResponse"]
    end
    
    subgraph "AI Framework Layer"
        AgentFramework["Microsoft.Agents.AI<br/>ChatCompletionAgent"]
        SemanticKernel["Semantic Kernel<br/>Microsoft.SemanticKernel.Agents.Core"]
        CopilotSDK["GitHub.Copilot.SDK<br/>CopilotClient"]
        LangChain["LangChain<br/>ChatCompletionAgent"]
    end
    
    subgraph "AI Service Layer"
        AzureOpenAI["Azure.AI.OpenAI<br/>AzureChatCompletion"]
        OpenAI["Microsoft.Extensions.AI.OpenAI<br/>IChatClient"]
    end
    
    subgraph "Plugins & Tools"
        WeatherPlugin["WeatherForecastPlugin<br/>GetForecastForDate"]
        DateTimePlugin["DateTimePlugin<br/>Today, Now"]
        AdaptiveCardPlugin["AdaptiveCardPlugin<br/>GetAdaptiveCardForData"]
    end
    
    AgentApp --> TurnContext
    TurnContext --> StreamingResponse
    
    AgentApp --> AgentFramework
    AgentApp --> SemanticKernel
    AgentApp --> CopilotSDK
    AgentApp --> LangChain
    
    AgentFramework --> AzureOpenAI
    SemanticKernel --> OpenAI
    
    SemanticKernel --> WeatherPlugin
    SemanticKernel --> DateTimePlugin
    SemanticKernel --> AdaptiveCardPlugin
```

Sources: [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:1-46](), [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj:1-29](), [samples/dotnet/copilot-sdk/CopilotSdk.csproj:1-15](), [samples/nodejs/azure-ai-streaming/src/agent.ts:1-70]()

## Semantic Kernel Integration Pattern

Both Python and .NET implementations use Semantic Kernel's plugin architecture and agent abstractions for extensible AI functionality:

```mermaid
graph TB
    subgraph "Semantic Kernel Entity Flow"
        MyAgent["MyAgent / WeatherForecastAgent<br/>ChatCompletionAgent"]
        Kernel["Kernel<br/>Plugin Registry"]
        ChatHistory["ChatHistory<br/>State Container"]
    end
    
    subgraph "Plugins"
        DateTimePlugin["DateTimePlugin<br/>Today() / Now()"]
        WeatherPlugin["WeatherForecastPlugin<br/>GetForecastForDate()"]
        CardPlugin["AdaptiveCardPlugin<br/>GetAdaptiveCardForData()"]
    end
    
    subgraph "Execution & Config"
        AutoInvoke["FunctionChoiceBehavior.Auto()"]
        JSONFormat["ResponseFormat: json_object"]
    end
    
    MyAgent --> Kernel
    Kernel --> DateTimePlugin
    Kernel --> WeatherPlugin  
    Kernel --> CardPlugin
    
    MyAgent --> ChatHistory
    MyAgent --> AutoInvoke
    MyAgent --> JSONFormat
```

### Plugin Implementation Examples

**.NET Implementation**:
- `WeatherForecastPlugin.GetForecastForDate()` [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs:21-35]()
- `DateTimePlugin.Today()` and `DateTimePlugin.Now()` [samples/dotnet/semantic-kernel-multiturn/Plugins/DateTimePlugin.cs:22-23]()
- `AdaptiveCardPlugin.GetAdaptiveCardForData()` [samples/dotnet/semantic-kernel-multiturn/Plugins/AdaptiveCardPlugin.cs:18-32]()

Sources: [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj:1-29](), [samples/dotnet/semantic-kernel-multiturn/Plugins/WeatherForecastPlugin.cs:1-35]()

## Agent Framework & Microsoft.Extensions.AI Integration

The `AgentFrameworkWeather` sample and corresponding Python packages demonstrate integration with `Microsoft.Agents.AI` and `Microsoft.Extensions.AI`:

```mermaid
graph TB
    subgraph "Agent Framework Pipeline"
        AgentApp["AgentApplication"]
        AIClient["IChatClient<br/>Microsoft.Extensions.AI.OpenAI"]
        WeatherClient["OpenWeatherMapSharp<br/>Weather Data Provider"]
    end
    
    subgraph "Configuration & Hosting"
        AspNetCore["Microsoft.Agents.Hosting.AspNetCore"]
        MsalAuth["Microsoft.Agents.Authentication.Msal"]
        OpenTelemetry["OpenTelemetry.Extensions.Hosting"]
    end
    
    AgentApp --> AIClient
    AIClient --> WeatherClient
    AgentApp --> AspNetCore
    AspNetCore --> MsalAuth
    AspNetCore --> OpenTelemetry
```

### Package Dependencies
- `Microsoft.Agents.AI` Version `1.23.0` [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:23-23]()
- `Microsoft.Extensions.AI.OpenAI` Version `10.10.1` [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:24-25]()
- `OpenWeatherMapSharp` Version `4.2.0` [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:43-43]()

Sources: [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:1-46]()

## Copilot SDK and Copilot Studio Client Integration

The repository features dedicated samples for GitHub Copilot SDK (`GitHub.Copilot.SDK`) and Copilot Studio client libraries (`Microsoft.Agents.CopilotStudio.Client`):

```mermaid
graph TB
    subgraph "Copilot Integration Types"
        CopilotSdkProj["CopilotSdk.csproj<br/>GitHub.Copilot.SDK"]
        CopilotStudioProj["CopilotStudioClient.csproj<br/>Microsoft.Agents.CopilotStudio.Client"]
        NodeClient["copilotstudio-client package<br/>eventsource-client, rxjs"]
    end
    
    subgraph "Hosting & Auth"
        WorkerSdk["Microsoft.NET.Sdk.Worker"]
        MsalExt["Microsoft.Identity.Client.Extensions.Msal"]
        AspNetCoreHosting["Microsoft.Agents.Hosting.AspNetCore"]
    end
    
    CopilotSdkProj --> AspNetCoreHosting
    CopilotStudioProj --> WorkerSdk
    WorkerSdk --> MsalExt
    NodeClient --> CopilotStudioProj
```

Sources: [samples/dotnet/copilot-sdk/CopilotSdk.csproj:1-15](), [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj:1-15](), [samples/nodejs/copilotstudio-client/package-lock.json:59-73]()

## Streaming AI Response Pattern

The Azure AI streaming sample (`azure-ai-streaming`) demonstrates real-time content generation with `@ai-sdk/azure` and streaming control flow:

```mermaid
graph TB
    subgraph "Streaming Execution Flow"
        AgentApp["AgentApplication<TurnState>"]
        StreamContext["StreamingResponse<br/>setFeedbackLoop(true)<br/>setGeneratedByAILabel(true)"]
        AIModel["@ai-sdk/azure<br/>streamText() function"]
        FullStream["for await (const part of fullStream)"]
    end
    
    subgraph "Chunk Handling"
        InformativeUpdate["queueInformativeUpdate()"]
        TextDelta["text-delta events<br/>queueTextChunk()"]
        EndStream["endStream()"]
    end
    
    AgentApp --> StreamContext
    StreamContext --> AIModel
    AIModel --> FullStream
    FullStream --> InformativeUpdate
    FullStream --> TextDelta
    TextDelta --> EndStream
```

### Streaming Implementation Details
- Enables user feedback collection using `context.streamingResponse.setFeedbackLoop(true)` [samples/nodejs/azure-ai-streaming/src/agent.ts:26-26]()
- Sets AI-generated content labels with `setGeneratedByAILabel(true)` [samples/nodejs/azure-ai-streaming/src/agent.ts:27-27]()

Sources: [samples/nodejs/azure-ai-streaming/package.json:1-26](), [samples/nodejs/azure-ai-streaming/src/agent.ts:1-70]()

## Configuration Patterns for AI Services

All AI-powered samples follow consistent configuration patterns across .NET, Node.js, and Python:

```mermaid
graph TB
    subgraph "Configuration Parameters"
        AzureOpenAIConfig["AZURE_OPENAI_API_INSTANCE_NAME<br/>AZURE_OPENAI_API_DEPLOYMENT_NAME<br/>AZURE_OPENAI_API_KEY"]
        OpenAIConfig["OPENAI_MODEL<br/>OPENAI_API_KEY"]
    end
    
    subgraph "Service Providers"
        DotNet["Program.cs<br/>AddAzureOpenAIChatCompletion"]
        NodeJS["agent.ts<br/>@ai-sdk/azure provider"]
        Python["app.py<br/>AzureChatCompletion + DefaultAzureCredential"]
    end
    
    AzureOpenAIConfig --> DotNet
    AzureOpenAIConfig --> NodeJS
    AzureOpenAIConfig --> Python
    OpenAIConfig --> DotNet
```

Sources: [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj:1-29](), [samples/nodejs/azure-ai-streaming/package.json:1-26](), [samples/python/agent-framework/requirements.txt:1-9]()

---

# Page: Cards and Rich UI Samples

# Cards and Rich UI Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/cards/appManifest/manifest.json](samples/dotnet/cards/appManifest/manifest.json)
- [samples/nodejs/cards/package-lock.json](samples/nodejs/cards/package-lock.json)
- [samples/nodejs/cards/package.json](samples/nodejs/cards/package.json)
- [samples/python/auto-signin/src/cards.py](samples/python/auto-signin/src/cards.py)
- [samples/python/auto-signin/src/start_server.py](samples/python/auto-signin/src/start_server.py)
- [samples/python/cards/env.TEMPLATE](samples/python/cards/env.TEMPLATE)
- [samples/python/cards/src/agent.py](samples/python/cards/src/agent.py)
- [samples/python/cards/src/card_messages.py](samples/python/cards/src/card_messages.py)
- [samples/python/cards/src/start_server.py](samples/python/cards/src/start_server.py)
- [samples/python/copilotstudio-skill/src/agent.py](samples/python/copilotstudio-skill/src/agent.py)

</details>



## Purpose and Scope

This document details the architecture and implementation patterns for rich UI elements, including Adaptive Cards, Hero Cards, Animation Cards, Audio Cards, Receipt Cards, Thumbnail Cards, and Video Cards within Microsoft 365 Agents. It focuses on multi-language implementations found in the codebase, specifically examining the Python cards sample (`samples/python/cards/`), Node.js package configurations (`samples/nodejs/cards/`), and application manifests (`samples/dotnet/cards/appManifest/manifest.json`).

For general messaging and quickstart patterns, see [Quickstart Samples](#6.1). For AI integration patterns utilizing cards, see [AI-Powered Agent Samples](#6.2).

## Cards Sample Overview

The cards samples demonstrate how agents can send structured, interactive payloads back to clients across channels like Microsoft Teams, M365 Copilot, and WebChat. In the Python implementation, the agent lifecycle is initialized using `AgentApplication`, `MemoryStorage`, `MsalConnectionManager`, and `CloudAdapter` [samples/python/cards/src/agent.py:33-41]().

The server entry point binds an HTTP POST route at `/api/messages` using an aiohttp application wrapper with JWT authorization middleware [samples/python/cards/src/start_server.py:26-30]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCommand["User sends command e.g. '1', '4', or 'display card options'"]
    end

    subgraph "Code Entity Space"
        AgentApp["AgentApplication<br/>samples/python/cards/src/agent.py:39"]
        OnMessage["on_message()<br/>samples/python/cards/src/agent.py:52"]
        CardMsg["CardMessages<br/>samples/python/cards/src/card_messages.py:23"]
        CardFac["CardFactory<br/>samples/python/cards/src/card_messages.py:36"]
    end

    UserCommand --> AgentApp
    AgentApp --> OnMessage
    OnMessage --> CardMsg
    CardMsg --> CardFac
```

**Sources:** [samples/python/cards/src/agent.py:33-76](), [samples/python/cards/src/card_messages.py:23-48](), [samples/python/cards/src/start_server.py:26-30]()

## Card Types and SDK Integration

The `CardFactory` class provides static builder methods across languages for constructing rich attachments. The Python `CardMessages` class maps incoming text commands to specific card generation methods:

- **Adaptive Card**: Loaded from a JSON resource file [samples/python/cards/src/agent.py:28-31]() and rendered via `CardFactory.adaptive_card()` [samples/python/cards/src/card_messages.py:46-48]().
- **Hero Card**: Constructed using `HeroCard` with action buttons (`ActionTypes.im_back` or `ActionTypes.open_url`) [samples/python/cards/src/card_messages.py:27-42]() [samples/python/cards/src/card_messages.py:98-116]().
- **Animation Card & Audio Card**: Created using `AnimationCard` and `AudioCard` wrappers referencing media URLs and subtitle metadata [samples/python/cards/src/card_messages.py:51-95]().
- **Receipt Card**: Assembled with `ReceiptCard`, `Fact`, and `ReceiptItem` items detailing orders, taxes, and prices [samples/python/cards/src/card_messages.py:118-156]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        InputText["User types '1' or '4'"]
    end

    subgraph "Code Entity Space"
        MsgHandler["on_message()<br/>samples/python/cards/src/agent.py:52"]
        CardMessages["CardMessages.send_hero_card()<br/>samples/python/cards/src/card_messages.py:98"]
        CardFactory["CardFactory.hero_card()<br/>samples/python/cards/src/card_messages.py:99"]
        TurnContext["TurnContext.send_activity()<br/>samples/python/cards/src/card_messages.py:116"]
    end

    InputText --> MsgHandler
    MsgHandler --> CardMessages
    CardMessages --> CardFactory
    CardFactory --> TurnContext
```

**Sources:** [samples/python/cards/src/agent.py:51-76](), [samples/python/cards/src/card_messages.py:23-160]()

## Application Manifest and Teams Integration

Rich card experiences deployed to Microsoft Teams or Copilot require an app manifest conforming to the Microsoft Teams schema [samples/dotnet/cards/appManifest/manifest.json:1-3](). The manifest defines bot configurations, scopes, valid domains, and custom engine agents for Copilot integration:

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/teams/v1.22/MicrosoftTeams.schema.json",
  "manifestVersion": "1.22",
  "version": "1.0.0",
  "id": "${{AAD_APP_CLIENT_ID}}",
  "bots": [
    {
      "botId": "${{AAD_APP_CLIENT_ID}}",
      "scopes": ["personal"]
    }
  ],
  "copilotAgents": {
    "customEngineAgents": [
      {
        "id": "${{AAD_APP_CLIENT_ID}}",
        "type": "bot"
      }
    ]
  }
}
```

**Sources:** [samples/dotnet/cards/appManifest/manifest.json:1-32]()

## Node.js Cards Package Configuration

The Node.js cards sample (`samples/nodejs/cards/`) relies on `@microsoft/agents-hosting`, `@microsoft/agents-hosting-express`, and `express` [samples/nodejs/cards/package.json:17-21](). Local development leverages `@microsoft/m365agentsplayground` via script runners (`npm run test`) [samples/nodejs/cards/package.json:14-15]().

**Sources:** [samples/nodejs/cards/package.json:1-31](), [samples/nodejs/cards/package-lock.json:1-20]()

## Environment Configuration

Card samples require environment variables defining connection credentials for Azure Bot Service integration, which are loaded through configuration parsers or dotenv files [samples/python/cards/env.TEMPLATE:1-4]():

```env
CONNECTIONS__SERVICE_CONNECTION__SETTINGS__CLIENTID=
CONNECTIONS__SERVICE_CONNECTION__SETTINGS__CLIENTSECRET=
CONNECTIONS__SERVICE_CONNECTION__SETTINGS__TENANTID=
```

**Sources:** [samples/python/cards/env.TEMPLATE:1-4]()

---

# Page: Streaming and Real-time Samples

# Streaming and Real-time Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/azure-ai-streaming/AzureAIStreaming.csproj](samples/dotnet/azure-ai-streaming/AzureAIStreaming.csproj)
- [samples/dotnet/azure-ai-streaming/Program.cs](samples/dotnet/azure-ai-streaming/Program.cs)
- [samples/dotnet/azure-ai-streaming/Properties/launchSettings.json](samples/dotnet/azure-ai-streaming/Properties/launchSettings.json)
- [samples/dotnet/azure-ai-streaming/README.md](samples/dotnet/azure-ai-streaming/README.md)
- [samples/dotnet/azure-ai-streaming/StreamingAgent.cs](samples/dotnet/azure-ai-streaming/StreamingAgent.cs)
- [samples/nodejs/auto-signin/package-lock.json](samples/nodejs/auto-signin/package-lock.json)
- [samples/nodejs/auto-signin/package.json](samples/nodejs/auto-signin/package.json)
- [samples/nodejs/azure-ai-streaming/README.md](samples/nodejs/azure-ai-streaming/README.md)
- [samples/nodejs/azure-ai-streaming/env.TEMPLATE](samples/nodejs/azure-ai-streaming/env.TEMPLATE)
- [samples/nodejs/azure-ai-streaming/package-lock.json](samples/nodejs/azure-ai-streaming/package-lock.json)
- [samples/nodejs/azure-ai-streaming/package.json](samples/nodejs/azure-ai-streaming/package.json)
- [samples/nodejs/azure-ai-streaming/src/index.ts](samples/nodejs/azure-ai-streaming/src/index.ts)
- [samples/nodejs/copilotstudio-client/package-lock.json](samples/nodejs/copilotstudio-client/package-lock.json)
- [samples/python/README.md](samples/python/README.md)
- [samples/python/azure-ai-streaming/README.md](samples/python/azure-ai-streaming/README.md)
- [samples/python/azure-ai-streaming/env.TEMPLATE](samples/python/azure-ai-streaming/env.TEMPLATE)
- [samples/python/azure-ai-streaming/requirements.txt](samples/python/azure-ai-streaming/requirements.txt)
- [samples/python/azure-ai-streaming/src/agent.py](samples/python/azure-ai-streaming/src/agent.py)
- [samples/python/azure-ai-streaming/src/main.py](samples/python/azure-ai-streaming/src/main.py)
- [samples/python/azure-ai-streaming/src/start_server.py](samples/python/azure-ai-streaming/src/start_server.py)

</details>



This document covers the streaming and real-time capabilities within the Microsoft 365 Agents SDK, focusing on progressive content delivery and live response streaming from AI services. The samples demonstrate how to implement streaming responses that provide immediate feedback to users while content is being generated across Node.js, .NET, and Python.

For information about basic agent message handling, see [Quickstart Samples](#6.1). For AI integration patterns without streaming, see [AI-Powered Agent Samples](#6.2).

Sources: [samples/dotnet/azure-ai-streaming/README.md:1-60](), [samples/nodejs/azure-ai-streaming/README.md:1-40](), [samples/python/azure-ai-streaming/README.md:1-40]()

## Overview

Streaming samples showcase real-time content delivery patterns where agents can send partial responses to users as content becomes available, rather than waiting for complete responses. This is particularly valuable for AI-powered agents that generate lengthy responses or perform time-consuming operations.

The SDK supports streaming through progressive message updates using `context.streaming_response` (Python/Node.js) or equivalent streaming contexts, allowing agents to:
- Stream AI-generated content as it's produced
- Provide real-time status updates via informative updates
- Set AI-generated labels, feedback loops, and sensitivity labels
- Deliver chunked responses for better user experience

Sources: [samples/nodejs/azure-ai-streaming/src/index.ts:63-102](), [samples/python/azure-ai-streaming/src/agent.py:107-145]()

## Streaming Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WebChat["WebChat Client"]
        Playground["Agents Playground"]
    end
    
    subgraph "Agent Application"
        AgentApp["AgentApplication"]
        StreamingResponse["TurnContext.streamingResponse"]
        MessageRouter["agent.onActivity / AGENT_APP.activity"]
    end
    
    subgraph "AI Services"
        AzureOpenAI["Azure OpenAI / AI SDK"]
        OpenAIClient["AsyncOpenAI / streamText"]
    end
    
    subgraph "Hosting and Protocol"
        HostingExpress["@microsoft/agents-hosting-express"]
        CloudAdapter["CloudAdapter"]
        ActivityProtocol["Activity Protocol"]
    end
    
    WebChat --> HostingExpress
    Playground --> HostingExpress
    HostingExpress --> CloudAdapter
    CloudAdapter --> AgentApp
    AgentApp --> MessageRouter
    MessageRouter --> StreamingResponse
    StreamingResponse --> OpenAIClient
    OpenAIClient --> AzureOpenAI
    AzureOpenAI --> StreamingResponse
    StreamingResponse --> ActivityProtocol
```

Sources: [samples/nodejs/azure-ai-streaming/src/index.ts:63-102](), [samples/python/azure-ai-streaming/src/agent.py:107-145]()

## Language-Specific Streaming Implementations

### Node.js Streaming Pattern

```mermaid
graph LR
    subgraph "Code Entity Space: Node.js"
        IndexTs["samples/nodejs/azure-ai-streaming/src/index.ts"]
        AgentApp["AgentApplication<TurnState>"]
        StreamText["streamText()"]
        QueueChunk["context.streamingResponse.queueTextChunk()"]
    end
    
    subgraph "Natural Language Space"
        UserMessage["User Prompt"]
        AIPoem["Poem Generation about Apollo"]
    end
    
    UserMessage --> IndexTs
    IndexTs --> AgentApp
    AgentApp --> StreamText
    StreamText --> AIPoem
    AIPoem --> QueueChunk
```

The Node.js implementation leverages `@ai-sdk/azure` and the `ai` package `streamText` utility to process text deltas and queue them via `context.streaming_response` [samples/nodejs/azure-ai-streaming/src/index.ts:75-91]().

Sources: [samples/nodejs/azure-ai-streaming/src/index.ts:29-102](), [samples/nodejs/azure-ai-streaming/package.json:8-12]()

### Python Streaming Pattern

```mermaid
graph LR
    subgraph "Code Entity Space: Python"
        AgentPy["samples/python/azure-ai-streaming/src/agent.py"]
        AgentApp["AGENT_APP = AgentApplication"]
        AsyncClient["AsyncOpenAI.responses.create()"]
        QueueChunkPy["context.streaming_response.queue_text_chunk()"]
    end
    
    subgraph "Natural Language Space"
        UserMsgPy["User Activity Message"]
        StreamGen["Streaming Response Generator"]
    end
    
    UserMsgPy --> AgentPy
    AgentPy --> AgentApp
    AgentApp --> AsyncClient
    AsyncClient --> StreamGen
    StreamGen --> QueueChunkPy
```

The Python implementation utilizes `openai.AsyncOpenAI` with `stream=True` to iterate over response delta events and push chunks through `context.streaming_response.queue_text_chunk()` [samples/python/azure-ai-streaming/src/agent.py:123-136]().

Sources: [samples/python/azure-ai-streaming/src/agent.py:48-145](), [samples/python/azure-ai-streaming/README.md:1-30]()

### .NET Streaming Pattern

The .NET implementation uses ASP.NET Core hosting along with `StreamingAgent.cs` to manage streaming response chunks and activity updates back to the client [samples/dotnet/azure-ai-streaming/README.md:1-40]().

Sources: [samples/dotnet/azure-ai-streaming/README.md:1-40]()

## Development Patterns

### Local Development Setup

```mermaid
graph TB
    subgraph "Local Development"
        DevTunnel["devtunnel host -p 3978"]
        AgentApp["Agent Application (:3978)"]
        Playground["agentsplayground CLI"]
    end
    
    subgraph "Configuration Options"
        EnvTemplate["env.TEMPLATE / .env"]
        AppSettings["appsettings.json"]
    end
    
    DevTunnel --> AgentApp
    Playground --> AgentApp
    EnvTemplate --> AgentApp
    AppSettings --> AgentApp
```

Sources: [samples/nodejs/azure-ai-streaming/README.md:25-54](), [samples/dotnet/azure-ai-streaming/README.md:35-58]()

### Configuration Requirements

| Component | Node.js | Python | .NET |
|-----------|---------|--------|------|
| **AI Service Config** | `.env` (`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT_NAME`) | `.env` (via `load_dotenv()`) | `appsettings.json` or Environment Variables |
| **Hosting** | `@microsoft/agents-hosting-express` | `microsoft_agents.hosting.aiohttp` | ASP.NET Core (`Microsoft.AspNetCore`) |
| **Test Tool** | `agentsplayground` | `agentsplayground` | Agents Playground / Web Chat |

Sources: [samples/nodejs/azure-ai-streaming/README.md:13-19](), [samples/python/azure-ai-streaming/README.md:13-21](), [samples/dotnet/azure-ai-streaming/README.md:13-31]()

## Testing and Deployment

### Playground Integration

The streaming samples integrate with the Microsoft 365 Agents Playground for local testing and real-time validation of streaming chunks, informative updates, feedback loops, and AI labels.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Client as Agents Playground / WebChat
    participant Agent as AgentApplication
    participant AI as Azure OpenAI / AsyncOpenAI
    
    Dev->>Client: Send Message ("Write a poem...")
    Client->>Agent: HTTP POST /api/messages
    Agent->>Agent: queue_informative_update() / queueInformativeUpdate()
    Agent->>AI: Request Streaming Response (stream=True)
    AI-->>Agent: response.output_text.delta / text-delta
    Agent-->>Client: Stream Chunk
    AI-->>Agent: Stream Complete
    Agent-->>Client: endStream()
```

Sources: [samples/nodejs/azure-ai-streaming/src/index.ts:72-101](), [samples/python/azure-ai-streaming/src/agent.py:118-145]()

### Production Deployment

Streaming samples can be deployed to Azure App Service, container apps, or Azure Bot Service channels. Proper configuration of environment variables and connection strings ensures secure communication and low-latency chunk delivery in production environments.

Sources: [samples/dotnet/azure-ai-streaming/README.md:45-68](), [samples/nodejs/azure-ai-streaming/README.md:40-52]()

---

# Page: Authentication Samples

# Authentication Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/auto-signin/appsettings.json](samples/dotnet/auto-signin/appsettings.json)
- [samples/dotnet/azure-ai-streaming/appsettings.json](samples/dotnet/azure-ai-streaming/appsettings.json)
- [samples/dotnet/copilotstudio-skill/appsettings.json](samples/dotnet/copilotstudio-skill/appsettings.json)
- [samples/dotnet/obo-authorization/appsettings.json](samples/dotnet/obo-authorization/appsettings.json)
- [samples/dotnet/quickstart/appsettings.json](samples/dotnet/quickstart/appsettings.json)
- [samples/nodejs/auto-signin/README.md](samples/nodejs/auto-signin/README.md)
- [samples/nodejs/auto-signin/env.TEMPLATE](samples/nodejs/auto-signin/env.TEMPLATE)
- [samples/nodejs/auto-signin/src/index.ts](samples/nodejs/auto-signin/src/index.ts)
- [samples/nodejs/auto-signin/src/userGraphClient.ts](samples/nodejs/auto-signin/src/userGraphClient.ts)
- [samples/nodejs/auto-signin/tsconfig.json](samples/nodejs/auto-signin/tsconfig.json)
- [samples/nodejs/azure-ai-streaming/tsconfig.json](samples/nodejs/azure-ai-streaming/tsconfig.json)
- [samples/nodejs/cards/README.md](samples/nodejs/cards/README.md)
- [samples/nodejs/copilotstudio-skill/README.md](samples/nodejs/copilotstudio-skill/README.md)
- [samples/nodejs/multi-turn-prompt/README.md](samples/nodejs/multi-turn-prompt/README.md)
- [samples/nodejs/obo-authorization/README.md](samples/nodejs/obo-authorization/README.md)
- [samples/python/auto-signin/src/agent.py](samples/python/auto-signin/src/agent.py)
- [samples/python/obo-authorization/env.TEMPLATE](samples/python/obo-authorization/env.TEMPLATE)
- [samples/python/obo-authorization/requirements.txt](samples/python/obo-authorization/requirements.txt)
- [samples/python/obo-authorization/src/agent.py](samples/python/obo-authorization/src/agent.py)
- [samples/python/obo-authorization/src/main.py](samples/python/obo-authorization/src/main.py)
- [samples/python/obo-authorization/src/start_server.py](samples/python/obo-authorization/src/start_server.py)

</details>



## Purpose and Scope

This page documents the authentication sample applications that demonstrate various user authentication and authorization patterns in the Microsoft 365 Agents SDK [samples/nodejs/auto-signin/README.md:1-5](). These samples show how to implement OAuth flows, On-Behalf-Of (OBO) token exchange, and automatic sign-in capabilities [samples/nodejs/obo-authorization/README.md:1-6]().

For general authentication concepts and architecture, see [Authentication and Authorization](#3). For bot service authentication, see [Bot Authentication](#3.1). For user authentication fundamentals, see [User Authentication](#3.2).

Sources: `[samples/nodejs/auto-signin/README.md:1-5](), [samples/nodejs/obo-authorization/README.md:1-6]()`

## Sample Overview

The SDK provides authentication samples across multiple languages demonstrating different authentication scenarios:

| Sample | Languages | Authentication Pattern | Key Features |
|--------|-----------|----------------------|--------------|
| Auto Sign-In | Node.js | OAuth with automatic sign-in | Graph API integration, silent token acquisition [samples/nodejs/auto-signin/src/index.ts:18-37]() |
| OBO Authorization | Node.js, Python | On-Behalf-Of token exchange | Copilot Studio integration, downstream service access [samples/python/obo-authorization/src/agent.py:58-91]() |

Sources: `[samples/nodejs/auto-signin/README.md:1-96](), [samples/nodejs/obo-authorization/src/index.ts:1-46](), [samples/python/obo-authorization/src/agent.py:36-91]()`

## Authentication Sample Architecture

```mermaid
graph TB
    subgraph "Auto Sign-In Sample"
        AS_APP["AutoSignInDemo<br/>AgentApplication<TurnState>"]
        AS_AUTH["authorization config<br/>graph: {text, title}"]
        AS_HANDLERS["onMessage handlers<br/>'-me', '-logout'"]
        AS_TOKEN["getToken(context, 'graph')"]
        AS_GRAPH["getUserInfo(token)<br/>Microsoft Graph Client"]
        
        AS_APP --> AS_AUTH
        AS_APP --> AS_HANDLERS
        AS_HANDLERS --> AS_TOKEN
        AS_TOKEN --> AS_GRAPH
    end
    
    subgraph "OBO Authorization Sample (Python)"
        PY_APP["AGENT_APP<br/>AgentApplication[TurnState]"]
        PY_AUTH["AUTHORIZATION<br/>Authorization instance"]
        PY_HANDLER["@AGENT_APP.message<br/>auth_handlers=['MCS']"]
        PY_EXCHANGE["auth.exchange_token<br/>(context, [scope], 'MCS')"]
        PY_CLIENT["CopilotClient<br/>(settings, token)"]
        
        PY_APP --> PY_AUTH
        PY_APP --> PY_HANDLER
        PY_HANDLER --> PY_EXCHANGE
        PY_EXCHANGE --> PY_CLIENT
    end
    
    subgraph "Shared Infrastructure"
        MSAL["MsalConnectionManager<br/>MSAL Authentication"]
        ABS_OAUTH["Azure Bot Service<br/>OAuth Connections"]
        GRAPH_API["Microsoft Graph API"]
        CS_API["Copilot Studio API"]
    end
    
    AS_TOKEN --> MSAL
    PY_EXCHANGE --> MSAL
    
    MSAL --> ABS_OAUTH
    
    AS_GRAPH --> GRAPH_API
    PY_CLIENT --> CS_API
```

Sources: `[samples/nodejs/auto-signin/src/index.ts:10-47](), [samples/python/obo-authorization/src/agent.py:30-61]()`

## Auto Sign-In Sample (Node.js)

### Overview

The auto sign-in sample demonstrates automatic user authentication with Microsoft Graph without explicit sign-in prompts [samples/nodejs/auto-signin/README.md:1-5](). This pattern is particularly useful for Teams environments with SSO enabled [samples/nodejs/auto-signin/README.md:88-92]().

Sources: `[samples/nodejs/auto-signin/README.md:1-5](), [samples/nodejs/auto-signin/README.md:88-92]()`

### Key Components

```mermaid
graph LR
    subgraph "AutoSignInDemo Class"
        CONSTRUCTOR["constructor()"]
        CONFIG["AgentApplication config"]
        AUTH_CONFIG["authorization config"]
        HANDLERS["Message Handlers"]
    end
    
    subgraph "Authorization Methods"
        GET_TOKEN["authorization.getToken<br/>(context, 'graph')"]
        SIGN_OUT["authorization.signOut<br/>(context, state)"]
        ON_FAILURE["onSignInFailure<br/>event handler"]
    end
    
    subgraph "Message Routes"
        ME_ROUTE["onMessage('-me')"]
        LOGOUT_ROUTE["onMessage('-logout')"]
        DEFAULT_ROUTE["onActivity(Message)"]
    end
    
    subgraph "Graph Integration"
        GET_USER["getUserInfo(token)"]
        GRAPH_CLIENT["Microsoft Graph Client"]
        USER_CARD["Adaptive Card<br/>User Profile"]
    end
    
    CONSTRUCTOR --> CONFIG
    CONFIG --> AUTH_CONFIG
    CONFIG --> HANDLERS
    
    HANDLERS --> ME_ROUTE
    HANDLERS --> LOGOUT_ROUTE
    HANDLERS --> DEFAULT_ROUTE
    
    ME_ROUTE --> GET_TOKEN
    GET_TOKEN --> GET_USER
    GET_USER --> GRAPH_CLIENT
    GRAPH_CLIENT --> USER_CARD
    
    LOGOUT_ROUTE --> SIGN_OUT
```

Sources: `[samples/nodejs/auto-signin/src/index.ts:10-45]()`

### Configuration Structure

The auto sign-in sample requires specific environment configuration [samples/nodejs/auto-signin/env.TEMPLATE:1-12]().

```mermaid
graph TB
    subgraph "Service Connection"
        SC_CLIENT["connections__serviceConnection__settings__clientId"]
        SC_SECRET["connections__serviceConnection__settings__clientSecret"]
        SC_TENANT["connections__serviceConnection__settings__tenantId"]
    end
    
    subgraph "Connection Mapping"
        MAP_0["connectionsMap__0__connection<br/>= serviceConnection"]
        MAP_URL["connectionsMap__0__serviceUrl<br/>= *"]
    end
    
    subgraph "AgentApplication"
        APP_AUTH["AgentApplication__UserAuthorization__Handlers__graph__*"]
    end
    
    SC_CLIENT --> MAP_0
    SC_SECRET --> MAP_0
    SC_TENANT --> MAP_0
    
    MAP_0 --> APP_AUTH
    MAP_URL --> APP_AUTH
```

Configuration Keys [samples/nodejs/auto-signin/env.TEMPLATE:1-12]():
- `connections__serviceConnection__settings__clientId`: Bot identity App ID
- `connections__serviceConnection__settings__clientSecret`: Bot client secret
- `connections__serviceConnection__settings__tenantId`: Azure AD tenant ID
- `AgentApplication__UserAuthorization__Handlers__graph__Settings__azureBotOAuthConnectionName`: Name of OAuth connection in Azure Bot Service

Sources: `[samples/nodejs/auto-signin/env.TEMPLATE:1-12](), [samples/nodejs/auto-signin/README.md:34-48]()`

### Message Handler Registration

The sample demonstrates registering message handlers with authentication requirements [samples/nodejs/auto-signin/src/index.ts:18-19]():

```typescript
// Handler requiring authentication
this.onMessage('-me', this._profileRequest, ['graph'])

// Handler without authentication
this.onMessage('-logout', this._logout)
```

Sources: `[samples/nodejs/auto-signin/src/index.ts:18-19]()`

## OBO Authorization Sample (Python)

### Overview

The Python OBO sample demonstrates token exchange to access a Copilot Studio agent on behalf of the authenticated user [samples/python/obo-authorization/src/agent.py:45-61]().

Sources: `[samples/python/obo-authorization/src/agent.py:45-61]()`

### Python-Specific Architecture

```mermaid
graph TB
    subgraph "Initialization"
        DOTENV["load_dotenv()"]
        CONFIG["load_configuration_from_env(environ)"]
        STORAGE["MemoryStorage()"]
        CONN_MGR["MsalConnectionManager"]
        ADAPTER["CloudAdapter"]
        AUTH["Authorization"]
    end
    
    subgraph "AgentApplication Setup"
        APP["AGENT_APP = AgentApplication[TurnState]"]
        HANDLER["@AGENT_APP.message(regex)<br/>auth_handlers=['MCS']"]
    end
    
    subgraph "CopilotClient Integration"
        GET_CLIENT["get_client(context)"]
        SETTINGS["ConnectionSettings"]
        TOKEN_EXCHANGE["auth.exchange_token<br/>(context, [scope], 'MCS')"]
        CLIENT["CopilotClient"]
    end
    
    DOTENV --> CONFIG
    CONFIG --> CONN_MGR
    CONN_MGR --> ADAPTER
    STORAGE --> AUTH
    CONN_MGR --> AUTH
    
    STORAGE --> APP
    ADAPTER --> APP
    AUTH --> APP
    
    APP --> HANDLER
    HANDLER --> GET_CLIENT
    GET_CLIENT --> SETTINGS
    GET_CLIENT --> TOKEN_EXCHANGE
    TOKEN_EXCHANGE --> CLIENT
```

Sources: `[samples/python/obo-authorization/src/agent.py:27-61]()`

### Authentication Handler Configuration

Handler registration uses the `auth_handlers` parameter to ensure token acquisition [samples/python/obo-authorization/src/agent.py:77-78]():

```python
@AGENT_APP.message(re.compile(r".*"), auth_handlers=["MCS"])
async def default_handler(context: TurnContext, _state: TurnState):
    # Handler code
```

Sources: `[samples/python/obo-authorization/src/agent.py:77-78]()`

## Common Authentication Patterns

### Authorization Configuration Object

All authentication samples configure the `authorization` parameter or manager in `AgentApplication` [samples/nodejs/auto-signin/src/index.ts:11-15](), [samples/python/obo-authorization/src/agent.py:36-39]():

Node.js Pattern [samples/nodejs/auto-signin/src/index.ts:11-15]():
```typescript
new AgentApplication({
  storage: new MemoryStorage(),
  authorization: {
    graph: { text: 'Sign in with Microsoft Graph', title: 'Graph Sign In' }
  }
})
```

Python Pattern [samples/python/obo-authorization/src/agent.py:36-39]():
```python
AGENT_APP = AgentApplication[TurnState](
    storage=STORAGE, adapter=ADAPTER, authorization=AUTHORIZATION, **agents_sdk_config
)
```

Sources: `[samples/nodejs/auto-signin/src/index.ts:11-15](), [samples/python/obo-authorization/src/agent.py:36-39]()`

### Sign-Out Implementation

Sign-out logic clears user tokens via the authorization manager [samples/nodejs/auto-signin/src/index.ts:23-26](), [samples/python/obo-authorization/src/agent.py:64-70]():

```typescript
private _logout = async (context: TurnContext, state: TurnState): Promise<void> => {
  await this.authorization.signOut(context, state)
  await context.sendActivity(MessageFactory.text('user logged out'))
}
```

Sources: `[samples/nodejs/auto-signin/src/index.ts:23-26](), [samples/python/obo-authorization/src/agent.py:64-70]()`

## Local Development Setup

### Dev Tunnel Configuration

Authentication samples require dev tunnels for OAuth callbacks [samples/nodejs/auto-signin/README.md:18-64]():

```bash
devtunnel host -p 3978 --allow-anonymous
```

Sources: `[samples/nodejs/auto-signin/README.md:18-64]()`

### Running the Samples

Node.js [samples/nodejs/auto-signin/README.md:49-55]():
```bash
npm install
npm start
```

Python [samples/python/obo-authorization/requirements.txt:1-7]():
```bash
pip install -r requirements.txt
python -m src.main
```

Sources: `[samples/nodejs/auto-signin/README.md:49-55](), [samples/python/obo-authorization/requirements.txt:1-7]()`

## Dependencies

Python Authentication Dependencies [samples/python/obo-authorization/requirements.txt:1-7]():
```python
python-dotenv
aiohttp
microsoft-agents-activity
microsoft-agents-hosting-core
microsoft-agents-hosting-aiohttp
microsoft-agents-authentication-msal
microsoft-agents-copilotstudio-client
```

Sources: `[samples/python/obo-authorization/requirements.txt:1-7]()`

## Related Resources

- For general authentication concepts, see [Authentication and Authorization](#3)
- For OBO flow details, see [On-Behalf-Of (OBO) Authorization](#3.3)
- For Azure Bot Service setup, see [Azure Bot Service Integration](#4.1)
- For all sample applications, see [Sample Applications](#6)

Sources: `[samples/nodejs/auto-signin/README.md:1-96]()`

---

# Page: Copilot Studio Integration Samples

# Copilot Studio Integration Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/nodejs/copilotstudio-webchat-react/README.md](samples/nodejs/copilotstudio-webchat-react/README.md)
- [samples/nodejs/copilotstudio-webchat-react/apphost/apphost.mts](samples/nodejs/copilotstudio-webchat-react/apphost/apphost.mts)
- [samples/nodejs/copilotstudio-webchat-react/apphost/package.json](samples/nodejs/copilotstudio-webchat-react/apphost/package.json)
- [samples/nodejs/copilotstudio-webchat-react/package-lock.json](samples/nodejs/copilotstudio-webchat-react/package-lock.json)
- [samples/nodejs/copilotstudio-webchat-react/package.json](samples/nodejs/copilotstudio-webchat-react/package.json)
- [samples/nodejs/copilotstudio-webchat-react/src/Chat.tsx](samples/nodejs/copilotstudio-webchat-react/src/Chat.tsx)
- [samples/nodejs/copilotstudio-webchat-react/src/acquireToken.ts](samples/nodejs/copilotstudio-webchat-react/src/acquireToken.ts)
- [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts](samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts)
- [samples/nodejs/copilotstudio-webchat-react/src/settings.EXAMPLE.js](samples/nodejs/copilotstudio-webchat-react/src/settings.EXAMPLE.js)
- [samples/nodejs/copilotstudio-webclient/README.md](samples/nodejs/copilotstudio-webclient/README.md)
- [samples/nodejs/copilotstudio-webclient/web/acquireToken.js](samples/nodejs/copilotstudio-webclient/web/acquireToken.js)
- [samples/nodejs/copilotstudio-webclient/web/index.js](samples/nodejs/copilotstudio-webclient/web/index.js)
- [samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js](samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js)
- [samples/nodejs/otel/apphost/apphost.mts](samples/nodejs/otel/apphost/apphost.mts)
- [samples/nodejs/otel/apphost/package.json](samples/nodejs/otel/apphost/package.json)

</details>



This wiki page covers the technical architecture, implementation details, authentication flows, and configuration patterns for Copilot Studio integration samples within the Microsoft 365 Agents SDK repository. These samples demonstrate how to build external skills invoked by Copilot Studio, interact programmatically with Copilot Studio via client libraries, and embed agents into custom web clients and React-based applications using Bot Framework WebChat and OpenTelemetry instrumentation.

---

## Integration Patterns Overview

The Copilot Studio integration samples demonstrate three core architectural patterns connecting the Agents SDK ecosystem with Copilot Studio services:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:CopilotStudioSkill"
        CS1["CopilotStudioAgent"]
        SKILL["AgentApplication<br/>samples/nodejs/copilotstudio-skill/src/agent.ts"]
        CS1 -->|"POST /api/messages"| SKILL
        SKILL -->|"ActivityResponse"| CS1
    end
    
    subgraph "NaturalLanguageSpace:CopilotStudioClient"
        CLI["CLIApplication<br/>samples/nodejs/copilotstudio-client/src/index.ts"]
        CS2["CopilotStudioAgent"]
        MSAL_CLI["PublicClientApplication<br/>@azure/msal-node"]
        
        CLI --> MSAL_CLI
        MSAL_CLI -->|"AccessToken"| CLI
        CLI -->|"sendActivityStreaming()<br/>startConversationStreaming()"| CS2
        CS2 -->|"ActivityStream"| CLI
    end
    
    subgraph "NaturalLanguageSpace:WebChatReact"
        BROWSER["ReactApplication<br/>samples/nodejs/copilotstudio-webchat-react/src/Chat.tsx"]
        WEBCHAT["BotFrameworkWebChat<br/>botframework-webchat"]
        CS3["CopilotStudioAgent"]
        MSAL_BROWSER["PublicClientApplication<br/>@azure/msal-browser"]
        
        BROWSER --> MSAL_BROWSER
        MSAL_BROWSER -->|"AccessToken"| BROWSER
        BROWSER --> WEBCHAT
        WEBCHAT -->|"DirectLineProtocol"| CS3
    end
```

**Pattern 1: Skill** - An agent built with the SDK that Copilot Studio invokes as an external skill. The skill receives Activities via HTTP and responds synchronously.

**Pattern 2: Client** - A standalone application that communicates with Copilot Studio programmatically. Used for CLI tools, backend integrations, or testing.

**Pattern 3: WebChat** - A browser-based UI that embeds Copilot Studio using the WebChat control with MSAL authentication for direct browser-to-Copilot Studio communication.

Sources: [samples/nodejs/copilotstudio-client/src/index.ts:1-140](), [samples/nodejs/copilotstudio-webchat-react/package.json:1-44]()

---

## Copilot Studio Skill Sample

The Copilot Studio Skill sample demonstrates how to create an agent that can be registered as a skill in Copilot Studio and invoked by Copilot Studio agents.

### Skill Architecture

```mermaid
graph TB
    subgraph "CodeEntitySpace:SkillAgentRuntime"
        EXPRESS["ExpressServer<br/>port 3978"]
        ROUTE["RouteEndpoint<br/>/api/messages"]
        AGENT_APP["AgentApplication<br/>skillAgent"]
        
        HANDLER_CONV["EventHandler<br/>onConversationUpdate"]
        HANDLER_MSG["EventHandler<br/>onActivity('message')"]
        MSG_FACTORY["MessageFactory<br/>text()"]
        
        EXPRESS --> ROUTE
        ROUTE --> AGENT_APP
        AGENT_APP --> HANDLER_CONV
        AGENT_APP --> HANDLER_MSG
        HANDLER_CONV --> MSG_FACTORY
        HANDLER_MSG --> MSG_FACTORY
    end
    
    subgraph "NaturalLanguageSpace:CopilotStudio"
        CS_AGENT["CopilotStudioAgent"]
        SKILL_MANIFEST["SkillManifest<br/>/manifest/manifest.json"]
    end
    
    CS_AGENT -->|"GET /manifest/manifest.json"| SKILL_MANIFEST
    CS_AGENT -->|"POST /api/messages<br/>ActivityJSON"| ROUTE
    ROUTE -->|"ActivityResponse"| CS_AGENT
```

The skill is implemented as a standard `AgentApplication` hosted via Express. Copilot Studio discovers the skill via a manifest file served from static content and communicates using the Activity Protocol.

Sources: [samples/nodejs/copilotstudio-client/src/index.ts:1-140]()

### Skill Implementation & Configuration

The skill implementation uses the `AgentApplication` class to handle incoming Activities and authenticate requests using service connection credentials.

| Configuration Property | Environment Variable | Purpose |
|-----------------------|---------------------|---------|
| Client ID | `connections__serviceConnection__settings__clientId` | App Registration client ID for bot authentication |
| Client Secret | `connections__serviceConnection__settings__clientSecret` | Client secret for bot authentication |
| Tenant ID | `connections__serviceConnection__settings__tenantId` | Azure AD tenant ID |
| Connection Mapping | `connectionsMap__0__connection` | Maps connection name to service connection |
| Service URL | `connectionsMap__0__serviceUrl` | Service URL pattern (`*` for all) |

Sources: [samples/nodejs/copilotstudio-client/src/index.ts:1-140]()

---

## Copilot Studio Client & WebClient Samples

The Copilot Studio Client and WebClient samples demonstrate programmatic interaction with Copilot Studio agents using the `@microsoft/agents-copilotstudio-client` package and MSAL authentication.

### Client Architecture & Authentication Flow

```mermaid
sequenceDiagram
    participant CLI as CLIApplication<br/>samples/nodejs/copilotstudio-client/src/index.ts
    participant ACQ as acquireToken()
    participant PCA as PublicClientApplication
    participant CACHE as MsalCachePlugin
    participant BROWSER as UserBrowser
    participant AAD as AzureAD
    
    CLI->>ACQ: Request token
    ACQ->>PCA: getAllAccounts()
    
    alt Cached Account Exists
        PCA->>CACHE: Read token cache
        PCA->>PCA: acquireTokenSilent()
        PCA->>ACQ: Return cached token
    else No Cached Account
        PCA->>BROWSER: acquireTokenInteractive()
        BROWSER->>AAD: User authentication
        AAD->>BROWSER: Authorization code
        BROWSER->>PCA: Return code
        PCA->>AAD: Exchange code for token
        AAD->>PCA: Access token
        PCA->>CACHE: Store token
        PCA->>ACQ: Return new token
    end
    
    ACQ->>CLI: Access token
```

The authentication flow leverages MSAL (`PublicClientApplication`) to acquire Azure AD tokens configured with scopes derived via `CopilotStudioClient.scopeFromSettings(settings)` [samples/nodejs/copilotstudio-webclient/web/acquireToken.js:18-18](), [samples/nodejs/copilotstudio-webchat-react/src/acquireToken.ts:20-20]().

Sources: [samples/nodejs/copilotstudio-webclient/web/acquireToken.js:8-41](), [samples/nodejs/copilotstudio-webchat-react/src/acquireToken.ts:10-42]()

### WebClient Connection Settings

In browser-based deployments such as `copilotstudio-webclient` [samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js:14-39](), connection parameters are encapsulated in `SampleConnectionSettings`:

```javascript
export class SampleConnectionSettings extends ConnectionSettings {
  constructor () {
    super({
      environmentId: '',
      schemaName: '',
      directConnectUrl: '',
      cloud: '',
      customPowerPlatformCloud: '',
      copilotAgentType: '',
      useExperimentalEndpoint: false
    })
    this.appClientId = ''
    this.tenantId = ''
    this.authority = ''
  }
}
```
[samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js:14-39]()

Sources: [samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js:1-39](), [samples/nodejs/copilotstudio-webclient/web/index.js:6-36]()

---

## WebChat React Integration Sample

The WebChat React sample (`copilotstudio-webchat-react`) integrates Copilot Studio with a custom React-based WebChat interface using `@microsoft/agents-copilotstudio-client` (version `1.9.1`) and `botframework-webchat` (version `4.19.1`) [samples/nodejs/copilotstudio-webchat-react/package.json:16-27]().

### WebChat React Architecture

```mermaid
graph TB
    subgraph "CodeEntitySpace:BrowserApplication"
        HTML["index.html<br/>root div"]
        REACT_APP["ReactApplication<br/>Chat.tsx"]
        MSAL_PROVIDER["PublicClientApplication<br/>@azure/msal-browser"]
        WEBCHAT_COMP["WebChatComponent<br/>botframework-webchat"]
        INSTRUMENTATION["TelemetryInstrumentation<br/>instrumentation.ts"]
    end
    
    subgraph "NaturalLanguageSpace:CopilotStudio"
        CS_DL["DirectLineChannel"]
        CS_AGENT["CopilotStudioAgent"]
    end
    
    HTML --> REACT_APP
    REACT_APP --> MSAL_PROVIDER
    REACT_APP --> WEBCHAT_COMP
    INSTRUMENTATION --> MSAL_PROVIDER
    
    MSAL_PROVIDER -->|"acquireTokenPopup()"| REACT_APP
    WEBCHAT_COMP -->|"DirectLineProtocol<br/>WebSocket"| CS_DL
    CS_DL --> CS_AGENT
```

Sources: [samples/nodejs/copilotstudio-webchat-react/package.json:1-44](), [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts:1-26]()

### OpenTelemetry Browser Instrumentation

The WebChat React sample features integrated OpenTelemetry web tracing (`samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts`) [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts:1-26]():

- Configures a `WebTracerProvider` with `ATTR_SERVICE_NAME` set to `'copilotstudio-webchat-react'` [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts:15-18]().
- Exports traces via `OTLPTraceExporter` to `http://localhost:4318/v1/traces` using batch span processing [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts:17-17]().
- Registers `ZoneContextManager`, `DocumentLoadInstrumentation`, and `FetchInstrumentation` (ignoring `/v1/traces` endpoints) [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts:20-25]().

Sources: [samples/nodejs/copilotstudio-webchat-react/src/instrumentation.ts:1-26]()

---

## Configuration and Dependencies

### Package Versions & Dependencies

The Copilot Studio samples rely on aligned packages across client and web integrations:

| Package Name | Version | Role in Integration Samples |
|--------------|---------|----------------------------|
| `@microsoft/agents-copilotstudio-client` | `1.9.1` | Direct client communication with Copilot Studio |
| `@azure/msal-browser` | `4.13.1` | Browser authentication and token acquisition |
| `botframework-webchat` | `4.19.1` | Bot Framework WebChat UI component |
| `@opentelemetry/sdk-trace-web` | `2.10.0` | Browser tracing and telemetry export |
| `react` | `19.2.8` | UI rendering framework |

Sources: [samples/nodejs/copilotstudio-webchat-react/package.json:15-32]()

### Debug Logging

Logging across the client libraries and web samples is powered by the `debug` package, activated via environment configuration or localStorage:

```javascript
window.localStorage.debug = 'copilot-studio-client'
```
[samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js:12-12]()

Sources: [samples/nodejs/copilotstudio-webclient/web/settings.TEMPLATE.js:10-13]()

---

# Page: Advanced Integration Samples

# Advanced Integration Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/genesys-handoff/GenesysHandoffAgent.Streaming.cs](samples/dotnet/genesys-handoff/GenesysHandoffAgent.Streaming.cs)
- [samples/dotnet/genesys-handoff/Services/McsHttpClientRegistration.cs](samples/dotnet/genesys-handoff/Services/McsHttpClientRegistration.cs)
- [samples/dotnet/multiagent/README.md](samples/dotnet/multiagent/README.md)
- [samples/dotnet/slackagent/AspNetExtensions.cs](samples/dotnet/slackagent/AspNetExtensions.cs)
- [samples/dotnet/slackagent/MyAgent.cs](samples/dotnet/slackagent/MyAgent.cs)
- [samples/dotnet/slackagent/Properties/launchSettings.json](samples/dotnet/slackagent/Properties/launchSettings.json)
- [samples/dotnet/slackagent/README.md](samples/dotnet/slackagent/README.md)
- [samples/dotnet/slackagent/appsettings.json](samples/dotnet/slackagent/appsettings.json)
- [samples/nodejs/retrieval-agent/README.md](samples/nodejs/retrieval-agent/README.md)
- [samples/nodejs/retrieval-agent/package-lock.json](samples/nodejs/retrieval-agent/package-lock.json)
- [samples/nodejs/retrieval-agent/package.json](samples/nodejs/retrieval-agent/package.json)

</details>



This page covers advanced integration samples within the Microsoft 365 Agents SDK that demonstrate complex multi-service orchestration patterns, multi-agent hosting, third-party channel extensions (Slack, Genesys Cloud), enterprise retrieval-augmented generation (RAG), and resilient streaming architectures.

## Overview

The advanced integration samples demonstrate scenarios that go beyond basic echo or quickstart functionality:

| Sample | Integration Type | Key Technologies | Use Case |
|--------|-----------------|------------------|----------|
| **MultiAgent** | Multi-Agent Hosting | .NET Core, multiple `AgentApplication` instances, `MapAgentApplicationEndpoints` | Hosting multiple distinct agents under a single web host with independent endpoints |
| **Slack Agent** | Third-party Messaging | `Microsoft.Agents.Extensions.Slack`, Slack Block Kit, Web API | Direct Slack integration with interactive buttons, message streaming, and custom events |
| **Retrieval Agent** | Microsoft 365 Data Retrieval | Node.js, M365 Copilot Retrieval API, Microsoft Graph, SharePoint | Grounding responses in SharePoint content using delegated user permissions |
| **Genesys Handoff** | Contact Center Handoff | Copilot Studio Client, SSE Streaming, `SocketsHttpHandler` keep-alive pines | Resilient live agent escalation with retry-with-backoff and TCP reset prevention |

Sources: [samples/dotnet/multiagent/README.md:1-17](), [samples/dotnet/slackagent/README.md:1-13](), [samples/nodejs/retrieval-agent/README.md:1-17](), [samples/dotnet/genesys-handoff/GenesysHandoffAgent.Streaming.cs:1-31]()

---

## Multi-Agent Integration (.NET MultiAgent Sample)

The MultiAgent sample demonstrates how to host multiple distinct `AgentApplication` instances within a single ASP.NET Core host, routing incoming activities from separate Azure Bot registrations to their corresponding agent handlers.

### Implementation and Routing

In `Program.cs`, multiple agent application types are registered into the dependency injection container, and their HTTP endpoints are mapped automatically:

```csharp
builder.AddAgent<Agent1>();
builder.AddAgent<Agent2>();
```
[samples/dotnet/multiagent/README.md:10-13]()

Each agent corresponds to a discrete messaging route (e.g., `/api/1/messages` -> `Agent1`, `/api/2/messages` -> `Agent2`). Authentication and audience validation are managed via `Connections` and `ConnectionsMap` configurations in `appsettings.json`, matching incoming tokens against specific bot application IDs (`ClientId1` and `ClientId2`).

```mermaid
graph TB
    subgraph "External Channels"
        Bot1["Azure Bot 1<br/>/api/1/messages"]
        Bot2["Azure Bot 2<br/>/api/2/messages"]
    end
    
    subgraph "ASP.NET Core Host"
        Routing["MapAgentApplicationEndpoints"]
        AgentApp1["Agent1 (AgentApplication)"]
        AgentApp2["Agent2 (AgentApplication)"]
        AuthConfig["ConnectionsMap / TokenValidation"]
    end
    
    Bot1 -->|"HTTP POST"| Routing
    Bot2 -->|"HTTP POST"| Routing
    Routing -->|Route Match| AgentApp1
    Routing -->|Route Match| AgentApp2
    AgentApp1 -.-> AuthConfig
    AgentApp2 -.-> AuthConfig
```

Sources: [samples/dotnet/multiagent/README.md:1-17]()

Sources: [samples/dotnet/multiagent/README.md:1-17]()

---

## Slack Integration (.NET Slack Agent Sample)

The Slack sample introduces the `SlackExtension` package, allowing an agent hosted on ASP.NET Core to interact directly with Slack channels, handle Slack-specific events, use Block Kit interactive buttons, and stream live task updates.

### Key Components and Message Handling

The `MyAgent` class inherits from `AgentApplication` and decorates itself with the `[SlackExtension]` attribute. It registers custom handlers for specific text commands, buttons, and events:

```csharp
[Agent(name: "MyAgent", description: "Demonstrates slack functionality", version: "1.0")]
[SlackExtension]
public partial class MyAgent : AgentApplication
{
    public MyAgent(AgentApplicationOptions options) : base(options)
    {
        SlackExtension.OnMessage("-stream", OnSlackStreamMessageAsync);
        SlackExtension.OnMessage("-buttons", OnSlackButtonsAsync);
        SlackExtension.OnMessage(OnSlackMessageAsync, rank: RouteRank.Last);
        SlackExtension.OnEvent(OnSlackEventAsync, rank: RouteRank.Last);
    }
}
```
[samples/dotnet/slackagent/MyAgent.cs:16-27]()

When handling Slack messages, the agent extracts channel data (`SlackChannelData`), formats a Slack-compliant JSON payload, and invokes Slack Web API methods using `SlackExtension.CallAsync`:

```csharp
private async Task OnSlackMessageAsync(ITurnContext turnContext, ITurnState turnState, CancellationToken cancellationToken)
{
    var channelData = turnContext.Activity.GetChannelData<SlackChannelData>();
    var message = $$"""
    {
        "channel": "{{channelData.Channel}}",
        "text": "You said: {{turnContext.Activity.Text}}"
    }
    """;

    await SlackExtension.CallAsync(turnContext, "chat.postMessage", message, channelData.ApiToken, cancellationToken);
}
```
[samples/dotnet/slackagent/MyAgent.cs:42-54]()

```mermaid
graph TB
    subgraph "Slack Workspace"
        SlackUser["Slack User / Event"]
    end
    
    subgraph "ASP.NET Core Host"
        SlackExt["SlackExtension"]
        AgentApp["MyAgent : AgentApplication"]
        ApiCall["SlackExtension.CallAsync<br/>chat.postMessage"]
    end
    
    SlackUser -->|"Webhook / Messages"| SlackExt
    SlackExt --> AgentApp
    AgentApp -->|"Process Command / Buttons"| ApiCall
    ApiCall -->|"REST API"| SlackUser
```

Sources: [samples/dotnet/slackagent/MyAgent.cs:1-104](), [samples/dotnet/slackagent/README.md:1-13]()

Sources: [samples/dotnet/slackagent/MyAgent.cs:1-104](), [samples/dotnet/slackagent/README.md:1-13]()

---

## Retrieval Integration (Node.js Build Genie Retrieval Agent)

The Node.js retrieval agent sample (**Build Genie**) grounds AI answers in SharePoint content using the Microsoft 365 Copilot Retrieval API. It operates under the signed-in user's delegated Microsoft Graph token, ensuring that all query results respect SharePoint permissions.

### Architecture and Flow

1. The user authenticates through the Azure Bot OAuth connection named `graph` [samples/nodejs/retrieval-agent/README.md:9-9]().
2. The agent sends the user's query and site scope to `POST /v1.0/copilot/retrieval` using the `sharePoint` data source [samples/nodejs/retrieval-agent/README.md:10-10]().
3. Text extracts and deterministic Adaptive Cards containing source links are returned to the user [samples/nodejs/retrieval-agent/README.md:11-11]().

```mermaid
graph TB
    subgraph "Client Interface"
        WebChatUser["Web Chat User"]
    end
    
    subgraph "Express Host (Node.js)"
        RetrievalAgent["Retrieval Agent Application"]
        OAuthHandler["OAuth Connection ('graph')"]
    end
    
    subgraph "Microsoft Cloud"
        GraphAPI["Microsoft Graph API<br/>POST /v1.0/copilot/retrieval"]
        SharePoint["SharePoint Data Source<br/>User Permissions Enforced"]
    end
    
    WebChatUser -->|"Ask Query"| RetrievalAgent
    RetrievalAgent -->|"Get Delegated Token"| OAuthHandler
    RetrievalAgent -->|"Forward Query + Site Scope"| GraphAPI
    GraphAPI --> SharePoint
    SharePoint --> GraphAPI
    GraphAPI --> RetrievalAgent
    RetrievalAgent -->|"Adaptive Cards + Text"| WebChatUser
```

Sources: [samples/nodejs/retrieval-agent/README.md:1-113]()

Sources: [samples/nodejs/retrieval-agent/README.md:1-113]()

---

## Genesys Handoff & SSE Streaming Resilience (.NET)

The **GenesysHandoff** sample integrates Copilot Studio with Genesys Cloud Open Messaging. Because long generative turns can cause idle-sensitive intermediary proxies to abruptly reset TCP connections during Server-Sent Events (SSE) streaming reads, the sample implements robust connection resilience and HTTP keep-alive pings.

### Resilient HTTP Client Configuration

To prevent `"An existing connection was forcibly closed by the remote host"` transport exceptions, `McsHttpClientRegistration` configures a named `mcs` HTTP client with active keep-alive ping policies and explicit socket pool parameters:

```csharp
services.AddHttpClient(McsHandlerName)
    .ConfigurePrimaryHttpMessageHandler(() => new SocketsHttpHandler
    {
        PooledConnectionLifetime = TimeSpan.FromMinutes(5),
        PooledConnectionIdleTimeout = TimeSpan.FromMinutes(2),
        KeepAlivePingDelay = TimeSpan.FromSeconds(15),
        KeepAlivePingTimeout = TimeSpan.FromSeconds(15),
        KeepAlivePingPolicy = HttpKeepAlivePingPolicy.WithActiveRequests,
        EnableMultipleHttp2Connections = true,
        ConnectTimeout = TimeSpan.FromSeconds(15),
    })
    .SetHandlerLifetime(Timeout.InfiniteTimeSpan);
```
[samples/dotnet/genesys-handoff/Services/McsHttpClientRegistration.cs:24-41]()

### Retry-with-Backoff for Copilot Studio Streams

When initiating conversations or streaming activities from Copilot Studio (`CopilotClient`), transient transport faults are intercepted and retried using exponential backoff before surfacing fallback messages:

```mermaid
graph TB
    subgraph "GenesysHandoffAgent Stream Processing"
        StartCall["StartConversationAsync / SendActivityAsync"]
        TryRead["Read SSE Stream"]
        CatchFault{{"IsTransientStreamFault(ex)?"}}
        CheckAttempts{{"attempt <= 3?"}}
        BackoffDelay["Task.Delay (Exponential Backoff)"]
        FallbackMsg["Send Fallback Error Message"]
    end
    
    StartCall --> TryRead
    TryRead -->|"Success"| End([Complete])
    TryRead -->|"Transport Reset / Exception"| CatchFault
    CatchFault -->|"No"| ThrowErr([Throw Exception])
    CatchFault -->|"Yes"| CheckAttempts
    CheckAttempts -->|"Yes"| BackoffDelay
    BackoffDelay --> StartCall
    CheckAttempts -->|"No"| FallbackMsg
```

Sources: [samples/dotnet/genesys-handoff/GenesysHandoffAgent.Streaming.cs:37-141](), [samples/dotnet/genesys-handoff/Services/McsHttpClientRegistration.cs:1-46]()

Sources: [samples/dotnet/genesys-handoff/GenesysHandoffAgent.Streaming.cs:37-141](), [samples/dotnet/genesys-handoff/Services/McsHttpClientRegistration.cs:1-46]()

---

# Page: Language-Specific Guides

# Language-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)

</details>



This page serves as a parent guide for developing agents using the Microsoft 365 Agents SDK across different programming languages. It outlines the multi-language architecture and links to detailed child pages for Node.js, .NET, and Python implementations.

For general agent building concepts, see [Building Agents](#2). For platform-specific deployment information, see [Deployment and Hosting](#4).

## Child Pages

For specific language details, configuration schemas, and package layouts, refer to the following child pages:
- [Node.js Development](#7.1) — Node package structure, TypeScript config, Express hosting, build and bundling scripts
- [.NET Development](#7.2) — .NET project layout, NuGet packages, AspNetCore hosting, Samples.sln organization
- [Python Development](#7.3) — Python package structure, requirements, aiohttp hosting, async patterns

## Multi-Language Architecture Overview

The Microsoft 365 Agents SDK provides consistent core functionality across three primary programming languages, allowing developers to build agents using idiomatic hosting frameworks, configuration mechanisms, and package management systems.

### Language Implementation Comparison

```mermaid
graph TB
    subgraph "Node.js Implementation"
        NodeSDK["@microsoft/agents-hosting-express"]
        NodeFramework["Express.js Framework"]
        NodeConfig[".env Configuration"]
        NodePkg["npm Package Manager"]
    end
    
    subgraph ".NET Implementation"
        DotNetSDK["Microsoft.Agents.Hosting.AspNetCore"]
        DotNetFramework["ASP.NET Core Framework"]
        DotNetConfig["appsettings.json Configuration"]
        DotNetPkg["NuGet Package Manager"]
    end
    
    subgraph "Python Implementation"
        PythonSDK["microsoft-agents-sdk"]
        PythonFramework["aiohttp Framework"]
        PythonConfig[".env Configuration"]
        PythonPkg["pip Package Manager"]
    end
    
    subgraph "Common Core Concepts"
        AgentApp["AgentApplication Class"]
        MessageHandling["Message Handler Registration"]
        StateManagement["Turn State Management"]
        AuthHandlers["Authentication Handlers"]
    end
    
    NodeSDK --> AgentApp
    DotNetSDK --> AgentApp
    PythonSDK --> AgentApp
    
    AgentApp --> MessageHandling
    AgentApp --> StateManagement
    AgentApp --> AuthHandlers
```

Sources: [samples/nodejs/README.md:1-15](), [samples/dotnet/README.md:1-12](), [samples/python/auto-signin/README.md:1-104]()

## Summary of Language Guides

### Node.js Development
Node.js agents leverage Express hosting packages like `@microsoft/agents-hosting-express` alongside TypeScript and environment configurations (`.env`). For a deep dive into package structure, build scripts, and Express integration, see [Node.js Development](#7.1).

### .NET Development
.NET agents utilize ASP.NET Core via `Microsoft.Agents.Hosting.AspNetCore`, relying on standard `appsettings.json` hierarchical configurations and solution structures (`Samples.sln`). For details on project layout and NuGet packages, see [.NET Development](#7.2).

### Python Development
Python agents use asynchronous hosting patterns via `aiohttp` and `microsoft-agents-sdk` libraries, configured using environment-based settings. For full specifications on requirements, async handlers, and package structure, see [Python Development](#7.3).

Sources: [samples/README.md:5-9]()

---

# Page: Node.js Development

# Node.js Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-for-js/.claude-plugin/plugin.json](agent-plugins/agents-for-js/.claude-plugin/plugin.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [samples/dotnet/named-pipe-agent/MyAgent.cs](samples/dotnet/named-pipe-agent/MyAgent.cs)
- [samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj](samples/dotnet/named-pipe-agent/NamedPipeAgent.csproj)
- [samples/dotnet/named-pipe-agent/Program.cs](samples/dotnet/named-pipe-agent/Program.cs)
- [samples/dotnet/named-pipe-agent/Properties/launchSettings.json](samples/dotnet/named-pipe-agent/Properties/launchSettings.json)
- [samples/dotnet/named-pipe-agent/README.md](samples/dotnet/named-pipe-agent/README.md)
- [samples/dotnet/named-pipe-agent/appsettings.json](samples/dotnet/named-pipe-agent/appsettings.json)
- [samples/nodejs/README.md](samples/nodejs/README.md)
- [samples/nodejs/copilot-sdk/package-lock.json](samples/nodejs/copilot-sdk/package-lock.json)
- [samples/nodejs/copilotstudio-skill/package-lock.json](samples/nodejs/copilotstudio-skill/package-lock.json)
- [samples/nodejs/copilotstudio-skill/package.json](samples/nodejs/copilotstudio-skill/package.json)
- [samples/nodejs/multi-turn-prompt/package-lock.json](samples/nodejs/multi-turn-prompt/package-lock.json)
- [samples/nodejs/multi-turn-prompt/package.json](samples/nodejs/multi-turn-prompt/package.json)
- [samples/nodejs/named-pipe-agent/README.md](samples/nodejs/named-pipe-agent/README.md)
- [samples/nodejs/named-pipe-agent/env.TEMPLATE](samples/nodejs/named-pipe-agent/env.TEMPLATE)
- [samples/nodejs/named-pipe-agent/package-lock.json](samples/nodejs/named-pipe-agent/package-lock.json)
- [samples/nodejs/named-pipe-agent/package.json](samples/nodejs/named-pipe-agent/package.json)
- [samples/nodejs/obo-authorization/package-lock.json](samples/nodejs/obo-authorization/package-lock.json)
- [samples/nodejs/obo-authorization/package.json](samples/nodejs/obo-authorization/package.json)

</details>



This guide covers Node.js-specific development patterns, Express.js hosting configurations, TypeScript setup, and npm package management for building agents with the Microsoft 365 Agents SDK. It focuses on the JavaScript/TypeScript implementation and Node.js ecosystem integration.

For general agent building concepts, see [Building Agents](#2). For deployment specifics, see [Deployment and Hosting](#4). For sample applications, see [Sample Applications](#6).

## SDK Architecture for Node.js

The Node.js implementation of the Microsoft 365 Agents SDK is distributed across several npm packages that form a layered dependency hierarchy:

### Package Dependency Tree

```mermaid
graph TB
    subgraph "Foundation Layer"
        activity["@microsoft/agents-activity@1.9.1<br/>Activity, ActivityTypes, Zod schemas"]
    end
    
    subgraph "Core Framework Layer"
        hosting["@microsoft/agents-hosting@1.9.1<br/>AgentApplication, TurnContext<br/>TurnState, MemoryStorage"]
        activity --> hosting
    end
    
    subgraph "Hosting Extensions"
        hostingExpress["@microsoft/agents-hosting-express@1.9.1<br/>startServer(), Express integration"]
        hostingDialogs["@microsoft/agents-hosting-dialogs@1.9.1<br/>Dialog, DialogSet, WaterfallDialog"]
        hosting --> hostingExpress
        hosting --> hostingDialogs
    end
    
    subgraph "Infrastructure Dependencies"
        express["express@5.2.1"]
        msal["@azure/msal-node@5.6.0"]
        jwt["jsonwebtoken@9.0.3"]
        jwks["jwks-rsa@4.0.1"]
        
        hostingExpress --> express
        hosting --> msal
        hosting --> jwt
        hosting --> jwks
    end
    
    subgraph "Development Tools"
        playground["@microsoft/m365agentsplayground@^0.2.28"]
    end
```

**Sources:** [samples/nodejs/obo-authorization/package-lock.json:83-127](), [samples/nodejs/multi-turn-prompt/package-lock.json:11-22]()

### Core Package Responsibilities

| Package | Version | Purpose | Key Exports |
|---------|---------|---------|-------------|
| `@microsoft/agents-activity` | 1.9.1 | Activity protocol implementation with Zod validation | `Activity`, `ActivityTypes`, `MessageFactory` |
| `@microsoft/agents-hosting` | 1.9.1 | Core agent application framework | `AgentApplication`, `TurnContext`, `TurnState`, `MemoryStorage` |
| `@microsoft/agents-hosting-express` | 1.9.1 | Express.js v5 integration layer | `startServer()` function |
| `@microsoft/agents-hosting-dialogs` | 1.9.1 | Multi-turn dialog management | `Dialog`, `DialogSet`, `WaterfallDialog`, `ComponentDialog` |

**Sources:** [samples/nodejs/obo-authorization/package-lock.json:83-127](), [samples/nodejs/multi-turn-prompt/package-lock.json:11-14]()

### Package Dependency Details

The `@microsoft/agents-hosting` package includes several critical dependencies:

- **@azure/msal-node** (v5.6.0): OAuth token acquisition and management [samples/nodejs/obo-authorization/package-lock.json:70-82]()
- **jsonwebtoken** (v9.0.3): JWT token validation [samples/nodejs/obo-authorization/package-lock.json:105-107]()
- **jwks-rsa** (v4.0.1): Public key retrieval for JWT validation [samples/nodejs/obo-authorization/package-lock.json:106-106]()
- **zod** (3.25.75): Runtime schema validation [samples/nodejs/obo-authorization/package-lock.json:89-90]()

**Sources:** [samples/nodejs/obo-authorization/package-lock.json:70-112]()

---
Sources: [samples/nodejs/obo-authorization/package-lock.json](), [samples/nodejs/multi-turn-prompt/package-lock.json]()

## Express.js Hosting Pattern

Node.js agents use Express.js v5.x for hosting through the `@microsoft/agents-hosting-express` package. The hosting layer provides automatic server configuration and Bot Framework protocol integration.

### Express.js Server Lifecycle

```mermaid
graph TB
    subgraph "Server Initialization"
        startServer["startServer(agentApp)"]
        expressApp["express() v5.2.1"]
        bodyParser["body-parser middleware"]
        
        startServer --> expressApp
        expressApp --> bodyParser
    end
    
    subgraph "Endpoints Configuration"
        apiMessages["/api/messages POST endpoint"]
        staticServe["express.static() for static assets"]
        
        bodyParser --> apiMessages
        expressApp --> staticServe
    end
    
    subgraph "Activity Processing Pipeline"
        jwtValidation["JWT validation (jwks-rsa & jsonwebtoken)"]
        activityParsing["Activity deserialization via Zod"]
        turnContextCreation["new TurnContext(activity)"]
        handlerExecution["Execute registered handlers"]
        
        apiMessages --> jwtValidation
        jwtValidation --> activityParsing
        activityParsing --> turnContextCreation
        turnContextCreation --> handlerExecution
    end
    
    subgraph "Response Handling"
        sendActivity["context.sendActivity()"]
        botFrameworkAPI["Bot Framework / Channel API"]
        
        handlerExecution --> sendActivity
        sendActivity --> botFrameworkAPI
    end
    
    subgraph "Server Listening"
        port3978["Listen on port 3978 (default)"]
        
        expressApp --> port3978
    end
```

**Sources:** [samples/nodejs/obo-authorization/package-lock.json:113-127](), [samples/nodejs/copilotstudio-skill/package.json:15-19]()

### Basic Server Configuration

The standard Express.js hosting setup uses the `startServer` function combined with Express v5:

```typescript
import { startServer } from '@microsoft/agents-hosting-express'
import { AgentApplication, TurnState, MemoryStorage } from '@microsoft/agents-hosting'
import express from 'express'

const storage = new MemoryStorage()
const agentApp = new AgentApplication<TurnState>({ storage })

// Start Express server with agent
const server = startServer(agentApp)

// Optionally serve static files or add middleware
server.use(express.static('public'))
```

**Sources:** [samples/nodejs/copilotstudio-skill/package.json:15-19](), [samples/nodejs/obo-authorization/package.json:14-16]()

The `startServer()` function automatically:
- Creates an Express.js v5 application instance [samples/nodejs/obo-authorization/package-lock.json:121-121]()
- Configures the `/api/messages` POST endpoint for the Bot Framework protocol
- Sets up middleware for JSON parsing and validation
- Configures JWT validation using `jwks-rsa` and `jsonwebtoken` [samples/nodejs/obo-authorization/package-lock.json:105-106]()
- Starts the HTTP server listening on configured ports
- Returns the Express application instance for further extension

---
Sources: [samples/nodejs/obo-authorization/package-lock.json](), [samples/nodejs/copilotstudio-skill/package.json]()

## Package Management with npm

### Standard Package Structure

Node.js samples follow a consistent `package.json` structure optimized for TypeScript compilation, environment loading, and containerization.

### Sample package.json Build & Run Scripts

```mermaid
graph TB
    subgraph "package.json Scripts"
        prebuild["prebuild: npm ci"]
        build["build: tsc --build"]
        prestart["prestart: npm run build"]
        start["start: node --env-file .env ./dist/index.js"]
        bundle["bundle: esbuild ..."]
        docker["docker: docker build ..."]
    end
    
    subgraph "Execution Flow"
        prebuild --> build
        build --> prestart
        prestart --> start
    end
```

**Sources:** [samples/nodejs/multi-turn-prompt/package.json:9-20](), [samples/nodejs/copilotstudio-skill/package.json:5-10]()

### Node.js Runtime Requirements

All SDK packages enforce Node.js version 20 or higher (with Node 22 recommended in samples):

| Package / Sample | Node.js Requirement | Reason |
|---------|-------------------|---------|
| `@microsoft/agents-hosting` | >=20.0.0 | Modern ESM, built-in fetch, and crypto utilities |
| `@microsoft/agents-hosting-express` | >=20.0.0 | Express v5 compatibility |
| Sample `package.json` engines | >=22 | `--env-file` native flag and modern JS features |

**Sources:** [samples/nodejs/obo-authorization/package-lock.json:17-19](), [samples/nodejs/multi-turn-prompt/package.json:23-25]()

### Standard npm Scripts

Common npm scripts defined across Node.js samples:

```json
{
  "scripts": {
    "prebuild": "npm install",
    "build": "tsc --build",
    "prestart": "npm run build",
    "start": "node --env-file .env ./dist/index.js",
    "test-tool": "agentsplayground",
    "test": "npm-run-all -p -r start test-tool",
    "bundle": "esbuild ./src/index.js --bundle --platform=node --metafile=dist/meta.json --outfile=dist/bundle.cjs --tree-shaking=true --keep-names",
    "docker": "docker build -t \"$npm_package_name:$npm_package_version\" ."
  }
}
```

The `--env-file .env` flag (introduced in Node.js 20) natively loads environment variables without requiring external libraries like `dotenv`.

---
Sources: [samples/nodejs/multi-turn-prompt/package.json](), [samples/nodejs/copilotstudio-skill/package.json]()

## TypeScript Configuration and Bundling

### TypeScript Compiler Options

Node.js samples configure TypeScript for CommonJS target outputs with strict type checking enabled:

```json
{
  "compilerOptions": {
    "incremental": true,
    "target": "es2019",
    "module": "commonjs",
    "strict": true,
    "moduleResolution": "node",
    "esModuleInterop": true,
    "skipLibCheck": true,
    "resolveJsonModule": true,
    "rootDir": "src",
    "outDir": "dist"
  }
}
```

**Sources:** [samples/nodejs/multi-turn-prompt/package.json:11](), [samples/nodejs/copilotstudio-skill/package.json:7]()

### Esbuild Bundling and Production Packaging

For production deployments and containerization (such as Docker), samples include `esbuild` configurations to bundle the compiled output into a single CommonJS file (`dist/bundle.cjs`) with tree-shaking enabled:

```bash
esbuild ./src/index.js --bundle --platform=node --metafile=dist/meta.json --outfile=dist/bundle.cjs --tree-shaking=true --keep-names
```

**Sources:** [samples/nodejs/multi-turn-prompt/package.json:17]()

---
Sources: [samples/nodejs/multi-turn-prompt/package.json](), [samples/nodejs/copilotstudio-skill/package.json]()

## Development Tools Integration

### Microsoft 365 Agents Playground

The `@microsoft/m365agentsplayground` package (`^0.2.28`) provides a local interactive testing environment simulating bot channels without needing Azure Bot Service registration [package.json:9]():

```bash
npm run test-tool  # Executes agentsplayground CLI
```

Using `npm-run-all`, developers can run both the agent server and the playground concurrently:

```json
"test": "npm-run-all -p -r start test-tool"
```

**Sources:** [samples/nodejs/multi-turn-prompt/package.json:14-15](), [package.json:9]()

### Environment Templates

All Node.js samples provide an `env.TEMPLATE` file specifying required connection strings, app credentials, and debug flags:

```
connections__serviceConnection__settings__clientId=<app-id>
connections__serviceConnection__settings__clientSecret=<secret>
connections__serviceConnection__settings__tenantId=<tenant-id>
connectionsMap__0__connection=serviceConnection
connectionsMap__0__serviceUrl=*
DEBUG=agents:*:error
```

**Sources:** [samples/nodejs/named-pipe-agent/env.TEMPLATE]()

---
Sources: [package.json](), [samples/nodejs/named-pipe-agent/env.TEMPLATE]()

---

# Page: .NET Development

# .NET Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj](samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj)
- [samples/dotnet/README.md](samples/dotnet/README.md)
- [samples/dotnet/Samples.sln](samples/dotnet/Samples.sln)
- [samples/dotnet/auto-signin/AutoSignIn.csproj](samples/dotnet/auto-signin/AutoSignIn.csproj)
- [samples/dotnet/cards/AspNetExtensions.cs](samples/dotnet/cards/AspNetExtensions.cs)
- [samples/dotnet/cards/CardMessages.cs](samples/dotnet/cards/CardMessages.cs)
- [samples/dotnet/cards/Cards.csproj](samples/dotnet/cards/Cards.csproj)
- [samples/dotnet/cards/CardsAgent.cs](samples/dotnet/cards/CardsAgent.cs)
- [samples/dotnet/cards/Program.cs](samples/dotnet/cards/Program.cs)
- [samples/dotnet/cards/Properties/launchSettings.json](samples/dotnet/cards/Properties/launchSettings.json)
- [samples/dotnet/cards/README.md](samples/dotnet/cards/README.md)
- [samples/dotnet/cards/Resources/adaptive_card.json](samples/dotnet/cards/Resources/adaptive_card.json)
- [samples/dotnet/cards/appManifest/color.png](samples/dotnet/cards/appManifest/color.png)
- [samples/dotnet/copilot-sdk/CopilotSdk.csproj](samples/dotnet/copilot-sdk/CopilotSdk.csproj)
- [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj](samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj)
- [samples/dotnet/copilotstudio-skill/CopilotStudioEchoSkill.csproj](samples/dotnet/copilotstudio-skill/CopilotStudioEchoSkill.csproj)
- [samples/dotnet/genesys-handoff/GenesysHandoff.csproj](samples/dotnet/genesys-handoff/GenesysHandoff.csproj)
- [samples/dotnet/multiagent/MultiAgent.csproj](samples/dotnet/multiagent/MultiAgent.csproj)
- [samples/dotnet/obo-authorization/OBOAuthorization.csproj](samples/dotnet/obo-authorization/OBOAuthorization.csproj)
- [samples/dotnet/otel/Otel.csproj](samples/dotnet/otel/Otel.csproj)
- [samples/dotnet/proactive/Proactive.csproj](samples/dotnet/proactive/Proactive.csproj)
- [samples/dotnet/quickstart/QuickStart.csproj](samples/dotnet/quickstart/QuickStart.csproj)
- [samples/dotnet/retrieval-agent/RetrievalAgent.csproj](samples/dotnet/retrieval-agent/RetrievalAgent.csproj)
- [samples/dotnet/retrieval-agent/appsettings.json](samples/dotnet/retrieval-agent/appsettings.json)
- [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj](samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj)

</details>



This page documents the .NET-specific architecture, NuGet package structure, AspNetCore hosting patterns, and solution organization for building Microsoft 365 Agents using C#. It focuses on the technical implementation details specific to the .NET SDK.

For general agent concepts, see [Microsoft 365 Agents SDK Overview](#1). For authentication patterns, see [Authentication and Authorization](#3). For deployment, see [Deployment and Hosting](#4).

## Solution Organization

The .NET samples are organized in a unified Visual Studio solution (`Samples.sln`) that demonstrates various agent patterns and integration scenarios. All projects target .NET 8.0 and use the SDK-style project format.

### Solution Structure

**Solution Projects by Category**

```mermaid
graph TB
    SamplesSln["Samples.sln"]
    
    subgraph "Quickstart & Basic"
        QuickStart["QuickStart.csproj"]
        AzureAIStreaming["AzureAIStreaming.csproj"]
        Cards["Cards.csproj"]
    end
    
    subgraph "AI Integration"
        SemanticKernelMultiturn["SemanticKernelMultiturn.csproj"]
        AgentFrameworkWeather["AgentFrameworkWeather.csproj"]
        RetrievalAgent["RetrievalAgent.csproj"]
        CopilotSdk["CopilotSdk.csproj"]
    end
    
    subgraph "Copilot Studio"
        CopilotStudioClient["CopilotStudioClient.csproj"]
        CopilotStudioEchoSkill["CopilotStudioEchoSkill.csproj"]
    end
    
    subgraph "Authentication & Security"
        AutoSignIn["AutoSignIn.csproj"]
        OBOAuthorization["OBOAuthorization.csproj"]
        EntraAgentIdSidecar["EntraAgentIdSidecar.csproj"]
    end
    
    subgraph "Advanced Integration"
        GenesysHandoff["GenesysHandoff.csproj"]
        MultiAgent["MultiAgent.csproj"]
        Proactive["Proactive.csproj"]
        Otel["Otel.csproj"]
        SlackAgent["SlackAgent.csproj"]
        NamedPipeAgent["NamedPipeAgent.csproj"]
    end

    subgraph "Teams Integrations"
        AgentTargetedMessages["AgentTargetedMessages.csproj"]
        BotAiMessages["BotAiMessages.csproj"]
        BotAttachments["BotAttachments.csproj"]
        BotCards["BotCards.csproj"]
        BotMeetings["BotMeetings.csproj"]
        BotMessageExtensions["BotMessageExtensions.csproj"]
        BotTaskModules["BotTaskModules.csproj"]
    end
    
    SamplesSln --> QuickStart
    SamplesSln --> AzureAIStreaming
    SamplesSln --> Cards
    SamplesSln --> SemanticKernelMultiturn
    SamplesSln --> AgentFrameworkWeather
    SamplesSln --> RetrievalAgent
    SamplesSln --> CopilotSdk
    SamplesSln --> CopilotStudioClient
    SamplesSln --> CopilotStudioEchoSkill
    SamplesSln --> AutoSignIn
    SamplesSln --> OBOAuthorization
    SamplesSln --> EntraAgentIdSidecar
    SamplesSln --> GenesysHandoff
    SamplesSln --> MultiAgent
    SamplesSln --> Proactive
    SamplesSln --> Otel
    SamplesSln --> SlackAgent
    SamplesSln --> NamedPipeAgent
    SamplesSln --> AgentTargetedMessages
    SamplesSln --> BotAiMessages
    SamplesSln --> BotAttachments
    SamplesSln --> BotCards
    SamplesSln --> BotMeetings
    SamplesSln --> BotMessageExtensions
    SamplesSln --> BotTaskModules
```

**Sources:** [samples/dotnet/Samples.sln:1-61]()

### Project Types

The solution includes two primary project types based on their hosting model:

| Project Type | SDK | Usage |
|-------------|-----|-------|
| Web Applications | `Microsoft.NET.Sdk.Web` | Agent hosting with AspNetCore webhook endpoints |
| Worker Services | `Microsoft.NET.Sdk.Worker` | Background clients and console applications |

**Sources:** [samples/dotnet/quickstart/QuickStart.csproj:1-15](), [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj:1-15]()

---

## NuGet Package Structure

### Core SDK Packages

The .NET SDK is distributed as a set of NuGet packages with consistent versioning using wildcard patterns (`1.8.*`) or specific preview tags.

**Core Package Dependencies**

| Package | Purpose | Used By |
|---------|---------|---------|
| `Microsoft.Agents.Hosting.AspNetCore` | AspNetCore hosting adapter, middleware, and HTTP handling | All web-hosted agents |
| `Microsoft.Agents.Authentication.Msal` | MSAL-based authentication providers for bot and user auth | All authenticated agents |
| `Microsoft.Agents.Builder` | Core agent composition and activity routing primitives | Advanced agents like `Otel` |
| `Microsoft.Agents.Core` | Core agent models, activities, and protocol definitions | Low-level and advanced agents |
| `Microsoft.Agents.Storage` | Storage abstractions and providers | State-managing agents |
| `Microsoft.Agents.CopilotStudio.Client` | Client SDK for Copilot Studio integration | CopilotStudio samples |

**Sources:** [samples/dotnet/quickstart/QuickStart.csproj:10-13](), [samples/dotnet/otel/Otel.csproj:21-27]()

### AI Service Integrations

Samples demonstrate integration with various AI frameworks through standard NuGet packages:

**AI Framework Packages**

| Package | Purpose | Sample |
|---------|---------|--------|
| `Azure.AI.OpenAI` | Azure OpenAI direct client | `AgentFrameworkWeather` |
| `Azure.Identity` | Azure credential providers | Multiple samples |
| `Microsoft.SemanticKernel.Agents.Core` | Semantic Kernel agent orchestration | `SemanticKernelMultiturn` |
| `Microsoft.SemanticKernel.Connectors.AzureOpenAI` | Azure OpenAI connector for Semantic Kernel | `SemanticKernelMultiturn` |
| `Microsoft.Agents.AI` | Microsoft Agents AI abstraction layer | `AgentFrameworkWeather` |
| `Microsoft.Extensions.AI` | Extensions AI primitives | `AgentFrameworkWeather` |
| `GitHub.Copilot.SDK` | GitHub Copilot SDK integration | `CopilotSdk` |

**Sources:** [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:14-44](), [samples/dotnet/semantic-kernel-multiturn/SemanticKernelMultiturn.csproj:18-28](), [samples/dotnet/copilot-sdk/CopilotSdk.csproj:10-14]()

---

## AspNetCore Hosting Architecture

### WebApplication Bootstrap Pattern

All .NET agents use the `WebApplicationBuilder` pattern for service configuration and middleware setup. The standard bootstrap sequence follows ASP.NET Core minimal API conventions.

**Program.cs Bootstrap Flow**

```mermaid
graph TB
    WebApplicationBuilderCreateBuilder["WebApplicationBuilder.CreateBuilder(args)"]
    ServicesConfiguration["IServiceCollection Configuration"]
    
    subgraph "Service Registration"
        AddAgentApplicationOptions["builder.Services.AddAgentApplicationOptions()"]
        AddAgent["builder.Services.AddAgent<TAgent>()"]
        AddAuthentication["builder.Services.AddAgentAspNetAuthentication()"]
    end
    
    Build["builder.Build()"]
    
    subgraph "Middleware Pipeline"
        UseAuthentication["app.UseAuthentication()"]
        UseAuthorization["app.UseAuthorization()"]
    end
    
    MapPost["app.MapPost(\"/api/messages\", ...)"]
    Run["app.Run()"]
    
    WebApplicationBuilderCreateBuilder --> ServicesConfiguration
    ServicesConfiguration --> AddAgentApplicationOptions
    AddAgentApplicationOptions --> AddAgent
    AddAgent --> AddAuthentication
    AddAuthentication --> Build
    Build --> UseAuthentication
    UseAuthentication --> UseAuthorization
    UseAuthorization --> MapPost
    MapPost --> Run
```

**Sources:** [samples/dotnet/quickstart/QuickStart.csproj:1-15](), [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:1-45]()

### Service Registration Extensions

The SDK provides extension methods on `IServiceCollection` for agent registration:

| Extension Method | Purpose | Typical Usage |
|-----------------|---------|---------------|
| `AddAgentApplicationOptions(IConfiguration)` | Loads `AgentApplicationOptions` from configuration | All web samples |
| `AddAgent<TAgent>()` | Registers agent implementation as a scoped service | All agents |
| `AddAgentAspNetAuthentication()` | Configures JWT bearer authentication for bot endpoints | Secured agents |

**Sources:** [samples/dotnet/quickstart/QuickStart.csproj:10-13](), [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:16-17]()

---

## Configuration Patterns

### User Secrets Integration

Projects use ASP.NET Core User Secrets for local development credentials, mapped via a dedicated project property:

```xml
<PropertyGroup>
    <UserSecretsId>7a8f9d79-5c4c-495f-8d56-1db8168ef8bd</UserSecretsId>
</PropertyGroup>
```

Each project maintains an isolated `UserSecretsId` GUID to safely store connection strings, API keys, and client secrets without checking them into source control.

**Sources:** [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:6](), [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj:1-15]()

---

## Observability and OpenTelemetry

Advanced samples like `Otel` and `AgentFrameworkWeather` integrate OpenTelemetry natively into the AspNetCore pipeline.

**Telemetry Pipeline Setup**

```mermaid
graph TB
    IServiceCollection["IServiceCollection"]
    AddOpenTelemetry["services.AddOpenTelemetry()"]
    
    subgraph "Instrumentation & Exporters"
        AddAspNetCoreInstrumentation["AddAspNetCoreInstrumentation()"]
        AddHttpClientInstrumentation["AddHttpClientInstrumentation()"]
        AddConsoleExporter["AddConsoleExporter()"]
        AddOtlpExporter["AddOtlpExporter()"]
    end
    
    IServiceCollection --> AddOpenTelemetry
    AddOpenTelemetry --> AddAspNetCoreInstrumentation
    AddOpenTelemetry --> AddHttpClientInstrumentation
    AddOpenTelemetry --> AddConsoleExporter
    AddOpenTelemetry --> AddOtlpExporter
```

**Sources:** [samples/dotnet/otel/Otel.csproj:28-40](), [samples/dotnet/Agent Framework/AgentFrameworkWeather.csproj:31-41]()

---

## Sample Implementation Breakdown

### Copilot Studio Client Worker
The `CopilotStudioClient` sample acts as a background worker service (`Microsoft.NET.Sdk.Worker`) leveraging `Microsoft.Agents.CopilotStudio.Client` to interact programmatically with Copilot Studio bots:

```mermaid
graph TB
    Worker["Worker (BackgroundService)"]
    Host["Microsoft.Extensions.Hosting"]
    CopilotStudioClient["Microsoft.Agents.CopilotStudio.Client"]
    MsalExt["Microsoft.Identity.Client.Extensions.Msal"]

    Host --> Worker
    Worker --> CopilotStudioClient
    CopilotStudioClient --> MsalExt
```

**Sources:** [samples/dotnet/copilotstudio-client/CopilotStudioClient.csproj:1-15]()

---

# Page: Python Development

# Python Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/nodejs/azure-ai-streaming/README.md](samples/nodejs/azure-ai-streaming/README.md)
- [samples/nodejs/azure-ai-streaming/env.TEMPLATE](samples/nodejs/azure-ai-streaming/env.TEMPLATE)
- [samples/nodejs/azure-ai-streaming/src/index.ts](samples/nodejs/azure-ai-streaming/src/index.ts)
- [samples/python/README.md](samples/python/README.md)
- [samples/python/azure-ai-streaming/README.md](samples/python/azure-ai-streaming/README.md)
- [samples/python/azure-ai-streaming/env.TEMPLATE](samples/python/azure-ai-streaming/env.TEMPLATE)
- [samples/python/azure-ai-streaming/requirements.txt](samples/python/azure-ai-streaming/requirements.txt)
- [samples/python/azure-ai-streaming/src/agent.py](samples/python/azure-ai-streaming/src/agent.py)
- [samples/python/azure-ai-streaming/src/main.py](samples/python/azure-ai-streaming/src/main.py)
- [samples/python/azure-ai-streaming/src/start_server.py](samples/python/azure-ai-streaming/src/start_server.py)
- [samples/python/otel/README.md](samples/python/otel/README.md)
- [samples/python/otel/src/agent.py](samples/python/otel/src/agent.py)
- [samples/python/otel/src/agent_telemetry.py](samples/python/otel/src/agent_telemetry.py)
- [samples/python/otel/src/instrumentation.py](samples/python/otel/src/instrumentation.py)
- [samples/python/otel/src/main.py](samples/python/otel/src/main.py)
- [samples/python/otel/src/start_server.py](samples/python/otel/src/start_server.py)
- [samples/python/otel/start_dashboard.ps1](samples/python/otel/start_dashboard.ps1)
- [samples/python/semantic-kernel-multiturn/README.md](samples/python/semantic-kernel-multiturn/README.md)
- [samples/python/semantic-kernel-multiturn/env.TEMPLATE](samples/python/semantic-kernel-multiturn/env.TEMPLATE)
- [samples/python/semantic-kernel-multiturn/requirements.txt](samples/python/semantic-kernel-multiturn/requirements.txt)
- [samples/python/semantic-kernel-multiturn/src/agent.py](samples/python/semantic-kernel-multiturn/src/agent.py)
- [samples/python/semantic-kernel-multiturn/src/app.py](samples/python/semantic-kernel-multiturn/src/app.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/__init__.py](samples/python/semantic-kernel-multiturn/src/plugins/__init__.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/adaptive_card_plugin.py](samples/python/semantic-kernel-multiturn/src/plugins/adaptive_card_plugin.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/date_time_plugin.py](samples/python/semantic-kernel-multiturn/src/plugins/date_time_plugin.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast.py](samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast_plugin.py](samples/python/semantic-kernel-multiturn/src/plugins/weather_forecast_plugin.py)
- [samples/python/semantic-kernel-multiturn/src/start_server.py](samples/python/semantic-kernel-multiturn/src/start_server.py)

</details>



This wiki page covers Python-specific development patterns, package structures, aiohttp hosting, configuration management, asynchronous patterns, and telemetry integration for building agents using the Microsoft 365 Agents SDK.

## 1. Package Structure and Dependencies

Python agents in the Microsoft 365 Agents SDK utilize a modular package layout. Recent updates transitioned imports from dot notation (`microsoft.agents`) to underscore notation (`microsoft_agents`) [samples/python/README.md:21-23](). Essential packages include `microsoft_agents.activity`, `microsoft_agents.hosting.core`, `microsoft_agents.hosting.aiohttp`, `microsoft_agents.storage.blob`, `microsoft_agents.storage.cosmos`, `microsoft_agents.authentication.msal`, and `microsoft_agents.copilotstudio.client` [samples/python/README.md:28-50]().

Diagram: Natural Language Space to Code Entity Space mapping for Python packages.

```mermaid
graph TB
    subgraph "Natural Language Space: Agent Core Infrastructure"
        CoreHosting["Core Agent Framework"]
        ActivityHandling["Activity Models & Parsing"]
        WebHosting["Web Server Hosting (aiohttp)"]
        Authentication["MSAL Auth & Tokens"]
        StorageEngine["State & Storage Providers"]
    end
    
    subgraph "Code Entity Space: Python Modules & Classes"
        AgentApp["microsoft_agents.hosting.core.AgentApplication"]
        TurnCtx["microsoft_agents.hosting.core.TurnContext"]
        ActivityMod["microsoft_agents.activity.Activity"]
        AdapterMod["microsoft_agents.hosting.aiohttp.CloudAdapter"]
        StartProc["microsoft_agents.hosting.aiohttp.start_agent_process"]
        MsalMgr["microsoft_agents.authentication.msal.MsalConnectionManager"]
        MemStore["microsoft_agents.hosting.core.MemoryStorage"]
        BlobStore["microsoft_agents.storage.blob.BlobStorage"]
    end
    
    CoreHosting --> AgentApp
    CoreHosting --> TurnCtx
    ActivityHandling --> ActivityMod
    WebHosting --> AdapterMod
    WebHosting --> StartProc
    Authentication --> MsalMgr
    StorageEngine --> MemStore
    StorageEngine --> BlobStore
```

Sources: [samples/python/README.md:21-50]()

## 2. Core Agent Application Pattern

Python agents rely on the `AgentApplication` class parameterized by turn state (e.g., `TurnState`) to manage conversational routing and event handling [samples/python/semantic-kernel-multiturn/src/app.py:71-73](). Initialization chains `MemoryStorage`, `MsalConnectionManager`, `CloudAdapter`, and `Authorization` using configuration loaded via `load_configuration_from_env()` [samples/python/semantic-kernel-multiturn/src/app.py:64-73]().

Diagram: Initialization Data Flow from Environment to `AgentApplication`.

```mermaid
graph TD
    subgraph "Initialization Flow"
        EnvLoad["dotenv.load_dotenv()<br/>[samples/python/semantic-kernel-multiturn/src/app.py:38]()"]
        ConfigLoad["load_configuration_from_env(environ)<br/>[samples/python/semantic-kernel-multiturn/src/app.py:64]()"]
        StorageInit["MemoryStorage()<br/>[samples/python/semantic-kernel-multiturn/src/app.py:65]()"]
        AuthInit["MsalConnectionManager(**agents_sdk_config)<br/>[samples/python/semantic-kernel-multiturn/src/app.py:66]()"]
        AdapterInit["CloudAdapter(connection_manager=CONNECTION_MANAGER)<br/>[samples/python/semantic-kernel-multiturn/src/app.py:67]()"]
        AuthzInit["Authorization(STORAGE, CONNECTION_MANAGER, **config)<br/>[samples/python/semantic-kernel-multiturn/src/app.py:68]()"]
        AppInit["AgentApplication[TurnState](storage=STORAGE, adapter=ADAPTER, authorization=AUTHORIZATION, **config)<br/>[samples/python/semantic-kernel-multiturn/src/app.py:71-73]()"]
    end

    EnvLoad --> ConfigLoad
    ConfigLoad --> AuthInit
    AuthInit --> AdapterInit
    AuthInit --> AuthzInit
    StorageInit --> AppInit
    AdapterInit --> AppInit
    AuthzInit --> AppInit
```

Sources: [samples/python/semantic-kernel-multiturn/src/app.py:38-73]()

## 3. aiohttp Hosting Architecture

Hosting is handled via `aiohttp` web server applications configured with JWT authorization middleware (`jwt_authorization_middleware`) [samples/python/semantic-kernel-multiturn/src/start_server.py:11-32](). Incoming requests to `/api/messages` are routed to `start_agent_process` which invokes the `CloudAdapter` and `AgentApplication` instance [samples/python/semantic-kernel-multiturn/src/start_server.py:11-32]().

Diagram: Request lifecycle through `aiohttp` and `CloudAdapter`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        HTTPReq["Incoming HTTP Post Request"]
        Middleware["JWT Validation"]
        Dispatcher["Activity Dispatcher"]
        AgentExec["Agent Logic Execution"]
    end

    subgraph "Code Entity Space"
        RouteAdd["aiohttp.web.Application.router.add_post('/api/messages', entry_point)<br/>[samples/python/semantic-kernel-multiturn/src/start_server.py:27]()"]
        JwtMiddleware["microsoft_agents.hosting.aiohttp.jwt_authorization_middleware<br/>[samples/python/semantic-kernel-multiturn/src/start_server.py:25]()"]
        StartProcess["microsoft_agents.hosting.aiohttp.start_agent_process(req, agent, adapter)<br/>[samples/python/semantic-kernel-multiturn/src/start_server.py:15]()"]
        CloudAdapterClass["microsoft_agents.hosting.aiohttp.CloudAdapter<br/>[samples/python/semantic-kernel-multiturn/src/app.py:67]()"]
    end

    HTTPReq --> RouteAdd
    RouteAdd --> JwtMiddleware
    JwtMiddleware --> StartProcess
    StartProcess --> CloudAdapterClass
```

Sources: [samples/python/semantic-kernel-multiturn/src/start_server.py:11-32]()

## 4. Configuration Management

Configuration values are injected via environment variables or a `.env` file loaded through `python-dotenv` [samples/python/semantic-kernel-multiturn/src/app.py:10,38](). The `load_configuration_from_env(environ)` function extracts hierarchical keys using double-underscore notation (`CONNECTIONS__SERVICE_CONNECTION__SETTINGS__CLIENTID`) to structure bot authentication parameters and connection maps [samples/python/semantic-kernel-multiturn/src/app.py:64]().

Sources: [samples/python/semantic-kernel-multiturn/src/app.py:10,38,64]()

## 5. Authentication and MSAL Integration

Authentication uses `MsalConnectionManager` configured with client credentials (`clientId`, `clientSecret`, `tenantId`) to validate bot framework tokens and execute On-Behalf-Of (OBO) or user sign-in flows [samples/python/semantic-kernel-multiturn/src/app.py:18,66](). Handlers can enforce authentication requirements and retrieve bearer tokens via `AGENT_APP.auth` methods [samples/python/obo-authorization/src/agent.py:45-61]() and `auto-signin` patterns [samples/python/auto-signin/src/agent.py:80-92]().

Sources: [samples/python/semantic-kernel-multiturn/src/app.py:18,66](), [samples/python/obo-authorization/src/agent.py:45-61](), [samples/python/auto-signin/src/agent.py:80-92]()

## 6. AI Integration and Observability

Python agents integrate advanced AI frameworks like Semantic Kernel and OpenAI, utilizing streaming responses and OpenTelemetry tracing.

### Semantic Kernel & Streaming
The `WeatherForecastAgent` combines Semantic Kernel `Kernel`, `ChatCompletionAgent`, and custom plugins (`DateTimePlugin`, `WeatherForecastPlugin`, `AdaptiveCardPlugin`) to process multi-turn state and return structured Pydantic models (`WeatherForecastAgentResponse`) [samples/python/semantic-kernel-multiturn/src/agent.py:100-168](). Streaming responses configure feedback loops, informative updates, and generated-by-ai labels via `TurnContext.streaming_response` [samples/python/semantic-kernel-multiturn/src/app.py:97-99]().

### OpenTelemetry Instrumentation
Agents can be instrumented using OpenTelemetry providers initialized via `configure_otel_providers(service_name="OTelAgent")` in `src/main.py` [samples/python/otel/src/main.py:8-10](). Traces, metric counters (`agent.routes.executed.count`), and duration histograms are recorded across activities using custom telemetry wrappers (`src/agent_telemetry.py`) [samples/python/otel/src/agent.py:41-116]().

Sources: [samples/python/semantic-kernel-multiturn/src/agent.py:100-168](), [samples/python/semantic-kernel-multiturn/src/app.py:97-99](), [samples/python/otel/src/main.py:8-10](), [samples/python/otel/src/agent.py:41-116]()

---

# Page: Advanced Topics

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

# Page: AI Integration Patterns

# AI Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs](samples/dotnet/Agent Framework/Agent/WeatherAgent.cs)
- [samples/dotnet/Agent Framework/Program.cs](samples/dotnet/Agent Framework/Program.cs)
- [samples/dotnet/Agent Framework/README.md](samples/dotnet/Agent Framework/README.md)
- [samples/dotnet/Agent Framework/Tools/DateTimeFunctionTool.cs](samples/dotnet/Agent Framework/Tools/DateTimeFunctionTool.cs)
- [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs](samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs)
- [samples/dotnet/Agent Framework/appPackage/manifest.json](samples/dotnet/Agent Framework/appPackage/manifest.json)
- [samples/nodejs/langchain-multiturn/README.md](samples/nodejs/langchain-multiturn/README.md)
- [samples/nodejs/langchain-multiturn/env.TEMPLATE](samples/nodejs/langchain-multiturn/env.TEMPLATE)
- [samples/nodejs/langchain-multiturn/package-lock.json](samples/nodejs/langchain-multiturn/package-lock.json)
- [samples/nodejs/langchain-multiturn/package.json](samples/nodejs/langchain-multiturn/package.json)
- [samples/nodejs/langchain-multiturn/src/index.ts](samples/nodejs/langchain-multiturn/src/index.ts)
- [samples/nodejs/langchain-multiturn/src/tools/adaptiveCardTool.ts](samples/nodejs/langchain-multiturn/src/tools/adaptiveCardTool.ts)
- [samples/nodejs/langchain-multiturn/src/tools/dateTimeTool.ts](samples/nodejs/langchain-multiturn/src/tools/dateTimeTool.ts)
- [samples/nodejs/langchain-multiturn/src/tools/progressContext.ts](samples/nodejs/langchain-multiturn/src/tools/progressContext.ts)
- [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts](samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts)
- [samples/nodejs/langchain-multiturn/src/weatherAgent.ts](samples/nodejs/langchain-multiturn/src/weatherAgent.ts)
- [samples/python/agent-framework/README.md](samples/python/agent-framework/README.md)
- [samples/python/agent-framework/env.TEMPLATE](samples/python/agent-framework/env.TEMPLATE)
- [samples/python/agent-framework/src/agent.py](samples/python/agent-framework/src/agent.py)
- [samples/python/agent-framework/src/tools/progress.py](samples/python/agent-framework/src/tools/progress.py)
- [samples/python/agent-framework/src/tools/weather_lookup.py](samples/python/agent-framework/src/tools/weather_lookup.py)
- [samples/python/semantic-kernel-multiturn/src/plugins/progress.py](samples/python/semantic-kernel-multiturn/src/plugins/progress.py)

</details>



This page provides full technical detail on AI integration patterns within the Microsoft 365 Agents SDK. It covers tool calling, structured outputs, real-time progress reporting, and agent orchestration across Semantic Kernel, LangGraph, and the Agent Framework in .NET, Node.js, and Python.

---

## 1. Overview and Architecture

The Microsoft 365 Agents SDK decouples the transport layer (handled by classes like `AgentApplication` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:18](), `CloudAdapter` [samples/python/agent-framework/src/agent.py:52]()) from the AI model orchestration layer. Orchestrators such as Semantic Kernel, LangChain/LangGraph (`@langchain/langgraph` [samples/nodejs/langchain-multiturn/package-lock.json:12]()), and the Microsoft Agent Framework (`Agent` [samples/python/agent-framework/src/agent.py:81]()) process user prompts, invoke registered tools, and stream tokens back through turn contexts.

```mermaid
graph TB
    subgraph "TransportLayer"
        TurnContext["ITurnContext / TurnContext"]
        StreamingResponse["StreamingResponse"]
        AgentApp["AgentApplication"]
    end
    
    subgraph "OrchestrationLayer"
        WeatherAgent["WeatherAgent / Agent / WeatherForecastAgent"]
        ChatClient["IChatClient / OpenAIChatClient / ChatOpenAI"]
        Checkpointer["MemorySaver / InMemoryHistoryProvider"]
    end
    
    subgraph "ToolLayer"
        AIFunction["AIFunctionFactory / @tool / Tool"]
        WeatherTool["WeatherLookupTool / weatherForecastTool"]
        Progress["reportProgress / QueueInformativeUpdate"]
    end
    
    AgentApp --> WeatherAgent
    WeatherAgent --> ChatClient
    WeatherAgent --> Checkpointer
    WeatherAgent --> AIFunction
    AIFunction --> WeatherTool
    WeatherTool --> Progress
    Progress --> StreamingResponse
    StreamingResponse --> TurnContext

    classDef default stroke:#000,fill:none;
```
**Sources:** [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:18-49](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:183-188](), [samples/python/agent-framework/src/agent.py:55-92]()

---

## 2. Tool Calling and Function Execution

AI orchestrators leverage native tool calling (function calling) interfaces to bridge natural language intents with executable code entities.

### .NET Agent Framework Tool Registration
In .NET samples using the Agent Framework, tools are exposed via `AIFunctionFactory` wrapping methods on classes such as `WeatherLookupTool` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:114-126]():

```csharp
var toolOptions = new ChatOptions
{
    Temperature = (float?)0.2,
    Tools = new List<AITool>(),
    Instructions = AgentInstructions,
    AllowMultipleToolCalls = true
};
toolOptions.Tools.Add(AIFunctionFactory.Create(DateTimeFunctionTool.getDate));
toolOptions.Tools.Add(AIFunctionFactory.Create(weatherLookupTool.GetCurrentWeatherForLocation));
toolOptions.Tools.Add(AIFunctionFactory.Create(weatherLookupTool.GetWeatherForecastForLocation));
```
* **Class/Function References:** `WeatherAgent` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:18](), `WeatherLookupTool.GetCurrentWeatherForLocation` [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:24](), `WeatherLookupTool.GetWeatherForecastForLocation` [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:60](), `DateTimeFunctionTool.getDate` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:124]().

**Sources:** [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:113-127](), [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:24-60]()

### Python Tool Decorators
In Python, functions are annotated with the `@tool` decorator provided by `agent_framework` [samples/python/agent-framework/src/tools/weather_lookup.py:11-12]():

```python
@tool(approval_mode="never_require")
async def get_current_weather(
    location: Annotated[str, Field(description="The city name to look up weather for")],
    state: Annotated[str, Field(description="The US state name or code, if applicable")],
) -> str:
    ...
```
* **Class/Function References:** `get_current_weather` [samples/python/agent-framework/src/tools/weather_lookup.py:46](), `get_weather_forecast` [samples/python/agent-framework/src/tools/weather_lookup.py:84](), `Agent` [samples/python/agent-framework/src/agent.py:81]().

**Sources:** [samples/python/agent-framework/src/tools/weather_lookup.py:45-92](), [samples/python/agent-framework/src/agent.py:81-89]()

### Node.js LangChain Tool Definitions
In Node.js LangChain integrations, tools are created using `tool()` [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts:22]() with Zod input validation schemas [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts:8-11]():

```typescript
export const weatherForecastTool = tool(
  async ({ date, location }) => {
    await reportProgress(`Looking up the weather in ${location} for ${displayDate(date)}`)
    ...
  },
  {
    name: 'get_forecast_for_date',
    description: 'Get a synthetic weather forecast for a specific date and location.',
    schema: weatherForecastInputSchema
  }
)
```
* **Class/Function References:** `weatherForecastTool` [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts:22](), `weatherForecastInputSchema` [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts:8](), `createAgent` [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:183]().

**Sources:** [samples/nodejs/langchain-multiturn/src/tools/weatherForecastTool.ts:8-35](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:183-188]()

---

## 3. Structured Outputs and Validation

To guarantee interoperability with rich client UI (such as Adaptive Cards), agents enforce strict structured outputs using Zod (`zod`) [samples/nodejs/langchain-multiturn/package-lock.json:17]() or Pydantic schemas.

```mermaid
graph TB
    subgraph "ModelOutput"
        RawLLMResponse["Raw LLM JSON String"]
    end
    
    subgraph "ValidationLayer"
        ZodSchema["weatherForecastAgentTransportSchema / Zod"]
        DiscriminatedUnion["weatherForecastAgentResponseSchema"]
        CardValidator["isWeatherAdaptiveCard()"]
    end
    
    subgraph "ClientDelivery"
        TextResponse["Text Response / Chunk"]
        AdaptiveCard["Adaptive Card 1.5 Attachment"]
    end
    
    RawLLMResponse --> ZodSchema
    ZodSchema --> DiscriminatedUnion
    DiscriminatedUnion --> CardValidator
    CardValidator --> TextResponse
    CardValidator --> AdaptiveCard

    classDef default stroke:#000,fill:none;
```
**Sources:** [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:33-78](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:80-128](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:133-139]()

### Zod Schema Definition in Node.js
In `samples/nodejs/langchain-multiturn/src/weatherAgent.ts`, responses are validated via discriminated unions and transport schemas:
* `weatherForecastAgentResponseSchema` [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:73-76]()
* `weatherForecastAgentTransportSchema` [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:133-139]()
* `isWeatherAdaptiveCard()` [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:80]()

**Sources:** [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:33-139]()

---

## 4. Progress Reporting and Streaming Updates

When performing lengthy operations like external API lookups (e.g., OpenWeatherMap), agents emit real-time status updates via `StreamingResponse` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:64]().

```mermaid
graph TB
    subgraph "ToolExecution"
        ToolInvocation["WeatherLookupTool.GetCurrentWeatherForLocation()"]
        AsyncLocal["AsyncLocalStorage / turnContextStorage"]
    end
    
    subgraph "ProgressDispatch"
        ReportProg["reportProgress() / ReportProgressAsync()"]
        QueueUpdate["turnContext.StreamingResponse.QueueInformativeUpdateAsync()"]
    end
    
    subgraph "ClientChannel"
        WebChat["WebChat / Teams Client"]
        LiveStream["Live Informative Update / Text Chunk"]
    end
    
    ToolInvocation --> AsyncLocal
    AsyncLocal --> ReportProg
    ReportProg --> QueueUpdate
    QueueUpdate --> LiveStream
    LiveStream --> WebChat

    classDef default stroke:#000,fill:none;
```
* **Source Files:** `samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs` [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:140-152](), `samples/nodejs/langchain-multiturn/src/tools/progressContext.ts` [samples/nodejs/langchain-multiturn/src/tools/progressContext.ts:13-19](), `samples/python/agent-framework/src/tools/weather_lookup.py` [samples/python/agent-framework/src/tools/weather_lookup.py:56]().

**Sources:** [samples/dotnet/Agent Framework/Tools/WeatherLookupTool.cs:140-152](), [samples/nodejs/langchain-multiturn/src/tools/progressContext.ts:4-19](), [samples/python/agent-framework/src/tools/weather_lookup.py:56-61]()

---

## 5. Agent Orchestration Patterns

Different frameworks manage conversational state and session history using distinct architectural primitives:

| Framework | Language | Session / State Primitive | History / Checkpointer | Implementation Reference |
|---|---|---|---|---|
| **Agent Framework** | .NET | `AgentSession` | `GetConversationThread` | `WeatherAgent` [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:72]() |
| **Agent Framework** | Python | `AgentSession` | `InMemoryHistoryProvider` + `CompactionProvider` | `WEATHER_AGENT` [samples/python/agent-framework/src/agent.py:81-90]() |
| **LangGraph** | Node.js | `MemorySaver` | `boundedHistoryMiddleware` | `weatherForecastAgent` [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:167-188]() |

**Sources:** [samples/dotnet/Agent Framework/Agent/WeatherAgent.cs:72](), [samples/python/agent-framework/src/agent.py:81-90](), [samples/nodejs/langchain-multiturn/src/weatherAgent.ts:167-188]()

---

# Page: Activity Protocol Specification

# Activity Protocol Specification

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
- [specs/transcript/transcript.md](specs/transcript/transcript.md)
- [specs/typespec/activity.tsp](specs/typespec/activity.tsp)
- [specs/typespec/channelapi.tsp](specs/typespec/channelapi.tsp)
- [specs/typespec/tokenservice.tsp](specs/typespec/tokenservice.tsp)

</details>



## Purpose and Scope

This document specifies the Activity Protocol, card specifications, transcript schemas, bot manifests, and TypeSpec definitions used by the Microsoft 365 Agents SDK. These specifications define the application-level data structures, wire formats, and communication mechanics that govern interactions between conversational clients, channels (such as Azure Bot Service), and agent applications (`AgentApplication`). 

The technical details below bridge conceptual protocol entities to concrete codebase entities, ensuring interoperability and precise data validation across runtime environments.

Sources: `[specs/activity/protocol-activity.md:1-110]()`, `[specs/typespec/activity.tsp:1-25]()`

---

## Core Activity Protocol and Data Models

The Activity Protocol defines messages and control signals as flat JSON objects containing name/value pairs. At the heart of the SDK wire format are core models defined in TypeSpec (`[specs/typespec/activity.tsp]()`) and specified in the protocol documentation (`[specs/activity/protocol-activity.md]()`).

### Data Model Mapping

The diagram below bridges the natural language concepts of agent accounts and conversation identifiers to their corresponding TypeSpec and code entity representations (`ChannelAccount`, `ConversationAccount`, `Activity`).

Title: "Activity Protocol Natural Language to Code Entity Mapping"

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLUser["Human User / Agent Endpoint"]
        NLChannel["Chat Channel (Azure Bot Service)"]
        NLConv["Active Conversation Thread"]
    end

    subgraph "Code Entity Space"
        CA["ActivityProtocol.ChannelAccount<br/>specs/typespec/activity.tsp"]
        CO["ActivityProtocol.ConversationAccount<br/>specs/typespec/activity.tsp"]
        ACT["ActivityProtocol.Activity<br/>specs/typespec/activity.tsp"]
    end

    NLUser -->|"Maps To"| CA
    NLChannel -->|"Mastered By"| ACT
    NLConv -->|"Maps To"| CO

    CA -->|"Contained In"| ACT
    CO -->|"Contained In"| ACT
```

Sources: `[specs/activity/protocol-activity.md:100-110]`, `[specs/typespec/activity.tsp:30-160]()`

---

## Activity Types and Processing Pipeline

Activities are categorized by their `type` field, which governs the expected payload structure and routing behavior inside agent applications.

### Activity Processing Flow

Title: "Activity Processing Pipeline and Dispatch"

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User Message or Event"]
    end

    subgraph "Code Entity Space"
        HttpRx["HTTP POST /api/messages"]
        App["AgentApplication"]
        Handler["Route / Event Handler"]
    end

    UserAction -->|"Transmitted via HTTP"| HttpRx
    HttpRx -->|"Deserializes into"| App
    App -->|"Dispatches Activity"| Handler
```

Sources: `[specs/activity/protocol-activity.md:40-109]`, `[specs/typespec/activity.tsp:100-160]()`

The protocol defines several core activity types:
- `message`: Transmits textual content, markdown, structured attachments, and suggested actions.
- `conversationUpdate`: Triggered when members are added or removed (`membersAdded`, `membersRemoved`) or when topic names change.
- `endOfConversation`: Signals conversation termination with specific error codes.
- `event` / `invoke`: Programmatic event exchange and synchronous request/response handling.
- `typing`: Non-content activity signaling typing indicators.

Sources: `[specs/activity/protocol-activity.md:14-30]()`

---

## Cards Specification and Attachments

Visual interactive elements are transmitted as attachments within `message` activities (`[specs/activity/protocol-activity.md:220-225]()`). The Activity Protocol Cards specification (`[specs/activity/protocol-cards.md]()`) and Adaptive Cards (`[https://adaptivecards.io](https://adaptivecards.io)`) provide layout structures for rich UI rendering.

### Card Architecture

Title: "Card Attachments and Rendering Architecture"

```mermaid
graph TB
    subgraph "Code Entity Space"
        Msg["Activity.attachments: Attachment[]"]
        APC["Activity Protocol Cards<br/>specs/activity/protocol-cards.md"]
        AC["Adaptive Cards<br/>adaptivecards.io"]
    end

    subgraph "Natural Language Space"
        UserUI["Client User Interface"]
    end

    Msg -->|"Contains MIME Content-Type"| APC
    Msg -->|"Recommended Modern Format"| AC
    APC -->|"Renders on"| UserUI
    AC -->|"Renders on"| UserUI
```

Sources: `[specs/activity/protocol-cards.md:1-42]`, `[specs/typespec/activity.tsp:220-225]()`

---

## Transcript Schema

The Transcript schema (`[specs/transcript/transcript.md]()`) extends the Activity Protocol by logging conversational histories alongside execution tracing and debugging artifacts.

### Transcript Serialization

Transcripts represent ordered collections of `Activity` objects categorized into *transmitted* activities (sent between agents and channels) and *metadata* activities (generated during processing for tracing or logging) (`[specs/transcript/transcript.md:55-80]()`).

Sources: `[specs/transcript/transcript.md:1-80]()`

---

## Bot Manifest Schemas and TypeSpec Definitions

Bot manifests (`[specs/manifest/manifest.json]()`, `[specs/manifest/example.man]()`) and TypeSpec files (`[specs/typespec/activity.tsp]()`, `[specs/typespec/channelapi.tsp]()`) provide formal schemas for agent capabilities, authentication connections, actions, and REST operations.

### Schema Validation Architecture

Title: "Manifest and TypeSpec Validation Flow"

```mermaid
graph TB
    subgraph "Code Entity Space"
        ManifestJson["specs/manifest/manifest.json"]
        SampleMan["specs/manifest/example.man"]
        TestFile["SchemaManifestTests.ValidateSchemaTests.cs"]
        TypeSpecFiles["specs/typespec/*.tsp"]
    end

    subgraph "Validation Engine"
        NJson["NJsonSchema / Newtonsoft.Json.Schema"]
    end

    ManifestJson -->|"Defines Schema for"| SampleMan
    SampleMan -->|"Validated by"| TestFile
    TestFile -->|"Executes via"| NJson
    TypeSpecFiles -->|"Defines Wire Formats"| NJson
```

Sources: `[specs/manifest/manifest.json:1-64]`, `[specs/manifest/example.man:1-48]`, `[specs/manifest/schemas/SchemaManifestTests/ValidateSchemaTests.cs:24-110]`, `[specs/typespec/activity.tsp:1-25]()`

---

# Page: Error Handling and Troubleshooting

# Error Handling and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md](.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md](.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md)
- [AgentErrorCodes.md](AgentErrorCodes.md)
- [AgentErrorCodesJS.md](AgentErrorCodesJS.md)

</details>



This document provides a comprehensive reference for error handling, troubleshooting, and debugging in the Microsoft 365 Agents SDK across all three language implementations (.NET, JavaScript, and Python). It covers the standardized error code system, common error patterns, debugging strategies, and issue reporting procedures.

For information about development tools and debugging techniques, see [Development Tools and Debugging](#8.4). For protocol-level specifications, see [Activity Protocol Specification](#8.2).

## Purpose and Scope

The M365 Agents SDK implements a standardized error handling system across all language implementations, using numeric error codes with deep-linkable documentation. When exceptions are thrown, they include:
- A numeric error code identifying the specific error condition
- A descriptive error message with contextual details
- A deep link (via aka.ms) to detailed troubleshooting information

This system enables developers to quickly identify and resolve issues by following the error code link to specific guidance. This document serves as the central reference for all SDK error codes, their meanings, and resolution strategies.

Sources: [AgentErrorCodes.md:1-44](), [AgentErrorCodesJS.md:1-22]()

## Error Code Architecture

### Error Code Ranges by Language

The SDK uses non-overlapping numeric ranges to organize errors by language and subsystem:

| Language | Error Code Range | Subsystems |
|----------|-----------------|------------|
| Python | -60000 to -66999 | Authentication (-60000), Storage Cosmos DB (-61000), Storage Blob (-61100), Teams (-62000), Hosting (-63000), Activity (-64000), Copilot Studio (-65000), General/Validation (-66000) |
| C# | -40000 to -40100 | Authentication |
| C# | -50000 to -50100 | Builder/Hosting (Token providers, routing, streaming, OBO, agentic auth) |
| C# | -50500 to -50600 | Connector/Channel (Bot Framework connector operations) |
| C# | -90000 to -90100 | Client/Agent (Agent host configuration, discovery, communication) |
| JavaScript | -100000 to -100999 | Storage - Cosmos DB (-100000) |
| JavaScript | -110000 to -110999 | Activity Validation (-110000) |
| JavaScript | -120000 to -120999 | Hosting and Adapter (-120000) |
| JavaScript | -130000 to -130999 | Dialog Management (-130000) |
| JavaScript | -150000 to -150999 | Teams Integration (-150000) |
| JavaScript | -160000 to -160999 | Storage - Blob (-160000) |
| JavaScript | -170000 to -170999 | Slack Integration (-170000) |

Sources: [AgentErrorCodes.md:21-40](), [AgentErrorCodesJS.md:24-36]()

### Error Code Structure

```mermaid
graph LR
    Exception["ExceptionThrew"]
    ErrorCode["ErrorCodeVal<br/>e.g., -60012"]
    Message["ErrorMessageContext"]
    DeepLink["AkaMsLink<br/>aka.ms/M365AgentsErrorCodes/#-60012"]
    Documentation["AgentErrorCodesDoc<br/>Detailed Guidance"]
    
    Exception --> ErrorCode
    Exception --> Message
    Exception --> DeepLink
    DeepLink --> Documentation
    
    Documentation --> Description["DescriptionAndContext"]
    Documentation --> Fix["LikelyFixSteps"]
```

Sources: [AgentErrorCodes.md:4-19](), [AgentErrorCodesJS.md:7-21]()

### Exception Implementation Patterns

Each language implements error codes consistently but with language-specific patterns:

#### C# Error Definition Pattern

[AgentErrorCodes.md:6-9]() shows C# errors use `AgentErrorDefinition` with error code, resource string, and deep link:

```csharp
internal static readonly AgentErrorDefinition AttributeSelectorNotFound = 
    new AgentErrorDefinition(-50002, Properties.Resources.AttributeSelectorNotFound, 
    "https://aka.ms/M365AgentsErrorCodes/#-50002");
```

#### Python Error Message Pattern

[AgentErrorCodes.md:11-17]() shows Python errors use `ErrorMessage` with message template and code:

```python
ErrorMessage(
    "Failed to acquire token. {0}",
    -60012,
)
```

#### JavaScript Error Definition Pattern

[AgentErrorCodes.md:11-18]() shows JavaScript errors defined in export dictionaries with error codes and descriptions:

```typescript
export const Errors: { [key: string]: AgentErrorDefinition } = {
  MissingCosmosDbStorageOptions: {
    code: -100000,
    description: 'CosmosDbPartitionedStorageOptions is required.'
  }
}
```

Sources: [AgentErrorCodes.md:6-17](), [AgentErrorCodesJS.md:11-18]()

## Error Categories and Common Patterns

### Authentication Errors

Authentication errors occur during token acquisition, MSAL configuration, and identity authentication flows.

#### Python Authentication Errors (-60000 to -60999)

```mermaid
graph TB
    subgraph "NaturalLanguageSpaceTokenFlow"
        GetToken["MsalAuth.get_access_token()"]
        ValidateURL["Validate Resource URL"]
        AcquireToken["MSAL Token Acquisition"]
        
        GetToken --> ValidateURL
        ValidateURL --> AcquireToken
        
        ValidateURL -."-60013: Invalid Instance URL".-> ErrorInvalidURL["Invalid URL Format"]
        AcquireToken -."-60012: Failed to Acquire Token".-> ErrorAcquire["MSAL Failure"]
    end
    
    subgraph "CodeEntitySpaceOBOFlow"
        OBORequest["acquire_token_on_behalf_of()"]
        CheckAuth["Check Auth Type"]
        ExchangeToken["Token Exchange"]
        
        OBORequest --> CheckAuth
        CheckAuth --> ExchangeToken
        
        CheckAuth -."-60014: OBO Not Supported<br/>with Managed Identity".-> ErrorMI["Managed Identity<br/>Incompatible"]
        CheckAuth -."-60015: OBO Not Supported<br/>with Auth Type".-> ErrorType["Unsupported<br/>Auth Type"]
    end
    
    subgraph "AgenticAuthSpace"
        AgenticToken["get_agentic_instance_token()"]
        ValidateIDs["Validate Instance ID"]
        AcquireAgenticToken["Acquire Agent Token"]
        
        AgenticToken --> ValidateIDs
        ValidateIDs --> AcquireAgenticToken
        
        ValidateIDs -."-60017: Instance ID Required".-> ErrorNoID["Missing Instance ID"]
        AcquireAgenticToken -."-60018: Failed Agentic Token".-> ErrorAgenticFail["Token Acquisition Failed"]
    end
```

Sources: [AgentErrorCodes.md:72-185]()

#### C# Authentication Errors (-40000 to -40100)

[AgentErrorCodes.md:36]() indicates C# authentication errors cover MSAL configuration, authentication modules, connection management, and provider configuration in the -40000 to -40100 range.

Sources: [AgentErrorCodes.md:36]()

### Storage Errors

Storage errors occur during state persistence operations with Cosmos DB or Azure Blob Storage across .NET, Python, and JavaScript frameworks.

#### Cosmos DB Storage Errors (-61000 to -61999 / -100000 to -100999)

```mermaid
graph TB
    subgraph "CodeEntitySpaceCosmosConfig"
        ValidateConfig["CosmosDbPartitionedStorage()"]
        CheckConfig["CosmosDbPartitionedStorageOptions"]
        CheckEndpoint["cosmosClientOptions.endpoint"]
        CheckAuthKey["cosmosClientOptions.key"]
        CheckDatabaseID["databaseId property"]
        CheckContainerID["containerId property"]
        
        ValidateConfig --> CheckConfig
        CheckConfig --> CheckEndpoint
        CheckEndpoint --> CheckAuthKey
        CheckAuthKey --> CheckDatabaseID
        CheckDatabaseID --> CheckContainerID
        
        CheckConfig -."-100000: Options Required".-> ErrConfig
        CheckEndpoint -."-100001: Endpoint Required".-> ErrEndpoint
        CheckAuthKey -."-100002: Credentials Required".-> ErrKey
        CheckDatabaseID -."-100003: Database ID Required".-> ErrDB
        CheckContainerID -."-100004: Container ID Required".-> ErrContainer
    end
    
    subgraph "NaturalLanguageSpaceStorageOps"
        StoreOps["Storage Operations Execution"]
        ValidatePartitionKey["Validate Partition Key"]
        ExecuteOperation["Execute Cosmos Operation"]
        
        StoreOps --> ValidatePartitionKey
        ValidatePartitionKey --> ExecuteOperation
        
        ValidatePartitionKey -."-61005: Key Cannot Be Empty".-> ErrEmptyKey
        ValidatePartitionKey -."-61006: Invalid Partition Key".-> ErrPartKey
    end
```

Sources: [AgentErrorCodes.md:187-355](), [AgentErrorCodesJS.md:44-166]()

#### Blob Storage Errors (-61100 to -61199 / -160000 to -160999)

| Error Code | Error Name | Issue | Fix |
|------------|------------|-------|-----|
| -61100 / -160000 | Blob Config Required | `BlobStorageConfig` is missing | Provide valid config object |
| -61101 / -160001 | Connection String or URL Required | Neither connection string nor container URL provided | Provide either connection string or container URL with auth |
| -61102 / -160002 | Container Name Required | `container_name` not specified | Set container name (3-63 chars, lowercase) |
| -61103 / -160003 | Invalid Configuration | Conflicting configuration parameters | Review config for logical consistency |

Sources: [AgentErrorCodes.md:357-409](), [AgentErrorCodesJS.md:29]()

### Teams Integration Errors (-62000 to -62999 / -150000 to -150999)

Teams errors occur during Teams-specific operations involving channels, meetings, and participants.

```mermaid
graph TB
    subgraph "TeamsContextValidation"
        TeamsOp["TeamsOperation"]
        CheckContext["ValidateContext"]
        CheckTurnContext["TurnContext Validation"]
        CheckActivity["Activity Validation"]
        
        TeamsOp --> CheckContext
        CheckContext --> CheckTurnContext
        CheckTurnContext --> CheckActivity
        
        CheckContext -."-62002 / -150002: Context Required".-> ErrContext
        CheckTurnContext -."-62006 / -150006: TurnContext Required".-> ErrTurnCtx
        CheckActivity -."-62007 / -150007: Activity Required".-> ErrActivity
    end
    
    subgraph "TeamsResourceOps"
        ResourceOp["ResourceOperations"]
        CheckMeetingID["MeetingID Check"]
        CheckParticipantID["ParticipantID Check"]
        CheckTeamID["TeamID Check"]
        
        ResourceOp --> CheckMeetingID
        ResourceOp --> CheckParticipantID
        ResourceOp --> CheckTeamID
        
        CheckMeetingID -."-62003 / -150003".-> ErrMeeting["Meeting ID Required"]
        CheckParticipantID -."-62004 / -150004".-> ErrParticipant["Participant ID Required"]
        CheckTeamID -."-62005 / -150005".-> ErrTeam["Team ID Required"]
    end
```

Sources: [AgentErrorCodes.md:412-542](), [AgentErrorCodesJS.md:30]()

### Hosting and Adapter Errors (-63000 to -63999 / -120000 to -120999)

Hosting errors occur during agent initialization, request processing, and runtime operations.

```mermaid
graph TB
    subgraph "AgentHostingInit"
        StartAgent["start_agent_process()"]
        ValidateAdapter["Validate CloudAdapter"]
        ValidateAgentApp["Validate AgentApplication"]
        
        StartAgent --> ValidateAdapter
        ValidateAdapter --> ValidateAgentApp
        
        ValidateAdapter -."-63000 / -120000: Adapter Required".-> ErrAdapter["CloudAdapter missing"]
        ValidateAgentApp -."-63001 / -120001: Agent Application Required".-> ErrApp["AgentApplication missing"]
    end
    
    subgraph "RequestProcessingFlow"
        ProcessReq["CloudAdapter.process()"]
        ValidateRequest["Validate HTTP Request"]
        ValidateAgent["Validate Agent Instance"]
        ValidateAuth["Validate Authorization Header"]
        
        ProcessReq --> ValidateRequest
        ValidateRequest --> ValidateAgent
        ValidateAgent --> ValidateAuth
        
        ValidateRequest -."-63002 / -120002: Request Required".-> ErrReq["HTTP request missing"]
        ValidateAgent -."-63003 / -120003: Agent Required".-> ErrAgentProc["Agent instance missing"]
        ValidateAuth -."-63010 / -120010: Auth Header Required".-> ErrAuthHdr["Authorization header missing"]
    end
```

Sources: [AgentErrorCodes.md:544-761](), [AgentErrorCodesJS.md:32]()

## Agentic Identity and Configuration

The SDK implements a three-tier identity architecture for autonomous agents that requires specific configuration.

### Agentic Identity Concepts

```mermaid
graph TB
    subgraph "IdentityArchitecture"
        Blueprint["AgentIdBlueprint<br/>App Registration<br/>Business Logic Container"]
        Identity["AgentIdentity<br/>Service Principal<br/>Derived from Blueprint"]
        AgenticUser["AgenticUser<br/>Autonomous User Identity<br/>Mailbox and Chat Participation"]
        
        Blueprint --> Identity
        Identity --> AgenticUser
    end
    
    subgraph "AuthenticationTokens"
        InstanceID["AgentApplicationInstanceID"]
        InstanceToken["AgenticInstanceToken<br/>get_agentic_instance_token()"]
        UserToken["AgenticUserToken<br/>get_agentic_user_token()"]
        
        InstanceID --> InstanceToken
        InstanceToken --> UserToken
    end
    
    subgraph "ErrorCodesMapping"
        E60017["-60017: Instance ID Required"]
        E60018["-60018: Failed Instance Token"]
        E60019["-60019: Instance ID & User ID Required"]
        E60020["-60020: Failed Instance or Agent Token"]
    end
    
    Blueprint -.FICImpersonation.-> Identity
    Identity -.TokenGeneration.-> InstanceToken
    
    InstanceToken -.Error.-> E60017
    InstanceToken -.Error.-> E60018
    UserToken -.Error.-> E60019
    UserToken -.Error.-> E60020
```

Sources: [AgentErrorCodes.md:46-66]()

## Debugging Strategies

### Enabling Debug Logging

Each SDK implementation provides logging mechanisms to trace error conditions:

#### Python Logging Configuration

Configure Python logging to see detailed error traces:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Enable SDK-specific loggers
logging.getLogger('agents').setLevel(logging.DEBUG)
logging.getLogger('msal').setLevel(logging.DEBUG)
```

Sources: [AgentErrorCodes.md:1-44]()

### Common Debugging Patterns

```mermaid
graph LR
    Error["ErrorEncountered"]
    Code["ExtractErrorCode"]
    Link["FollowDeepLink"]
    Context["ReviewErrorContext"]
    Logs["CheckApplicationLogs"]
    Config["VerifyConfiguration"]
    Fix["ApplyResolutionFix"]
    
    Error --> Code
    Code --> Link
    Link --> Context
    Context --> Logs
    Logs --> Config
    Config --> Fix
```

Sources: [AgentErrorCodes.md:1-44]()

## Issue Reporting

When encountering issues not resolved by error documentation, follow the structured issue reporting process.

### Bug Report Template

Use the GitHub issue template at [.github/ISSUE_TEMPLATE/bug_report.md]():

**Required Information:**

1. **Language/Version:**
   - Language: .NET / JavaScript / Python
   - Package version: Specific SDK version
   - SDK Use: Agents Hosting / Clients / Tools

2. **Hosting Information (if applicable):**
   - Hosting type: Cloud / OnPrem
   - Deployment: AppServices, Containers (type)
   - Azure Bot Services: Yes/No
   - Client: MSTeams, WebChat, other
   - Runtime version: dotnet/node/python version

3. **Bug Description:**
   - Clear description of the issue
   - Stack trace information
   - Error codes if available

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-42]()

## Error Code Quick Reference

### JavaScript Error Code Map

| Range | Subsystem | Key Concerns |
|-------|-----------|--------------|
| -100000 to -100999 | Cosmos DB Storage | CosmosDbPartitionedStorageOptions, endpoint, key, database/container IDs |
| -110000 to -110999 | Activity Validation | Bot Framework activity validation and channel configuration |
| -120000 to -120999 | Hosting and Adapter | CloudAdapter, turn context, streaming, authentication handlers |
| -130000 to -130999 | Dialog Management | Dialog state, multi-turn contexts, checkpointing |
| -150000 to -150999 | Teams Integration | Teams meetings, channels, contexts, participants |
| -160000 to -160999 | Blob Storage | BlobStorageConfig, container configuration |
| -170000 to -170999 | Slack Integration | Slack API operations, token validation |

Sources: [AgentErrorCodesJS.md:24-36]()

---

This documentation is automatically linked from SDK exceptions via aka.ms deep links. When you encounter an error, follow the link in the exception message for specific guidance on that error code.

---

# Page: Development Tools and Debugging

# Development Tools and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [docs/enhanced-task-completion.md](docs/enhanced-task-completion.md)
- [samples/nodejs/copilotstudio-webchat-react/public/index.html](samples/nodejs/copilotstudio-webchat-react/public/index.html)
- [samples/nodejs/copilotstudio-webchat-react/scripts/ensure-settings.js](samples/nodejs/copilotstudio-webchat-react/scripts/ensure-settings.js)

</details>



This page covers the development tools, debugging techniques, and quality assurance processes available when building agents with the Microsoft 365 Agents SDK. It includes automated testing pipelines, code quality tools, VS Code workspace configurations, local development environments, build helper scripts, and experimental features such as enhanced task completion for Microsoft Copilot Studio.

For information about local development setup and hosting environments, see [Local Development](#4.2). For details about building and deploying agents, see [CI/CD and Build Pipeline](#4.3).

## Local Development Settings and Workspace Configuration

Effective local debugging and development rely on consistent editor settings, automated environment file bootstrapping, and tunnel exposure utilities.

### VS Code Workspace Settings

The repository provides pre-configured workspace settings in `.vscode/settings.json` to enforce formatting, linting on save, and JSON configuration associations.

```mermaid
graph TD
    VSCode[".vscode/settings.json"] --> CodeActions["editor.codeActionsOnSave<br/>source.fixAll.eslint: explicit"]
    VSCode --> FileAssociations["files.associations<br/>appsettings*.json: jsonc"]
    
    CodeActions --> ESLint["Automatic ESLint Fixes"]
    FileAssociations --> JSONComments["JSON with Comments Support"]
```

Sources: [.vscode/settings.json:1-7]()

### Build and Environment Scripting

Samples such as the Copilot Studio React webchat integrate build preparation scripts to guarantee that required configuration files exist prior to compilation, preventing missing module errors during local builds or continuous integration runs.

```mermaid
graph LR
    BuildInit["npm run build"] --> EnsureScript["samples/nodejs/copilotstudio-webchat-react/scripts/ensure-settings.js"]
    EnsureScript --> CheckSettings["fs.existsSync(settings.js)"]
    CheckSettings -- "Exists" --> Exit0["Exit 0 (Proceed)"]
    CheckSettings -- "Missing" --> CheckExample["fs.existsSync(settings.EXAMPLE.js)"]
    CheckExample -- "Found" --> CopyFile["Copy EXAMPLE to settings.js"]
    CheckExample -- "Missing" --> Exit1["Exit 1 (Error)"]
```

Sources: [samples/nodejs/copilotstudio-webchat-react/scripts/ensure-settings.js:1-24]()

Sources: [.vscode/settings.json:1-7](), [samples/nodejs/copilotstudio-webchat-react/scripts/ensure-settings.js:1-24]()

## Enhanced Task Completion for Copilot Studio

Enhanced task completion is an experimental preview feature for Microsoft Copilot Studio that allows agents to handle complex multi-step tasks dynamically rather than following rigid, predefined plans.

### Capabilities and Behavior

Standard generative orchestration selects tools upfront, prompts for missing parameters sequentially, and yields a single execution response. Enhanced task completion modifies this data flow:

```mermaid
graph TD
    UserQuery["User Request"] --> AgentOrchestrator["Copilot Studio Orchestrator<br/>(Enhanced Task Completion Enabled)"]
    
    AgentOrchestrator --> Clarify["Ask Clarifying Questions<br/>(Gather multiple missing inputs)"]
    Clarify --> ToolEval["Evaluate Tool Dependencies"]
    
    ToolEval --> ParallelTools["Parallel Tool Calls<br/>(Independent tools)"]
    ToolEval --> SequentialTools["Sequential Tool Chaining<br/>(Output fed to next tool)"]
    
    ParallelTools --> AdaptivePlan["Adapt Plan Dynamically"]
    SequentialTools --> AdaptivePlan
    
    AdaptivePlan -- "Error Encountered" --> GracefulRetry["Intelligent Retry / Alternative Tool"]
    AdaptivePlan -- "Success" --> FinalResponse["Synthesize Natural Response"]
    GracefulRetry --> FinalResponse
```

Key runtime behaviors include:
- **Clarifying Questions**: Prompts users for multiple parameters simultaneously before execution.
- **Dynamic Plan Adaptation**: Adjusts tool selection based on intermediate results.
- **Tool Chaining and Parallelism**: Feeds one tool's output into another or executes independent tools concurrently.
- **Error Recovery**: Retries failed calls or routes to fallback tools automatically.

Sources: [docs/enhanced-task-completion.md:1-24]()

### Test Experience and Observability

When enhanced task completion is active, the testing panel combines activity maps and test chat into a unified view. Tool executions appear inline with expandable inspection nodes:

| Test Panel Element | Inspection Data |
|---|---|
| **Parameters** | Raw inputs transmitted to the tool invocation |
| **Result** | Output payload returned by the executed tool |
| **Detailed Reasoning** | Toggleable reasoning trace via the top menu (`...` -> *Show detailed reasoning when testing*) |

Sources: [docs/enhanced-task-completion.md:63-74]()

### Current Limitations, Unsupported Features, and Risks

Because this feature is experimental, several platform capabilities are unavailable when it is enabled:
- Topics, topic triggers (`On message received`), knowledge/orchestration settings.
- Content moderation levels, child agents, message passthrough, and conversation history sharing.
- External agents (Foundry, M365 SDK, A2A protocol) and additional languages.
- Advanced input configurations, overrides, and end-user confirmation prompts before tool execution.

**Security Risk (XPIA)**: Due to multi-step autonomous planning, there is an increased risk of cross-prompt injection attacks (XPIA). Mitigate this by limiting available tools to minimum required scopes, avoiding irreversible or high-impact actions, and monitoring tool observability traces during testing.

Sources: [docs/enhanced-task-completion.md:25-61](), [docs/enhanced-task-completion.md:75-83]()

Sources: [docs/enhanced-task-completion.md:1-83]()

## CI/CD Pipeline and Automated Testing

The Microsoft 365 Agents SDK includes a continuous integration and deployment pipeline that validates code quality and builds sample applications across multiple runtimes.

### GitHub Actions Workflow

The primary CI/CD pipeline is defined in the `cd-samples` workflow, executing on pull requests and manual dispatches.

```mermaid
graph TD
    PR["Pull Request to main"] --> Trigger["cd-samples workflow"]
    Manual["workflow_dispatch"] --> Trigger
    
    Trigger --> Checkout["actions/checkout@v4"]
    Checkout --> NodeSetup["setup-node@v4<br/>Node.js 22"]
    NodeSetup --> NodeInstall["npm ci<br/>Install dependencies"]
    
    NodeInstall --> DotNetBuild["dotnet build<br/>./samples/dotnet"]
    NodeInstall --> Lint["npm run lint<br/>neostandard"]
    
    DotNetBuild --> NodeBuilds["Node.js Sample Builds"]
    Lint --> NodeBuilds
    
    NodeBuilds --> CopilotStudioClient["copilotstudio-client<br/>npm ci && npm run build"]
    NodeBuilds --> WebchatReact["copilotstudio-webchat-react<br/>npm ci && npm run build"]
    NodeBuilds --> Quickstart["quickstart<br/>npm ci && npm run build"]
    NodeBuilds --> Cards["cards<br/>npm ci && npm run build"]
    NodeBuilds --> CopilotStudioSkill["copilotstudio-skill<br/>npm ci && npm run build"]
    NodeBuilds --> LangChain["langchain-multiturn<br/>npm ci && npm run build"]
    NodeBuilds --> Streaming["azure-ai-streaming<br/>npm ci && npm run build"]
    NodeBuilds --> AutoSignIn["auto-signin<br/>npm ci && npm run build"]
    NodeBuilds --> OBO["obo-authorization<br/>npm ci && npm run build"]
```

Sources: [.github/workflows/cd-samples.yml:1-86]()

## Code Quality and Linting

The SDK enforces code quality through automated linting using the `neostandard` configuration, which provides TypeScript-aware rules.

```mermaid
graph LR
    ESLintConfig["eslint.config.js"] --> NeoStandard["neostandard"]
    NeoStandard --> TypeScript["TypeScript Support<br/>ts: true"]
    NeoStandard --> Ignores["Ignore Patterns<br/>node_modules<br/>**/dist/**"]
    
    TypeScript --> LintRun["npm run lint"]
    Ignores --> LintRun
    LintRun --> Pipeline["CI/CD Pipeline"]
```

Sources: [eslint.config.js:1-3](), [.github/workflows/cd-samples.yml:30-31]()

## Issue Reporting and Bug Tracking

Structured issue templates facilitate bug reporting and feature requests.

```mermaid
graph TB
    BugReport["Bug Report Template"] --> LanguageVersion["Language/Version Info<br/>Package version<br/>SDK Use type"]
    BugReport --> HostingInfo["Hosting Configuration<br/>Cloud/OnPrem<br/>AppServices/Containers<br/>Azure Bot Services"]
    BugReport --> ClientInfo["Client Information<br/>MSTeams<br/>WebChat<br/>Runtime versions"]
    
    LanguageVersion --> Description["Bug Description<br/>Stack traces<br/>Clear problem statement"]
    HostingInfo --> Reproduction["Reproduction Steps<br/>Code snippets<br/>Channel type<br/>Special configuration"]
    ClientInfo --> Expected["Expected Behavior<br/>Screenshots<br/>Additional context"]
    
    Description --> CopilotStudioNote["Copilot Studio Issues<br/>Simplified solution required<br/>Support ticket alternative"]
    Reproduction --> CopilotStudioNote
    Expected --> CopilotStudioNote
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-42](), [.github/ISSUE_TEMPLATE/feature-request-for-agent-sdk.md:1-20](), [.github/ISSUE_TEMPLATE/activity-protocol-spec-change-request.md:1-14]()

---

# Page: Agent Plugins and Skills

# Agent Plugins and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [agent-plugins/CONTRIBUTING.md](agent-plugins/CONTRIBUTING.md)
- [agent-plugins/README.md](agent-plugins/README.md)
- [agent-plugins/agents-for-js/plugin.json](agent-plugins/agents-for-js/plugin.json)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-typescript/references/cards.md](agent-plugins/agents-for-js/skills/agents-sdk-typescript/references/cards.md)
- [agent-plugins/agents-for-net/.claude-plugin/plugin.json](agent-plugins/agents-for-net/.claude-plugin/plugin.json)
- [agent-plugins/agents-for-net/plugin.json](agent-plugins/agents-for-net/plugin.json)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-debugging/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet-debugging/SKILL.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/references/cards.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet/references/cards.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/references/streaming.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet/references/streaming.md)
- [agent-plugins/agents-for-python/.claude-plugin/plugin.json](agent-plugins/agents-for-python/.claude-plugin/plugin.json)
- [agent-plugins/agents-for-python/plugin.json](agent-plugins/agents-for-python/plugin.json)
- [agent-plugins/agents-sdk-common/plugin.json](agent-plugins/agents-sdk-common/plugin.json)

</details>



## Purpose and Scope

This page covers the agent-plugins marketplace provided by the Microsoft 365 Agents SDK repository. The marketplace provides AI coding assistant plugins (such as Claude Code and GitHub Copilot CLI plugins) containing contextual `SKILL.md` guides for .NET, JavaScript/TypeScript, and Python. These plugins load SDK documentation, debugging workflows, OpenTelemetry instrumentation steps, and provisioning procedures into the AI's context when working on relevant source code.

For detailed migration guidance and mapping references when upgrading legacy codebases (such as transitioning Bot Framework .NET bots or `ActivityHandler` instances to the modern `AgentApplication` pattern), see [Migration Skills (Bot Framework → Agents SDK)](#8.5.1).

Sources:
- `agent-plugins/README.md:1-113` [agent-plugins/README.md:1-112]()
- `.claude-plugin/marketplace.json:1-33` [.claude-plugin/marketplace.json:1-33]()

---

## 1. Marketplace Architecture and Registry

The agent marketplace is defined at the repository root via `.claude-plugin/marketplace.json`, which acts as the central plugin registry pointing to individual language and shared plugin folders [/.claude-plugin/marketplace.json:1-33](), [agent-plugins/CONTRIBUTING.md:7-22](). Each plugin contains metadata manifests (`plugin.json`) and a `skills/` directory housing individual capability packages [agent-plugins/CONTRIBUTING.md:7-22]().

```mermaid
graph TD
    Marketplace[""marketplace.json (Registry)""] --> Common[""agents-sdk-common (Shared)""]
    Marketplace --> JS[""agents-for-js (TypeScript/JS)""]
    Marketplace --> Net[""agents-for-net (.NET/C#)""]
    Marketplace --> Python[""agents-for-python (Python)""]
    
    Common --> Prov[""agents-sdk-provision (SKILL.md)""]
    JS --> TsSkill[""agents-sdk-typescript (SKILL.md)""]
    Net --> NetSkill[""agents-sdk-dotnet (SKILL.md)""]
    Python --> PySkill[""agents-sdk-python-otel (SKILL.md)""]

    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```

*Figure 1: Marketplace registry mapping to language plugins and their corresponding `SKILL.md` entities.*

Sources:
- `.claude-plugin/marketplace.json:1-33` [.claude-plugin/marketplace.json:1-33]()
- `agent-plugins/CONTRIBUTING.md:7-22` [agent-plugins/CONTRIBUTING.md:7-22]()

---

## 2. Language-Specific Plugins and Skills

The marketplace divides assistance into distinct language plug-ins. Each plugin provides targeted `SKILL.md` files that activate based on file imports, project configuration files, or user prompts [agent-plugins/README.md:1-56]().

```mermaid
graph TD
    UserQuery[""Natural Language Prompt / Code Import""] --> Evaluator[""AI Assistant Context Engine""]
    Evaluator --> MatchNet[""Import Microsoft.Agents.Hosting.AspNetCore""]
    Evaluator --> MatchJS[""Import @microsoft/agents-hosting""]
    
    MatchNet --> NetSkillFile[""agents-sdk-dotnet/SKILL.md""]
    MatchJS --> JsSkillFile[""agents-sdk-typescript/SKILL.md""]

    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```

*Figure 2: Activation path linking code imports and prompts to specific language skill files (`SKILL.md`).*

### Available Language Plugins

| Plugin Name | Target Ecosystem | Key Skills Included |
| :--- | :--- | :--- |
| `agents-sdk-common` | All Languages | `agents-sdk-provision` [agent-plugins/README.md:9-16]() |
| `agents-for-net` | C# / .NET 8+ | `agents-sdk-dotnet`, `agents-sdk-dotnet-debugging`, `agents-sdk-dotnet-otel`, `agents-sdk-to-prod`, `bf-to-agents-sdk-dotnet-migration`, `agents-sdk-dotnet-activityhandler-migration` [agent-plugins/README.md:43-55]() |
| `agents-for-js` | TypeScript / JavaScript | `agents-sdk-typescript`, `agents-sdk-typescript-debugging`, `agents-sdk-typescript-otel`, `agents-sdk-to-prod` [agent-plugins/README.md:19-29]() |
| `agents-for-python` | Python | `agents-sdk-python-otel`, `agents-sdk-to-prod` [agent-plugins/README.md:32-40]() |

Sources:
- `agent-plugins/README.md:1-56` [agent-plugins/README.md:1-56]()

---

## 3. Skill Categories and Capabilities

Skills inside the marketplace encapsulate focused domains of the Microsoft Agents SDK. They utilize YAML frontmatter description triggers to automatically load technical parameters into the AI assistant's context [agent-plugins/README.md:106-111]().

- **SDK Usage & Configuration**: Guides developers on package dependencies, `appsettings.json` or `.env` configuration structures (such as modern `connections__` and `connectionsMap__` schemas), and initializing `AgentApplication` routing [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:1-101](), [agent-plugins/agents-for-js/skills/agents-sdk-typescript/SKILL.md:1-87]().
- **Debugging & Troubleshooting**: Outlines structured diagnostics checklists, environment variable validation (`--env-file`, double-underscore separators), and verbose `DEBUG` namespaces (`agents:authorization:*`, `agents:cloud-adapter`) [agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md:1-98]().
- **OpenTelemetry & Observability**: Details configuring OTLP exporters, metrics, traces, and integration with the Aspire Dashboard across .NET, Node.js, and Python [agent-plugins/README.md:27-52]().
- **Production Readiness (`agents-sdk-to-prod`)**: Provides hardening guidelines, security validation checklists, and deployment assessments.

Sources:
- `agent-plugins/README.md:106-111` [agent-plugins/README.md:106-111]()
- `agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:1-101` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet/SKILL.md:1-101]()
- `agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md:1-98` [agent-plugins/agents-for-js/skills/agents-sdk-typescript-debugging/SKILL.md:1-98]()

---

## 4. Contributing and Marketplace Management

Adding or updating skills requires no compilation step [agent-plugins/CONTRIBUTING.md:55-58](). Skills are auto-discovered from language-specific `skills/` subdirectories via `plugin.json` configurations [agent-plugins/CONTRIBUTING.md:25-51]().

1. **Create Skill Directory**: Place a new folder under the appropriate plugin's `skills/` path [agent-plugins/CONTRIBUTING.md:25-31]().
2. **Author `SKILL.md`**: Include a YAML frontmatter block defining a precise `name` and trigger `description` [agent-plugins/CONTRIBUTING.md:33-44]().
3. **Register Plugins**: For entirely new plugins, update `/.claude-plugin/marketplace.json` and document the capabilities in `agent-plugins/README.md` [agent-plugins/CONTRIBUTING.md:62-111]().

Sources:
- `agent-plugins/CONTRIBUTING.md:1-117` [agent-plugins/CONTRIBUTING.md:1-116]()

---

## 5. Migration Skills (Bot Framework → Agents SDK)

For specialized migration workflows, mapping references, and legacy bot framework code updates, see the child documentation page:
- **[Migration Skills (Bot Framework → Agents SDK)](#8.5.1)** — Covers `bf-to-agents-sdk-dotnet-migration` and `agents-sdk-dotnet-activityhandler-migration` guidelines for .NET and TypeScript.

Sources:
- `agent-plugins/README.md:52-55` [agent-plugins/README.md:52-55]()

---

# Page: Migration Skills (Bot Framework → Agents SDK)

# Migration Skills (Bot Framework → Agents SDK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md](agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md)
- [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md](agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md)
- [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md](agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md)
- [agent-plugins/agents-sdk-common/.claude-plugin/plugin.json](agent-plugins/agents-sdk-common/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page provides technical documentation for migrating bots and agents from the legacy Microsoft Bot Framework SDK (`Microsoft.Bot.*` in .NET, `botbuilder` in JavaScript/TypeScript) to the modern Microsoft 365 Agents SDK (`Microsoft.Agents.*` and `@microsoft/agents-*`). It details the automated migration skills, package mapping references, namespace conversions, compatibility layers (`ActivityHandler` and `TeamsActivityHandler`), and upgrades to `AgentApplication` routing across both .NET and Node.js/TypeScript environments.

---

## 1. .NET Migration Pathway (`bf-to-agents-sdk-dotnet-migration`)

The .NET migration process transitions projects dependent on `Microsoft.Bot.Builder` to the Agents SDK. By default, migrations utilize a compatibility layer (`ActivityHandler` and `TeamsActivityHandler` in compat namespaces) to preserve existing class structures with minimal code changes.

### Package Replacements (.NET)

| Remove (Bot Framework) | Add (Agents SDK) |
|------------------------|------------------|
| `Microsoft.Bot.Builder.Integration.AspNet.Core` | `Microsoft.Agents.Hosting.AspNetCore` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Builder` | `Microsoft.Agents.Builder` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Builder.Teams` | `Microsoft.Agents.Extensions.Teams` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Builder.Dialogs` | `Microsoft.Agents.Builder.Dialogs` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Connector` | `Microsoft.Agents.Connector` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Connector.Authentication` / MSAL auth | `Microsoft.Agents.Authentication.Msal` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |

### Deprecated Packages Without Equivalents

Several Bot Framework packages have no equivalent in the Agents SDK and must be removed from `.csproj` files. Code utilizing these packages will generate build errors and is considered out-of-scope for the migration:
- `Microsoft.Bot.Builder.AI.Luis`, `Microsoft.Bot.Builder.AI.Orchestrator`, `Microsoft.Bot.Builder.AI.QnA` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:46-63]()
- `Microsoft.Bot.Builder.Dialogs.Adaptive`, `AdaptiveExpressions` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:46-63]()
- `Microsoft.Bot.Connector.Streaming`, `Microsoft.Bot.Streaming` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:46-63]()

### Namespace Mappings (.NET)

| Old Namespace | New Namespace / Status |
|---------------|-------------------------|
| `Microsoft.Bot.Builder` | `Microsoft.Agents.Builder` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Builder` (`ActivityHandler`) | `Microsoft.Agents.Builder.Compat` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Builder.Teams` (`TeamsActivityHandler`) | `Microsoft.Agents.Extensions.Teams.Compat` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Schema` | `Microsoft.Agents.Core.Models` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Builder.TraceExtensions` | Removed (`TraceActivityAsync` is built into `ITurnContext`) [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |

Sources: `agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:1-162` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:1-162]()

---

## 2. .NET Modernization: `ActivityHandler` to `AgentApplication`

Once a project successfully compiles using the `ActivityHandler` compat layer, it can be upgraded to the modern `AgentApplication` routing architecture using the `agents-sdk-dotnet-activityhandler-migration` skill [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:1-122]().

### Handler Mapping Reference

| ActivityHandler Override | AgentApplication Registration |
|--------------------------|-------------------------------|
| `OnMessageActivityAsync` | `OnActivity(ActivityTypes.Message, handler, rank: RouteRank.Last)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |
| `OnMembersAddedAsync` | `OnConversationUpdate(ConversationUpdateEvents.MembersAdded, handler)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |
| `OnInvokeActivityAsync` (adaptiveCard/action) | `AdaptiveCards.OnActionExecute(verb, handler)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |
| `OnTurnAsync` | `OnBeforeTurn(handler)` / `OnAfterTurn(handler)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |

### Adaptive Card Actions Migration

When migrating `adaptiveCard/action` invoke methods from `OnInvokeActivityAsync` switches to `AgentApplication`, handlers register per-verb callbacks:

```csharp
// Modern AgentApplication registration for Adaptive Card actions
public MyBot(AgentApplicationOptions options) : base(options)
{
    AdaptiveCards.OnActionExecute("approve", OnApproveAsync);
}

private Task<AdaptiveCardInvokeResponse> OnApproveAsync(
    ITurnContext turnContext, ITurnState turnState, object data, CancellationToken ct)
{
    var actionData = ProtocolJsonSerializer.ToObject<MyDataModel>(data);
    return Task.FromResult(new AdaptiveCardInvokeResponse
    {
        StatusCode = 200,
        Type = "application/vnd.microsoft.card.adaptive",
        Value = BuildCard(actionData)
    });
}
```
[agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:56-103]()

Sources: `agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:1-122` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:1-122]()

---

## 3. TypeScript/JavaScript Migration Pathway (`bf-to-agents-sdk-typescript-migration`)

The Node.js migration skill assesses and categorizes symbols into four distinct migration tiers: **Direct**, **Rewrite**, **Decision**, and **Unsupported** [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md:1-62]().

### Package Mapping Reference (TypeScript)

| Status | Bot Framework Package | Agents SDK Target Package |
|--------|-----------------------|---------------------------|
| Direct | `botbuilder`, `botbuilder-core` | `@microsoft/agents-hosting` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | `botframework-schema` | `@microsoft/agents-activity` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | `botbuilder-dialogs` | `@microsoft/agents-hosting-dialogs` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | Cosmos DB (`botbuilder-azure`) | `@microsoft/agents-hosting-storage-cosmos` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | Manual HTTP hosting | `@microsoft/agents-hosting-express` + `express` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |

### Handler Transformation Example

```ts
// Before (Bot Framework ActivityHandler)
export class EchoBot extends ActivityHandler {
  constructor () {
    super()
    this.onMessage(async (context, next) => {
      await context.sendActivity(`You said: ${context.activity.text}`)
      await next()
    })
  }
}

// After (Agents SDK AgentApplication)
export class EchoBot extends AgentApplication<TurnState> {
  constructor () {
    super()
    this.onActivity('message', async (context, state) => {
      await context.sendActivity(`You said: ${context.activity.text}`)
    }, [], RouteRank.Last)
  }
}
```
[agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:24-45]()

Sources: `agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md:1-62` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md:1-62](), `agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:1-199` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:1-198]()

---

## 4. Architecture and Migration System Mapping

The following diagrams bridge natural language migration concepts to actual codebase entities across both language stacks.

### .NET Migration Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["BotFramework Project"]
        B["AspNet Hosting Extension"]
        C["Activity Router"]
    end

    subgraph "Code Entity Space (.NET)"
        D["Microsoft.Bot.Builder.Integration.AspNet.Core"] -->|"Replaced By"| E["Microsoft.Agents.Hosting.AspNetCore"]
        F["ActivityHandler"] -->|"Compat Layer"| G["Microsoft.Agents.Builder.Compat"]
        F -->|"Modernized To"| H["AgentApplication"]
        I["Program.cs"] -->|"Registers via"| J["builder.AddAgent<MyBot>()"]
        K["MemoryStorage"] -->|"Provided by"| L["Microsoft.Agents.Storage"]
    end

    A -.-> D
    B -.-> E
    C -.-> F

    classDef default stroke:#000,fill:none;
```
*Figure 1: Mapping natural migration goals to .NET package namespaces and hosting classes.*

Sources: `agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:29-162` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:29-162](), `agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:34-122` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:34-122]()

### TypeScript Migration Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        M["Legacy Node Bot"]
        N["Express HTTP Server"]
        O["Dialog & State Management"]
    end

    subgraph "Code Entity Space (TypeScript)"
        P["botbuilder"] -->|"Direct Map"| Q["@microsoft/agents-hosting"]
        R["botframework-schema"] -->|"Direct Map"| S["@microsoft/agents-activity"]
        T["botbuilder-dialogs"] -->|"Direct Map"| U["@microsoft/agents-hosting-dialogs"]
        V["ActivityHandler"] -->|"Rewrite To"| W["AgentApplication<TurnState>"]
        X["startServer()"] -->|"Hosted via"| Y["@microsoft/agents-hosting-express"]
    end

    M -.-> P
    N -.-> X
    O -.-> T

    classDef default stroke:#000,fill:none;
```
*Figure 2: Mapping natural Node.js migration concepts to `@microsoft/agents-*` package exports.*

Sources: `agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-111` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-111]()

---

# Page: Teams Sample Sync Automation

# Teams Sample Sync Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-teams-dotnet-samples.yml](.github/workflows/sync-teams-dotnet-samples.yml)
- [agent-plugins/agents-for-net/skills/teams-sdk-to-agents-sdk-dotnet-migration/SKILL.md](agent-plugins/agents-for-net/skills/teams-sdk-to-agents-sdk-dotnet-migration/SKILL.md)
- [automation/teams-sample-sync/README.md](automation/teams-sample-sync/README.md)
- [automation/teams-sample-sync/config/targets.yml](automation/teams-sample-sync/config/targets.yml)
- [automation/teams-sample-sync/package-lock.json](automation/teams-sample-sync/package-lock.json)
- [automation/teams-sample-sync/package.json](automation/teams-sample-sync/package.json)
- [automation/teams-sample-sync/src/agent-runner.ts](automation/teams-sample-sync/src/agent-runner.ts)
- [automation/teams-sample-sync/src/agent-tools.ts](automation/teams-sample-sync/src/agent-tools.ts)
- [automation/teams-sample-sync/src/cli.ts](automation/teams-sample-sync/src/cli.ts)
- [automation/teams-sample-sync/src/config.ts](automation/teams-sample-sync/src/config.ts)
- [automation/teams-sample-sync/src/context.ts](automation/teams-sample-sync/src/context.ts)
- [automation/teams-sample-sync/src/git.ts](automation/teams-sample-sync/src/git.ts)
- [automation/teams-sample-sync/src/guard.ts](automation/teams-sample-sync/src/guard.ts)
- [automation/teams-sample-sync/src/plan.ts](automation/teams-sample-sync/src/plan.ts)
- [automation/teams-sample-sync/src/publish-pr.ts](automation/teams-sample-sync/src/publish-pr.ts)
- [automation/teams-sample-sync/src/report.ts](automation/teams-sample-sync/src/report.ts)
- [automation/teams-sample-sync/src/state.ts](automation/teams-sample-sync/src/state.ts)
- [automation/teams-sample-sync/src/sync-session.ts](automation/teams-sample-sync/src/sync-session.ts)
- [automation/teams-sample-sync/src/validate.ts](automation/teams-sample-sync/src/validate.ts)
- [automation/teams-sample-sync/tests/unit/migration-session.test.ts](automation/teams-sample-sync/tests/unit/migration-session.test.ts)
- [automation/teams-sample-sync/tests/unit/publish-pr.test.ts](automation/teams-sample-sync/tests/unit/publish-pr.test.ts)
- [automation/teams-sample-sync/tests/unit/report.test.ts](automation/teams-sample-sync/tests/unit/report.test.ts)
- [automation/teams-sample-sync/tests/unit/validation-path.test.ts](automation/teams-sample-sync/tests/unit/validation-path.test.ts)
- [automation/teams-sample-sync/tests/unit/workflow-config.test.ts](automation/teams-sample-sync/tests/unit/workflow-config.test.ts)
- [samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs](samples/dotnet/teams/agent-targeted-messages/AgentTargetedMessagesAgent.cs)
- [samples/dotnet/teams/agent-targeted-messages/README.md](samples/dotnet/teams/agent-targeted-messages/README.md)
- [samples/dotnet/teams/bot-ai-messages/README.md](samples/dotnet/teams/bot-ai-messages/README.md)
- [samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs](samples/dotnet/teams/bot-attachments/BotAttachmentsAgent.cs)
- [samples/dotnet/teams/bot-attachments/README.md](samples/dotnet/teams/bot-attachments/README.md)
- [samples/dotnet/teams/bot-cards/README.md](samples/dotnet/teams/bot-cards/README.md)

</details>



## Purpose and Scope

The `automation/teams-sample-sync` CLI and its associated GitHub Actions workflow automate the weekly synchronization of upstream Microsoft Teams .NET samples from `OfficeDev/Microsoft-Teams-Samples` into their corresponding Microsoft 365 Agents SDK implementations inside the `Agents` repository. 

The system enforces a strict security boundary by decoupling untrusted AI generation (which operates with Copilot access but zero repository-write credentials) from deterministic validation, patch verification, and automated pull request publishing (which run with repository-write access but without AI generation capabilities).

Sources: `[automation/teams-sample-sync/README.md:1-45]`, `[.github/workflows/sync-teams-dotnet-samples.yml:1-32]()`

---

## Workflow Architecture and GitHub Actions

The end-to-end automation is orchestrated via a three-job GitHub Actions pipeline defined in `.github/workflows/sync-teams-dotnet-samples.yml`. The workflow runs on a weekly schedule (Sunday at `00:00 UTC`) or via manual `workflow_dispatch` triggers allowing operators to select a specific sample or all samples [.github/workflows/sync-teams-dotnet-samples.yml:3-27]().

```mermaid
graph TD
    A["Trigger Schedule/Manual"] --> B["Plan Job"]
    B --> C["Migrate Job"]
    C --> D["Publish Job"]
    B -.->|"outputs matrix & baseSha"| C
    C -.->|"uploads artifacts"| D
```
Sources: `[.github/workflows/sync-workflows...]()`, `[.github/workflows/sync-teams-dotnet-samples.yml:32-174]()`

The pipeline stages consist of:
1. **`plan`**: Checks out the repository and the upstream `OfficeDev/Microsoft-Teams-Samples` repository, compiles the TypeScript CLI located at `automation/teams-sample-sync`, and executes `node dist/cli.js plan` to compute a deterministic execution matrix based on upstream commit hashes and configuration digests `[.github/workflows/sync-teams-dotnet-samples.yml:33-73]()`.
2. **`migrate`**: Runs inside a job matrix keyed by sample name. It executes the Copilot agent migration session, validates the resulting changes locally, runs builds/tests, and produces an isolated artifact bundle containing the patch and diagnostic summaries `[.github/workflows/sync-teams-dotnet-samples.yml:74-135]()`.
3. **`publish`**: Downloads the migration artifacts, verifies that the patch meets all publishable criteria, and calls `publish-pr` to create or update draft pull requests against the repository `[.github/workflows/sync-teams-dotnet-samples.yml:136-174]()`.

Sources: `[.github/workflows/sync-teams-dotnet-samples.yml:32-174]()`, `[automation/teams-sample-sync/README.md:1-25]()`

---

## CLI Entry Point and Argument Parsing

The synchronization CLI entry point is defined in `automation/teams-sample-sync/src/cli.ts`. It parses strict command-line options via `parseArgs` and dispatches commands such as `plan`, `migrate`, `verify-patch`, and `publish-pr`.

```mermaid
graph TD
    CLI["cli.ts Entry Point"] -->|parseArgs| PARAMS["Option Validation"]
    PARAMS -->|migrate| MIG["migrateCandidate()"]
    PARAMS -->|plan| PLN["createPlan()"]
    MIG -->|readContext| CTX["createContext()"]
    MIG -->|runSession| SES["runMigrationSession()"]
    MIG -->|validate| VAL["validateSample()"]
```
Sources: `[automation/teams-sample-sync/src/cli.ts:1-125]()`

The `migrateCandidate` function loads the frozen plan, validates that upstream component digests and Copilot configuration remain unaltered since planning, initializes a structured JSON sync result file (`sync-result.json`), and sets up a `ToolHost` context for the agent runner `[automation/teams-sample-sync/src/cli.ts:95-175]()`.

Sources: `[automation/teams-sample-sync/src/cli.ts:1-175]()`

---

## Frozen-Plan Migration Sessions and Self-Audit

The core migration logic in `automation/teams-sample-sync/src/sync-session.ts` governs the interaction protocol between the automation harness and the Copilot implementation agent.

```mermaid
graph TD
    NL_Plan["Natural Language: Planning Phase"] -->|invokes| Code_Plan["runMigrationSession()"]
    NL_Audit["Natural Language: Self-Audit & Outcome"] -->|parsed by| Code_Audit["outcomeFromSelfAudit()"]
    NL_Repair["Natural Language: Validation Repair Turn"] -->|invoked when| Code_Val["assertFullValidation() fails"]

    subclassCode["Code Entity Space"]
    class Code_Plan,Code_Audit,Code_Val subclassCode
```
Sources: `[automation/teams-sample-sync/src/sync-session.ts:1-163]()`

### Session Lifecycle
1. **Planning**: The session is invoked in planning-only mode (`options.session.send`). It reads the source context file, inspects the upstream sample, and returns a Markdown migration specification headed with `## Migration plan` `[automation/teams-sample-sync/src/sync-session.ts:140-163]()`.
2. **Execution & Write Confinement**: Once the plan is hashed and frozen, write access is enabled (`options.session.setWriteAccess(true)`), and the agent implements the migration using available skills `[automation/teams-sample-sync/src/sync-session.ts:83-138]`.
3. **Self-Audit**: The agent must return a terminal Markdown response headed with `## Self-audit` containing an explicit `Outcome: changed` or `Outcome: no changes required` line `[automation/teams-sample-sync/src/sync-session.ts:50-72]()`.
4. **Deterministic Repair**: If validation fails, the harness allows exactly one repair turn passing the structured error messages back to the agent session before re-running validation `[automation/teams-sample-sync/src/sync-session.ts:83-138]()`.

Sources: `[automation/teams-sample-sync/src/sync-session.ts:1-294]`, `[automation/teams-sample-sync/tests/unit/migration-session.test.ts:58-102]()`

---

## Validation Engine and Manifest Verification

Sample validation is handled by `automation/teams-sample-sync/src/validate.ts` and tested via `automation/teams-sample-sync/tests/unit/validation-path.test.ts`.

```mermaid
graph TD
    NL_Val["Natural Language: Validation Expectations"] -->|verified by| Code_Validate["validateSample()"]
    NL_Manifest["Natural Language: Teams Manifest Claims"] -->|checked by| Code_Manifest["checkManifest()"]
    NL_Restore["Natural Language: NuGet Package Restore"] -->|executed by| Code_Restore["checkRestoredPackages()"]

    subclassCode["Code Entity Space"]
    class Code_Validate,Code_Manifest,Code_Restore subclassCode
```
Sources: `[automation/teams-sample-sync/src/validate.ts:1-200]`, `[automation/teams-sample-sync/tests/unit/validation-path.test.ts:21-131]()`

### Validation Checks
* **Project Check (`checkProject`)**: Verifies project files (`.csproj`), target frameworks, and required SDK package references (`Microsoft.Agents.Hosting.AspNetCore`, `Microsoft.Agents.Extensions.MSTeams`, etc.) `[automation/teams-sample-sync/tests/unit/validation-path.test.ts:32-53]()`.
* **Package Restoration (`checkRestoredPackages`)**: Purges stale `project.assets.json` build artifacts, invokes `dotnet restore`, and validates that resolved package versions comply with the minimum Agents SDK version policy `[automation/teams-sample-sync/tests/unit/validation-path.test.ts:80-101]()`.
* **Manifest Verification (`checkManifest`)**: Validates `manifest.json` against released Teams app manifest schemas via `ajv`, ensuring placeholder conventions (`${TEAMS_APP_ID}`, `${BOT_ID}`) and command list claims match explicit `README.md` documentation `[automation/teams-sample-sync/tests/unit/validation-path.test.ts:133-171]()`.

Sources: `[automation/teams-sample-sync/src/validate.ts:1-250]`, `[automation/teams-sample-sync/tests/unit/validation-path.test.ts:21-171]()`

---

## PR Publishing and Report Generation

Once migration and verification succeed, the `publish` job uses `automation/teams-sample-sync/src/publish-pr.ts` to manage pull requests via the GitHub CLI (`gh`) `[automation/teams-sample-sync/src/publish-pr.ts:1-50]()`.

```mermaid
graph TD
    A["publishDraftPr()"] -->|openPullRequests| B{"Existing PR Count"}
    B -->|0| C["gh pr create --draft"]
    B -->|1| D["gh pr edit <number>"]
    B -->|>1| E["Throw SyncError: Multiple PRs"]
    C --> F["Verify headRefOid matches expectedHead"]
    D --> F
```
Sources: `[automation/teams-sample-sync/src/publish-pr.ts:23-50]()`

### Report Generation
Diagnostic output and GitHub Actions step summaries are managed by `automation/teams-sample-sync/src/report.ts`. When failures occur, `failureReport` formats stderr error logs and emits GitHub Actions workflow command annotations (`::error title=...::...`) `[automation/teams-sample-sync/src/report.ts:1-64]()`, `[automation/teams-sample-sync/tests/unit/report.test.ts:29-43]()`.

Sources: `[automation/teams-sample-sync/src/publish-pr.ts:1-55]`, `[automation/teams-sample-sync/src/report.ts:1-70]`, `[automation/teams-sample-sync/tests/unit/report.test.ts:1-64]()`

---

# Page: Experimental Provisioning Scripts

# Experimental Provisioning Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep)
- [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/bicepconfig.json](agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/bicepconfig.json)
- [experimental/README.md](experimental/README.md)
- [experimental/agent-provision/add-oauth.ps1](experimental/agent-provision/add-oauth.ps1)
- [experimental/agent-provision/create-azurebot.ps1](experimental/agent-provision/create-azurebot.ps1)
- [experimental/agent-provision/func-create-fic.ps1](experimental/agent-provision/func-create-fic.ps1)
- [experimental/agent-provision/func-create-msi.ps1](experimental/agent-provision/func-create-msi.ps1)
- [experimental/agent-provision/func-create-secret.ps1](experimental/agent-provision/func-create-secret.ps1)

</details>



## Purpose and Scope

The `experimental/` directory and related agent skills contain experimental scripts, Bicep templates, and PowerShell helper functions designed to automate the creation and configuration of Azure Bot resources, Microsoft Entra ID App Registrations, Managed Identities (MSI), Federated Identity Credentials (FIC), client secrets, and OAuth/SSO connections. As noted in the experimental documentation, these scripts are work-in-progress, lack full production hardening, and are subject to rapid iteration or deprecation.

Sources: `experimental/README.md:1-3`

---

## PowerShell Automation Helpers

The provisioning automation relies on a core orchestrator script (`create-azurebot.ps1`) backed by specialized credential creation functions and an OAuth setup script (`add-oauth.ps1`).

### Orchestrator and Identity Functions

* `create-azurebot.ps1`: Acts as the primary entry point. It accepts parameters for `-AuthType` (`UserManagedIdentity`, `ClientSecret`, `FederatedCredentials`), `-ResourceGroup`, `-AzureBotName`, and an optional `-Teams` switch. It sources the credential helper functions, executes the appropriate identity creation routine, parses the resulting configuration JSON, and provisions the Azure Bot via the Azure CLI (`az bot create`) [experimental/agent-provision/create-azurebot.ps1:20-91]().
* `func-create-msi.ps1`: Defines `Create-Agent-UserManagedIdentity`, which provisions an Azure User Managed Identity using `az identity create` and generates a structured JSON configuration block for .NET applications [experimental/agent-provision/func-create-msi.ps1:1-54]().
* `func-create-fic.ps1`: Defines `Create-Agent-FederatedCredentials`, which provisions a Managed Identity and an Entra App Registration, links them via `az ad app federated-credential create` using an OIDC issuer and principal ID subject, creates a service principal, and returns configuration payloads [experimental/agent-provision/func-create-fic.ps1:1-61]().
* `func-create-secret.ps1`: Defines `Create-Agent-ClientSecret`, which creates an Entra App Registration, generates a client secret using `az ad app credential reset`, and outputs secret-based authentication configurations [experimental/agent-provision/func-create-secret.ps1:1-59]().

Sources: `experimental/agent-provision/create-azurebot.ps1:1-92]`, `experimental/agent-provision/func-create-msi.ps1:1-54]`, `experimental/agent-provision/func-create-fic.ps1:1-61]`, `experimental/agent-provision/func-create-secret.ps1:1-59]()`

### OAuth and SSO Configuration

* `add-oauth.ps1`: Manages the addition of OAuth connections and Teams SSO configurations to existing Azure Bots (`Aadv2WithFic`). It inspects bot properties (`az bot show`), determines if a Managed Identity is used (`$isManaged`), creates or reuses App Registrations, exposes custom scopes (`api://botid-...`), pre-authorizes Microsoft first-party Teams client IDs, and invokes `az bot authsetting create` to register the token exchange connection [experimental/agent-provision/add-oauth.ps1:23-173]().

Sources: `experimental/agent-provision/add-oauth.ps1:1-202]()`

```mermaid
title "Bot Provisioning Data Flow (Natural Language to Code Entity Space)"
graph TD
    UserReq["User Request: Create Azure Bot & Identity"] --> Script["create-azurebot.ps1"]
    
    subgraph "PowerShell Functions"
        Script -->|AuthType == UserManagedIdentity| MSI["Create-Agent-UserManagedIdentity\n[func-create-msi.ps1:1-54]"]
        Script -->|AuthType == ClientSecret| SEC["Create-Agent-ClientSecret\n[func-create-secret.ps1:1-59]"]
        Script -->|AuthType == FederatedCredentials| FIC["Create-Agent-FederatedCredentials\n[func-create-fic.ps1:1-61]"]
    end

    subgraph "Azure CLI Execution"
        MSI --> AZIdentity["az identity create"]
        SEC --> AZAppSec["az ad app create & credential reset"]
        FIC --> AZAppFic["az ad app create & federated-credential create"]
        
        AZIdentity --> AZBot["az bot create\n[create-azurebot.ps1:78]"]
        AZAppSec --> AZBot
        AZAppFic --> AZBot
    end

    AZBot --> Output["JSON Config Output\n(.NET / JS / Python)"]
```
Sources: `experimental/agent-provision/create-azurebot.ps1:20-91]`, `experimental/agent-provision/func-create-msi.ps1:1-54]`, `experimental/agent-provision/func-create-fic.ps1:1-61]`, `experimental/agent-provision/func-create-secret.ps1:1-59]()`

---

## Bicep Infrastructure and SSO Assets

In addition to PowerShell helpers, provisioning assets located under the common agent skills directory use Bicep templates and the Microsoft Graph Bicep extension to declare Azure Bot services and enterprise app registrations [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/SKILL.md:1-12]().

* `ProvisionABS.bicep`: Defines the `Microsoft.BotService/botServices` resource (`BOT_NAME`, `S1` sku, `azurebot` kind) and embeds a child `Microsoft.BotService/botServices/channels` resource for `MsTeamsChannel` [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep:7-37]().
* `bicepconfig.json`: Configures Bicep extensions to load the Microsoft Graph extension (`microsoftgraph/v1.0:1.0.0`) [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/bicepconfig.json:1-5]().
* `Create_SSO_AppRegistration.bicep`: Executes Phase 1 of Entra SSO setup via `extension microsoftGraph`. Creates the base application, configures redirect URIs (`ABS_REDIRECTURI`), assigns `requiredResourceAccess` for Microsoft Graph (`User.Read`, `openid`, `profile`), and performs an in-place update to set `identifierUris` (`api://botid-${botApp.appId}`) and oauth2 permission scopes (`access_as_user`) [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep:16-100]().
* `Create_SSO_PreAuthorize.bicep`: Executes Phase 2 of Entra SSO setup. Updates the App Registration with `preAuthorizedApplications` populated with known first-party Microsoft Teams and Office client IDs (e.g., `4345a7b9-9a63-4910-a426-35363201d503`, `5e3ce6c0-2b1f-4285-8d4b-75ee78787346`) [agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep:11-51]().

Sources: `agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/ProvisionABS.bicep:7-37]`, `agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/bicepconfig.json:1-5]`, `agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_AppRegistration.bicep:16-100]`, `agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep:11-51]()`

```mermaid
title "OAuth and SSO Provisioning Pipeline (Natural Language to Code Entity Space)"
graph TD
    OAuthReq["User Request: Add OAuth / Teams SSO"] --> Script["add-oauth.ps1\n[add-oauth.ps1:23]"]

    subgraph "Inspection & Resolution"
        Script --> ShowBot["az bot show\n[add-oauth.ps1:63]"]
        ShowBot --> CheckMSI{"isManaged?"}
    end

    subgraph "App Registration & API Configuration"
        CheckMSI -->|Yes| CreateOAuthApp["az ad app create (OAuth specific)\n[add-oauth.ps1:84]"]
        CheckMSI -->|No, TeamsSSO| UseExistingApp["Use Existing Bot App Reg\n[add-oauth.ps1:96]"]
        
        CreateOAuthApp --> ExposeAPI["az ad app update (identifierUris, apiScope)\n[add-oauth.ps1:137]"]
        UseExistingApp --> ExposeAPI
        
        ExposeAPI --> PreAuth["Teams Client Pre-Authorization\n[Create_SSO_PreAuthorize.bicep:24]"]
    end

    subgraph "Bot Service Connection"
        PreAuth --> CreateOAuthConn["az bot authsetting create"]
        CreateOAuthConn --> Complete["Configured OAuth Connection"]
    end
```
Sources: `experimental/agent-provision/add-oauth.ps1:23-173]`, `agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/Create_SSO_PreAuthorize.bicep:11-51]()`

---

# Page: Glossary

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