<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 2 Building Agents · fetched 2026-11-22 -->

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

