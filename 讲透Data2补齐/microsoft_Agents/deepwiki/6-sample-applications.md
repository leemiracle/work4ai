<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 6 Sample Applications · fetched 2026-11-22 -->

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

