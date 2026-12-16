<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 6 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05-AdvancedTopics/README.md](05-AdvancedTopics/README.md)
- [05-AdvancedTopics/mcp-foundry-agent-integration/README.md](05-AdvancedTopics/mcp-foundry-agent-integration/README.md)
- [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb](05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb)
- [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb](05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb)
- [05-AdvancedTopics/mcp-integration/README.md](05-AdvancedTopics/mcp-integration/README.md)
- [05-AdvancedTopics/mcp-multi-modality/README.md](05-AdvancedTopics/mcp-multi-modality/README.md)
- [05-AdvancedTopics/mcp-oauth2-demo/README.md](05-AdvancedTopics/mcp-oauth2-demo/README.md)
- [05-AdvancedTopics/mcp-realtimesearch/README.md](05-AdvancedTopics/mcp-realtimesearch/README.md)
- [05-AdvancedTopics/mcp-root-contexts/README.md](05-AdvancedTopics/mcp-root-contexts/README.md)
- [05-AdvancedTopics/mcp-routing/README.md](05-AdvancedTopics/mcp-routing/README.md)
- [05-AdvancedTopics/mcp-sampling/README.md](05-AdvancedTopics/mcp-sampling/README.md)
- [05-AdvancedTopics/mcp-scaling/README.md](05-AdvancedTopics/mcp-scaling/README.md)
- [05-AdvancedTopics/mcp-security-entra/README.md](05-AdvancedTopics/mcp-security-entra/README.md)
- [05-AdvancedTopics/mcp-security/README.md](05-AdvancedTopics/mcp-security/README.md)

</details>



## Purpose and Scope

This section covers 15 specialized MCP topics that extend beyond basic server and client implementation. These advanced patterns enable production-grade deployments with enterprise security, cloud integration, sophisticated AI capabilities, and high-performance architectures. The material assumes familiarity with core MCP concepts covered in [MCP Protocol Fundamentals](#2) and [Getting Started Guide](#3).

For authentication and authorization specifically, see [Security Architecture](#5). For production deployment considerations, see [Deployment Strategies](#3.7). This section focuses on advanced integration patterns, optimization techniques, and specialized capabilities.

## Topic Organization and Relationships

```mermaid
graph TB
    subgraph "Cloud Integration"
        AzureIntegration["Azure OpenAI Integration<br/>mcp-integration/"]
        FoundryAgent["Azure AI Foundry<br/>AIProjectClient<br/>PersistentAgent"]
        ManagedIdentity["DefaultAzureCredential<br/>Keyless Authentication"]
    end
    
    subgraph "AI Capabilities"
        Multimodal["Multimodal Support<br/>ImageAnalysisTool<br/>AudioTranscriptionTool"]
        ContextEngineering["Context Engineering<br/>Progressive Loading<br/>Layered Context"]
        Sampling["Sampling Control<br/>SamplingParameters<br/>temperature, top_p"]
    end
    
    subgraph "Architecture Patterns"
        Scaling["Horizontal Scaling<br/>McpLoadBalancer<br/>Redis Session Management"]
        Routing["Content-Based Routing<br/>ContentBasedRouter<br/>LoadBalancingStrategy"]
        RootContexts["Root Contexts<br/>RootContextManager<br/>CreateRootContextAsync"]
        CustomTransport["Custom Transports<br/>Azure Event Grid/Hubs"]
    end
    
    subgraph "Real-time Features"
        Streaming["Real-time Streaming<br/>Server-Sent Events<br/>Progressive Updates"]
        SearchIntegration["Web Search Integration<br/>WebSearchHandler<br/>SerpAPI"]
    end
    
    subgraph "Security Patterns"
        OAuth2["OAuth2 Flow<br/>Authorization Code<br/>PKCE"]
        EntraID["Entra ID Integration<br/>PublicClientApplication<br/>MSAL"]
    end
    
    AzureIntegration --> FoundryAgent
    FoundryAgent --> ManagedIdentity
    
    Multimodal --> ContextEngineering
    ContextEngineering --> Sampling
    
    Scaling --> Routing
    Routing --> RootContexts
    RootContexts --> CustomTransport
    
    Streaming --> SearchIntegration
    
    OAuth2 --> EntraID
    EntraID --> ManagedIdentity
    
    FoundryAgent -.uses.-> RootContexts
    Scaling -.requires.-> CustomTransport
    SearchIntegration -.uses.-> Streaming
```

**Diagram: Advanced Topics Architecture Overview**

Sources: [05-AdvancedTopics/README.md:1-77]()

## Cloud Platform Integration

### Azure OpenAI and Azure AI Foundry

MCP servers integrate with Azure services through specialized client implementations. The `AzureOpenAiMcpClient` class demonstrates Azure OpenAI integration with tool orchestration support.

```mermaid
graph LR
    McpServer["MCP Server<br/>McpServer class"]
    AzureClient["Azure Client<br/>AzureOpenAiMcpClient<br/>OpenAIClient"]
    FoundryClient["Foundry Client<br/>AIProjectClient<br/>PersistentAgentsClient"]
    
    Tools["MCP Tools<br/>McpTool<br/>MCPToolDefinition"]
    Agent["AI Agent<br/>PersistentAgent<br/>create_agent()"]
    
    McpServer --> Tools
    Tools --> AzureClient
    Tools --> FoundryClient
    
    AzureClient --> Agent
    FoundryClient --> Agent
    
    AzureClient -.ChatCompletionsOptions.-> AOAI["Azure OpenAI<br/>gpt-4 deployment"]
    FoundryClient -.tool_resources.-> AOAI
```

**Diagram: Azure Integration Architecture**

The C# implementation shows Azure OpenAI integration patterns:

[05-AdvancedTopics/mcp-integration/README.md:23-85]()

The Java implementation demonstrates Azure AI Foundry agent orchestration with tool routing:

[05-AdvancedTopics/mcp-integration/README.md:104-157]()

Python integration with Azure ML enables model registration as MCP tools:

[05-AdvancedTopics/mcp-integration/README.md:172-292]()

Key classes and methods:
- `AzureOpenAiMcpClient` - Azure OpenAI MCP client wrapper
- `AIFoundryMcpBridge` - Agent integration bridge for tool routing
- `EnterpriseAiIntegration` - Azure ML pipeline execution and model registration
- `GetCompletionWithToolsAsync()` - Azure OpenAI completion with MCP tools
- `processAgentRequest()` - Agent request processing with tool orchestration
- `execute_ml_pipeline()` - Azure ML pipeline execution from MCP
- `register_ml_model_as_tool()` - Azure ML model to MCP tool conversion

Sources: [05-AdvancedTopics/mcp-integration/README.md:1-305]()

### Azure AI Foundry Agent Integration

Azure AI Foundry agents use the `AIProjectClient` and `PersistentAgentsClient` to create agents with MCP tool support. The integration requires configuring `McpTool` definitions and handling tool approval workflows.

#### Python Implementation Pattern

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant AIProject as AIProjectClient
    participant Agent as PersistentAgent
    participant MCP as MCP Server
    
    Client->>AIProject: create(endpoint, credential)
    Client->>Agent: create_agent(model, tools)
    Client->>Agent: create_thread()
    Client->>Agent: create_message(thread_id, content)
    
    Client->>Agent: create_run(thread_id, agent_id)
    
    loop Tool Approval Loop
        Agent->>Agent: Check run.status
        alt status == "requires_action"
            Agent->>Client: SubmitToolApprovalAction
            Client->>MCP: Approve RequiredMcpToolCall
            Client->>Agent: submit_tool_outputs(approvals)
        end
    end
    
    Agent-->>Client: Run completed
    Client->>Agent: list_messages(thread_id)
```

**Diagram: Azure AI Foundry Agent Workflow**

The Python notebook implementation shows keyless authentication:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:117-121]()

Agent creation with MCP tool definitions:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:242-254]()

Tool approval handling loop:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:283-328]()

#### .NET Implementation Pattern

The .NET implementation uses `MCPToolDefinition` and `ToolApproval` classes:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:193-194]()

Agent creation:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:223-228]()

Tool approval workflow:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:360-390]()

Key classes and concepts:
- `AIProjectClient` - Main client for Azure AI Projects
- `PersistentAgent` - Long-lived agent instance with MCP tool access
- `McpTool` / `MCPToolDefinition` - MCP tool configuration for agents
- `RequiredMcpToolCall` - Tool call requiring approval
- `SubmitToolApprovalAction` - Action to approve tool execution
- `ToolApproval` - Approval object with optional headers
- `MCPToolResource` - Resource configuration for MCP tools

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:1-379](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:1-392](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:1-493]()

### Keyless Authentication with Managed Identity

Azure deployments use `DefaultAzureCredential` for keyless authentication, eliminating API key management. This pattern works across local development (Azure CLI credentials) and production (Managed Identity).

```mermaid
graph TB
    DefaultCred["DefaultAzureCredential"]
    
    subgraph "Credential Chain Priority"
        MI["Managed Identity<br/>Production Azure Resources"]
        CLI["Azure CLI<br/>az login credentials"]
        VS["Visual Studio<br/>Developer credentials"]
        Env["Environment Variables<br/>AZURE_CLIENT_ID"]
        Browser["Interactive Browser<br/>Fallback authentication"]
    end
    
    subgraph "Azure Services"
        AOAI["Azure OpenAI"]
        KeyVault["Azure Key Vault<br/>SecretClient"]
        AIProject["Azure AI Projects"]
    end
    
    DefaultCred --> MI
    MI --> CLI
    CLI --> VS
    VS --> Env
    Env --> Browser
    
    DefaultCred --> AOAI
    DefaultCred --> KeyVault
    DefaultCred --> AIProject
```

**Diagram: DefaultAzureCredential Authentication Chain**

Python keyless authentication setup:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:176-178]()

.NET keyless authentication configuration:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:162-166]()

Benefits and RBAC requirements are documented in notebook markdown cells:

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:31-46]()

[05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:53-82]()

Key credential classes:
- `DefaultAzureCredential` - Automatic credential discovery
- `SecretClient` - Azure Key Vault integration
- `PublicClientApplicationBuilder` - MSAL public client for local auth
- `TokenProvider` - Custom token provider for Graph API

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:31-82](), [05-AdvancedTopics/mcp-security-entra/README.md:79-93]()

## AI Capabilities Enhancement

### Multimodal Support

MCP supports text, image, and audio processing through specialized tool implementations. Each modality requires modal-specific parsers and unified context management.

```mermaid
graph TB
    subgraph "Modality-Specific Tools"
        ImageTool["ImageAnalysisTool<br/>IImageAnalysisService<br/>ExecuteAsync()"]
        AudioTool["AudioTranscriptionTool<br/>AudioProcessor<br/>execute()"]
        TextTool["TextAnalysisTool<br/>GetDefinition()"]
    end
    
    subgraph "Processing Services"
        CVService["ComputerVisionService<br/>DetectObjectsAsync()<br/>RecognizeTextAsync()"]
        AudioService["AudioProcessor<br/>transcribe()<br/>language parameter"]
        ImageGen["ImageGenerationTool<br/>_generate_image()<br/>PIL.Image"]
    end
    
    subgraph "Response Generation"
        ToolResponse["ToolResponse<br/>Content: ContentItem[]<br/>IsError: bool"]
        MultiModalResponse["MultiModalResponseHandler<br/>create_multi_modal_response()"]
    end
    
    ImageTool --> CVService
    AudioTool --> AudioService
    
    CVService --> ToolResponse
    AudioService --> ToolResponse
    ImageGen --> MultiModalResponse
    
    ToolResponse --> McpServer["McpServer<br/>MaxRequestSize: 10MB+<br/>SupportedContentTypes"]
```

**Diagram: Multimodal Tool Architecture**

C# image analysis implementation:

[05-AdvancedTopics/mcp-multi-modality/README.md:33-122]()

Java audio transcription tool:

[05-AdvancedTopics/mcp-multi-modality/README.md:177-274]()

Python multimodal response generation:

[05-AdvancedTopics/mcp-multi-modality/README.md:318-440]()

Key classes and interfaces:
- `ImageAnalysisTool` - Image content analysis with multiple analysis types
- `AudioTranscriptionTool` - Speech-to-text conversion
- `ImageGenerationTool` - Text-to-image generation
- `IImageAnalysisService` - Image analysis service interface
- `AudioProcessor` - Audio processing service
- `ComputerVisionService` - Azure Computer Vision integration
- `ToolDefinition` - Tool schema definition with parameters
- `ContentItem` - Response content container
- `MultiModalResponseHandler` - Coordinated multi-modal responses

Sources: [05-AdvancedTopics/mcp-multi-modality/README.md:1-463]()

### Context Engineering

Context engineering optimizes AI context windows through progressive loading, compression, and layered context strategies. This is documented in the context engineering module.

Key techniques referenced:
- Progressive loading of context based on relevance
- Context compression to fit within token limits
- Layered context with priority-based inclusion
- Window management for long conversations

Sources: [05-AdvancedTopics/README.md:40]()

### Sampling and Model Control

Sampling parameters control LLM generation behavior. MCP provides standardized sampling configuration across temperature, top_p, top_k, and penalty parameters.

```mermaid
graph LR
    subgraph "Core Parameters"
        Temp["temperature<br/>0.0-1.0<br/>Randomness control"]
        MaxTokens["maxTokens<br/>Integer<br/>Length limit"]
        StopSeq["stopSequences<br/>String[]<br/>Early termination"]
    end
    
    subgraph "Extended Parameters (metadata)"
        TopP["top_p<br/>0.0-1.0<br/>Nucleus sampling"]
        TopK["top_k<br/>1-100<br/>Token selection limit"]
        FreqPen["frequency_penalty<br/>-2.0 to 2.0<br/>Repetition control"]
        PresPen["presence_penalty<br/>-2.0 to 2.0<br/>Diversity control"]
        Seed["seed<br/>Integer<br/>Deterministic output"]
    end
    
    subgraph "Sampling Request"
        CreateMsg["sampling/createMessage<br/>JSON-RPC method"]
        Params["SamplingParameters<br/>McpRequest configuration"]
    end
    
    Temp --> Params
    MaxTokens --> Params
    StopSeq --> Params
    
    TopP --> Params
    TopK --> Params
    FreqPen --> Params
    PresPen --> Params
    Seed --> Params
    
    Params --> CreateMsg
```

**Diagram: Sampling Parameter Configuration**

The sampling request format and human-in-the-loop controls:

[05-AdvancedTopics/mcp-sampling/README.md:20-109]()

C# sampling configuration:

[05-AdvancedTopics/mcp-sampling/README.md:131-179]()

JavaScript creative vs. factual sampling presets:

[05-AdvancedTopics/mcp-sampling/README.md:180-251]()

Java deterministic sampling with fixed seed:

[05-AdvancedTopics/mcp-sampling/README.md:260-307]()

Python dynamic sampling with task-type presets:

[05-AdvancedTopics/mcp-sampling/README.md:373-439]()

Key classes and patterns:
- `SamplingParameters` - Parameter configuration object
- `McpRequest` - Request with sampling configuration
- `DynamicSamplingService` - Adaptive sampling based on task type
- `AdaptiveSamplingManager` - Context-aware parameter selection
- `ToolRouter` - Sampling parameter optimization per tool
- Task type presets: "creative", "factual", "code", "analytical"
- `sampling/createMessage` - Protocol method for sampling requests
- `CreateMessageRequestParams` - Request parameters structure
- `CreateMessageResult` - Response with completion and metadata

Sources: [05-AdvancedTopics/mcp-sampling/README.md:1-624]()

## Architecture Patterns

### Scaling and Load Balancing

Horizontal scaling uses load balancers to distribute requests across multiple MCP server instances. Vertical scaling optimizes individual server performance.

```mermaid
graph TB
    subgraph "Load Balancing Strategies"
        RoundRobin["RoundRobinStrategy<br/>selectNode()<br/>AtomicInteger counter"]
        ResponseTime["ResponseTimeStrategy<br/>getAverageResponseTime()<br/>min() selection"]
        ContentAware["ContentAwareStrategy<br/>getSpecialization()<br/>isCodeRequest check"]
    end
    
    subgraph "Server Pool"
        Node1["McpServerNode<br/>processRequest()<br/>isHealthy()"]
        Node2["McpServerNode<br/>getCurrentLoad()<br/>recordFailure()"]
        Node3["McpServerNode<br/>checkHealth()<br/>specialization"]
    end
    
    subgraph "Distributed Cache"
        Redis["Redis Cache<br/>StackExchangeRedisCache<br/>Session state"]
    end
    
    LoadBalancer["McpLoadBalancer<br/>processRequest()<br/>startHealthChecks()"]
    
    LoadBalancer --> RoundRobin
    LoadBalancer --> ResponseTime
    LoadBalancer --> ContentAware
    
    RoundRobin --> Node1
    ResponseTime --> Node2
    ContentAware --> Node3
    
    Node1 --> Redis
    Node2 --> Redis
    Node3 --> Redis
```

**Diagram: Load Balancing Architecture**

.NET horizontal scaling with Redis:

[05-AdvancedTopics/mcp-scaling/README.md:36-62]()

Java resource optimization with thread pools:

[05-AdvancedTopics/mcp-scaling/README.md:78-109]()

Python distributed architecture with Redis coordination:

[05-AdvancedTopics/mcp-scaling/README.md:125-216]()

Key classes and interfaces:
- `McpLoadBalancer` - Load balancer with strategy pattern
- `McpServerNode` - Individual server instance tracking
- `LoadBalancingStrategy` - Strategy interface for node selection
- `RoundRobinStrategy` - Even distribution across nodes
- `ResponseTimeStrategy` - Performance-based routing
- `ContentAwareStrategy` - Specialization-based routing
- `DistributedMcpServer` - Distributed node with Redis coordination
- Thread pool configuration: `processors * 2` for I/O-bound tasks
- Health check mechanism with `ScheduledExecutorService`
- Backpressure handling with `CallerRunsPolicy`

Sources: [05-AdvancedTopics/mcp-scaling/README.md:1-220]()

### Intelligent Routing

Content-based routing directs requests to specialized services. Load balancing and dynamic tool routing optimize resource utilization.

```mermaid
graph TB
    subgraph "Content Classification"
        Classifier["RoutingClassifier<br/>ClassifyPromptAsync()<br/>keyword analysis"]
        Categories["Categories<br/>code / creative / scientific / general"]
    end
    
    subgraph "Specialized Clients"
        CodeClient["Code Client<br/>code-specialized-mcp.com"]
        CreativeClient["Creative Client<br/>creative-specialized-mcp.com"]
        SciClient["Scientific Client<br/>scientific-specialized-mcp.com"]
        GenClient["General Client<br/>general-mcp.com"]
    end
    
    subgraph "Tool Routing"
        ToolRouter["McpToolRouter<br/>route_tool_request()<br/>_select_endpoint()"]
        RegionalEndpoints["regional_endpoints<br/>us / europe / asia"]
        VersioningSupport["tool_versions<br/>v1 / v2 / beta"]
    end
    
    Router["ContentBasedRouter<br/>RouteAndProcessAsync()"]
    
    Router --> Classifier
    Classifier --> Categories
    
    Categories --> CodeClient
    Categories --> CreativeClient
    Categories --> SciClient
    Categories --> GenClient
    
    Router --> ToolRouter
    ToolRouter --> RegionalEndpoints
    ToolRouter --> VersioningSupport
```

**Diagram: Routing Architecture**

.NET content-based routing:

[05-AdvancedTopics/mcp-routing/README.md:24-94]()

Java intelligent load balancing with multiple strategies:

[05-AdvancedTopics/mcp-routing/README.md:120-247]()

Python dynamic tool routing with regional and versioned endpoints:

[05-AdvancedTopics/mcp-routing/README.md:269-422]()

Key classes and methods:
- `ContentBasedRouter` - Routes requests to specialized services
- `RoutingClassifier` - Analyzes prompt content for classification
- `McpLoadBalancer` - Load balancing with health checks
- `McpToolRouter` - Tool-specific routing with regional support
- `_select_endpoint()` - Endpoint selection logic with version and region
- `_execute_tool_request()` - Actual HTTP request execution
- Tool endpoint registry with `tool_endpoints` dictionary
- Regional routing with `regional_endpoints` mapping
- Version support with `tool_versions` configuration

Sources: [05-AdvancedTopics/mcp-routing/README.md:1-475]()

### Root Contexts and State Management

Root contexts provide persistent conversation state across multiple requests. They enable multi-turn conversations, memory management, and context sharing.

```mermaid
graph TB
    subgraph "Context Lifecycle"
        Create["CreateRootContextAsync()<br/>name, metadata<br/>Returns contextId"]
        Update["UpdateContextMetadataAsync()<br/>contextId, metadata<br/>Stores insights"]
        GetInfo["GetRootContextInfoAsync()<br/>contextId<br/>Returns messageCount"]
        Archive["ArchiveRootContextAsync()<br/>contextId<br/>Preserves state"]
    end
    
    subgraph "Context Manager"
        Manager["RootContextManager<br/>CreateRootContext()<br/>GetRootContext()"]
        Context["RootContext<br/>Id, Name<br/>CreatedAt, Metadata"]
    end
    
    subgraph "Message Flow"
        SendMsg["SendPromptAsync()<br/>prompt, contextId<br/>Maintains history"]
        StoreInsights["storeConversationInsights()<br/>Extract key points<br/>Update metadata"]
        GenSummary["generateContextSummary()<br/>Summarize conversation<br/>Store summary"]
    end
    
    Create --> Manager
    Manager --> Context
    Context --> SendMsg
    
    SendMsg --> StoreInsights
    StoreInsights --> Update
    
    GenSummary --> Update
    GetInfo --> Archive
```

**Diagram: Root Context Lifecycle**

C# root context management:

[05-AdvancedTopics/mcp-root-contexts/README.md:52-122]()

Java financial analysis context:

[05-AdvancedTopics/mcp-root-contexts/README.md:139-220]()

JavaScript context session with insight extraction:

[05-AdvancedTopics/mcp-root-contexts/README.md:236-471]()

Python multi-turn assistance:

[05-AdvancedTopics/mcp-root-contexts/README.md:496-629]()

Key classes and interfaces:
- `RootContextManager` / `ContextManager` - Context lifecycle management
- `RootContext` - Context data structure with metadata
- `RootContextCreateOptions` - Context creation parameters
- `ContextSession` - Session wrapper for context operations
- `createConversationContext()` - Context initialization
- `storeConversationInsights()` - Automatic insight extraction
- `generateContextSummary()` - Conversation summarization
- `archiveContext()` - Context persistence on completion
- Metadata stores: conversation insights, summaries, state

Sources: [05-AdvancedTopics/mcp-root-contexts/README.md:1-629]()

### Custom Transport Implementations

Custom transports enable specialized communication patterns beyond stdio and HTTP+SSE. Azure Event Grid and Event Hubs provide cloud-native transport options.

Key transport types referenced:
- `stdio` - Local process communication
- `HTTP+SSE` - Server-Sent Events for remote streaming
- Azure Event Grid - Event-driven messaging
- Azure Event Hubs - High-throughput streaming
- Hybrid strategies combining multiple transports

Sources: [05-AdvancedTopics/README.md:33](), [05-AdvancedTopics/README.md:42]()

## Real-time Features

### Real-time Streaming and Notifications

MCP's notification system enables progressive updates and streaming responses. Server-Sent Events (SSE) provide the transport mechanism for real-time data.

Key streaming concepts:
- Progressive response updates during generation
- Tool execution progress notifications
- Real-time data streaming from sources
- Notification system for async events

Sources: [05-AdvancedTopics/README.md:36]()

### Web Search Integration

Web search integration demonstrates external API integration with MCP tools. The implementation handles authentication, rate limiting, and result streaming.

```mermaid
graph TB
    subgraph "Search Handler"
        Handler["WebSearchHandler<br/>perform_search()<br/>aiohttp.ClientSession"]
        Params["search_params<br/>query, limit, time<br/>site, exclude_site"]
    end
    
    subgraph "MCP Server"
        Server["FastMCP('WebSearch')<br/>lifespan context<br/>@mcp.tool decorator"]
        Tool["web_search()<br/>async function<br/>Returns search results"]
    end
    
    subgraph "External API"
        SearchAPI["Search Service API<br/>api.search-service.example<br/>Bearer token auth"]
        Results["results[]<br/>title, url, snippet<br/>date, source"]
    end
    
    subgraph "Client Usage"
        Client["streamablehttp_client<br/>ClientSession<br/>call_tool('web_search')"]
    end
    
    Handler --> Params
    Handler --> SearchAPI
    SearchAPI --> Results
    
    Server --> Tool
    Tool --> Handler
    
    Client --> Server
    Results --> Client
```

**Diagram: Web Search Integration Architecture**

Python web search implementation:

[05-AdvancedTopics/mcp-realtimesearch/README.md:211-376]()

Key classes and methods:
- `WebSearchHandler` - Search API wrapper with authentication
- `perform_search()` - Execute search with parameters
- `FastMCP` - MCP server with tool registration
- `@mcp.tool()` - Tool decorator for function registration
- `streamablehttp_client()` - HTTP transport for client
- `ClientSession.call_tool()` - Invoke registered tool
- Search parameters: `query`, `max_results`, `include_domains`, `exclude_domains`, `time_period`
- Response transformation to standard format

Sources: [05-AdvancedTopics/mcp-realtimesearch/README.md:1-581](), [05-AdvancedTopics/README.md:35]()

## Security and Authentication Patterns

### OAuth2 Implementation

The OAuth2 demo provides a minimal Spring Boot application implementing both Authorization Server and Resource Server roles with client credentials flow.

```mermaid
graph LR
    Client["MCP Client<br/>mcp-client:secret<br/>Basic Auth"]
    
    AuthServer["Authorization Server<br/>/oauth2/token<br/>JWT issuance"]
    
    ResourceServer["Resource Server<br/>/hello endpoint<br/>Bearer token required"]
    
    Client -->|"POST /oauth2/token<br/>grant_type=client_credentials"| AuthServer
    AuthServer -->|"access_token (JWT)"| Client
    Client -->|"GET /hello<br/>Authorization: Bearer <token>"| ResourceServer
    ResourceServer -->|"Hello from MCP"| Client
```

**Diagram: OAuth2 Client Credentials Flow**

OAuth2 endpoint configuration:

[05-AdvancedTopics/mcp-oauth2-demo/README.md:12-68]()

Key classes and endpoints:
- `/oauth2/token` - Token endpoint for client credentials
- `client_credentials` grant type
- `mcp-client` - Client ID with secret
- `mcp.access` scope
- JWT access tokens
- Bearer token authentication for protected endpoints

Azure deployment with Container Apps and API Management integration:

[05-AdvancedTopics/mcp-oauth2-demo/README.md:80-111]()

Sources: [05-AdvancedTopics/mcp-oauth2-demo/README.md:1-117]()

### Entra ID Authentication

Microsoft Entra ID provides enterprise authentication with MFA, conditional access, and centralized identity management. MCP servers use MSAL for authentication flows.

```mermaid
graph TB
    subgraph "Public Client (Local)"
        WAM["Windows Web Account Manager<br/>BrokerOptions<br/>Single sign-on"]
        MSAL_Public["PublicClientApplication<br/>AcquireTokenSilent()<br/>AcquireTokenInteractive()"]
    end
    
    subgraph "Confidential Client (Remote)"
        AuthCode["Authorization Code Flow<br/>PKCE<br/>Client secret"]
        MSAL_Conf["ConfidentialClientApplication<br/>Session tokens<br/>Token refresh"]
    end
    
    subgraph "Entra ID"
        EntraID["Microsoft Entra ID<br/>OAuth 2.0 / OpenID Connect<br/>Token issuance"]
        GraphAPI["Microsoft Graph API<br/>User profile<br/>Organization data"]
    end
    
    subgraph "MCP Tools"
        Tool["GetUserDetailsFromGraph<br/>AuthenticationService<br/>AcquireTokenAsync()"]
    end
    
    MSAL_Public --> WAM
    WAM --> EntraID
    
    AuthCode --> MSAL_Conf
    MSAL_Conf --> EntraID
    
    EntraID --> Tool
    Tool --> GraphAPI
```

**Diagram: Entra ID Authentication Flows**

Local public client authentication:

[05-AdvancedTopics/mcp-security-entra/README.md:99-218]()

Remote confidential client with session tokens:

[05-AdvancedTopics/mcp-security-entra/README.md:220-335]()

Key classes and methods:
- `PublicClientApplication` - Local client with WAM broker
- `WithBroker()` - Enable Windows Web Account Manager
- `AcquireTokenSilent()` - Silent token acquisition
- `AcquireTokenInteractive()` - Interactive sign-in
- `EntraIdServerAuthProvider` - OAuth2 flow implementation
- `requireBearerAuth` - Express middleware for token validation
- `/auth/callback` - OAuth callback endpoint
- Session token storage with `tokenStore`
- Token refresh mechanism for expired tokens
- Graph API integration with acquired tokens

Security best practices:

[05-AdvancedTopics/mcp-security-entra/README.md:337-346]()

Sources: [05-AdvancedTopics/mcp-security-entra/README.md:1-420]()

### Advanced Security Patterns

Advanced security implementations include token validation, content safety, PII detection, and audit logging.

```mermaid
graph TB
    subgraph "Token Validation"
        Validate["TokenValidationService<br/>ValidateTokenAsync()<br/>Audience verification"]
        Issuer["Issuer check<br/>login.microsoftonline.com<br/>Signature validation"]
        Risk["CheckTokenRiskSignalsAsync()<br/>Entra ID Protection<br/>Anomaly detection"]
    end
    
    subgraph "Content Security"
        PromptShields["MicrosoftPromptShieldsIntegration<br/>analyze_prompt_injection()<br/>ContentSafetyClient"]
        PII["AdvancedPiiDetector<br/>detect_pii_advanced()<br/>Purview integration"]
        Spotlighting["apply_spotlighting()<br/>Trusted vs untrusted content<br/>Delimiter insertion"]
    end
    
    subgraph "Encryption"
        KeyVault["EnterpriseEncryptionService<br/>Azure Key Vault<br/>SecretClient"]
        Encrypt["encrypt_sensitive_data()<br/>Fernet cipher<br/>Key rotation"]
    end
    
    subgraph "Audit"
        Logging["AuditLoggingService<br/>LogSecurityEventAsync()<br/>Application Insights"]
        Events["SecurityEvent<br/>EventType, UserId<br/>RiskLevel, Timestamp"]
    end
    
    Validate --> Issuer
    Validate --> Risk
    
    PromptShields --> PII
    PII --> Spotlighting
    
    KeyVault --> Encrypt
    
    Logging --> Events
```

**Diagram: Advanced Security Architecture**

.NET security implementation with Entra ID integration:

[05-AdvancedTopics/mcp-security/README.md:69-259]()

Java Spring Security with OAuth 2.1:

[05-AdvancedTopics/mcp-security/README.md:263-510]()

Python AI-specific security controls:

[05-AdvancedTopics/mcp-security/README.md:512-893]()

Key classes and interfaces:
- `TokenValidationService` - JWT validation with audience checks
- `AuditLoggingService` - Structured security event logging
- `MicrosoftPromptShieldsIntegration` - Azure Content Safety integration
- `AdvancedPiiDetector` - PII detection with Purview
- `EnterpriseEncryptionService` - Key Vault-backed encryption
- `McpTokenValidator` - Custom MCP-specific token validation
- `AdvancedMcpSecurityInterceptor` - Pre-execution security checks
- `enterprise_secure_tool` decorator - Python security wrapper
- Mandatory requirements: audience validation, issuer verification, token signature check

Mandatory security requirements from MCP specification:

[05-AdvancedTopics/mcp-security/README.md:33-52]()

Sources: [05-AdvancedTopics/mcp-security/README.md:1-1432]()

## Integration Patterns Summary

| Topic | Primary Classes | Key Concepts | Use Cases |
|-------|----------------|--------------|-----------|
| Azure Integration | `AIProjectClient`, `AzureOpenAiMcpClient` | Keyless auth, agent orchestration | Enterprise AI deployments |
| Multimodal | `ImageAnalysisTool`, `AudioTranscriptionTool` | Modal-specific processing | Rich media applications |
| Sampling | `SamplingParameters`, `DynamicSamplingService` | Temperature, top_p control | Response quality tuning |
| Scaling | `McpLoadBalancer`, `McpServerNode` | Horizontal scaling, health checks | High-traffic production |
| Routing | `ContentBasedRouter`, `McpToolRouter` | Content classification, specialization | Distributed architectures |
| Root Contexts | `RootContextManager`, `RootContext` | Persistent state, multi-turn | Conversational AI |
| OAuth2 | `/oauth2/token`, `client_credentials` | Token issuance, client auth | API security |
| Entra ID | `PublicClientApplication`, MSAL | Enterprise identity, MFA | Corporate deployments |
| Security | `TokenValidationService`, `PromptShields` | Token validation, content safety | Threat mitigation |

Sources: [05-AdvancedTopics/README.md:23-40]()

---

