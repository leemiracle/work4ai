<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 5 Integration Options · fetched 2026-11-22 -->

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

