<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · extra page Scenario 2: Chainlit Web Application · fetched 2026-11-13 -->

# Scenario 2: Chainlit Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [09-CaseStudy/README.md](09-CaseStudy/README.md)
- [09-CaseStudy/docs-mcp/README.md](09-CaseStudy/docs-mcp/README.md)
- [09-CaseStudy/docs-mcp/assets/scenario2.png](09-CaseStudy/docs-mcp/assets/scenario2.png)
- [09-CaseStudy/docs-mcp/solution/README.md](09-CaseStudy/docs-mcp/solution/README.md)
- [09-CaseStudy/docs-mcp/solution/python/README.md](09-CaseStudy/docs-mcp/solution/python/README.md)
- [09-CaseStudy/docs-mcp/solution/python/requirements.txt](09-CaseStudy/docs-mcp/solution/python/requirements.txt)
- [09-CaseStudy/docs-mcp/solution/python/scenario1.py](09-CaseStudy/docs-mcp/solution/python/scenario1.py)
- [09-CaseStudy/docs-mcp/solution/python/scenario2.py](09-CaseStudy/docs-mcp/solution/python/scenario2.py)
- [09-CaseStudy/docs-mcp/solution/scenario3/mcp.json](09-CaseStudy/docs-mcp/solution/scenario3/mcp.json)
- [09-CaseStudy/travelagentsample.md](09-CaseStudy/travelagentsample.md)

</details>



## Purpose and Scope

This document describes the implementation of an interactive web application that uses Chainlit to provide conversational access to Microsoft Learn documentation through the Model Context Protocol (MCP). The application demonstrates how to integrate MCP servers with web frameworks, Azure OpenAI services, and Semantic Kernel agents to create a production-ready documentation assistant.

For the basic console client implementation, see [Scenario 1: Console Client](#7.1.1). For in-editor VS Code integration, see [Scenario 3: VS Code In-Editor Integration](#7.1.3).

**Sources:** [09-CaseStudy/docs-mcp/README.md:75-101](), [09-CaseStudy/docs-mcp/solution/python/README.md:29-39]()

## Architecture Overview

The Chainlit web application architecture combines multiple components to deliver a conversational AI experience with real-time documentation access. The system uses Semantic Kernel as the orchestration layer, Azure OpenAI for natural language understanding, and MCP for retrieving documentation content.

```mermaid
graph TB
    User["User<br/>(Web Browser)"]
    ChainlitUI["Chainlit Web Interface<br/>chainlit run scenario2.py"]
    
    subgraph "Application Layer"
        OnChatStart["@cl.on_chat_start<br/>Initialization Handler"]
        OnMessage["@cl.on_message<br/>Message Handler"]
        UserSession["cl.user_session<br/>(kernel, agent, settings)"]
    end
    
    subgraph "Semantic Kernel Layer"
        Kernel["Kernel<br/>Service Registry"]
        AzureChatCompletion["AzureChatCompletion<br/>service_id='agent'"]
        Agent["ChatCompletionAgent<br/>name='DocsAgent'"]
        Settings["PromptExecutionSettings<br/>FunctionChoiceBehavior.Auto()"]
    end
    
    subgraph "MCP Integration Layer"
        MCPDocsPlugin["MCPDocsPlugin<br/>@kernel_function"]
        SearchDocs["search_docs(question: str)<br/>Returns formatted docs"]
        StreamableClient["streamablehttp_client<br/>MCP_SERVER_URL"]
        ClientSession["ClientSession<br/>read/write streams"]
    end
    
    subgraph "External Services"
        AzureOpenAI["Azure OpenAI Service<br/>AZURE_OPENAI_ENDPOINT"]
        MCPServer["Microsoft Learn Docs<br/>MCP Server<br/>learn.microsoft.com/api/mcp"]
    end
    
    User -->|HTTP Request| ChainlitUI
    ChainlitUI -->|Trigger| OnChatStart
    OnChatStart -->|Initialize| Kernel
    OnChatStart -->|Create| Agent
    OnChatStart -->|Register| MCPDocsPlugin
    OnChatStart -->|Store| UserSession
    
    ChainlitUI -->|User Query| OnMessage
    OnMessage -->|Retrieve| UserSession
    OnMessage -->|Invoke| Agent
    
    Agent -->|Use| MCPDocsPlugin
    Agent -->|Call| AzureChatCompletion
    
    MCPDocsPlugin -->|search_docs| StreamableClient
    StreamableClient -->|HTTP/SSE| MCPServer
    StreamableClient -->|Manage| ClientSession
    ClientSession -->|call_tool| MCPServer
    
    AzureChatCompletion -->|API Call| AzureOpenAI
    
    Agent -->|Stream Response| OnMessage
    OnMessage -->|Display| ChainlitUI
    ChainlitUI -->|Render| User
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:1-116](), [09-CaseStudy/docs-mcp/README.md:75-101]()

## Component Breakdown

### Chainlit Framework

Chainlit serves as the web application framework, providing a conversational interface with minimal configuration. The framework handles HTTP server lifecycle, WebSocket connections for real-time streaming, and session management.

**Key decorators:**
- `@cl.on_chat_start`: Initializes application state when a user starts a chat session
- `@cl.on_message`: Processes incoming user messages asynchronously

The framework stores per-user state in `cl.user_session`, which persists the Semantic Kernel instance, agent configuration, and execution settings across message exchanges.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:69-90](), [09-CaseStudy/docs-mcp/solution/python/README.md:71-73]()

### Semantic Kernel Integration

The application uses Semantic Kernel as the orchestration layer to manage AI service integration and plugin execution. The `Kernel` instance serves as a service registry that coordinates between Azure OpenAI and custom MCP plugins.

```mermaid
graph TB
    subgraph "Kernel Configuration"
        Kernel["Kernel()<br/>Central Registry"]
        ServiceId["service_id = 'agent'"]
        AzureChat["AzureChatCompletion<br/>service_id"]
        Settings["PromptExecutionSettings<br/>from_service_id()"]
        FunctionChoice["FunctionChoiceBehavior.Auto()<br/>Auto-invoke plugins"]
    end
    
    subgraph "Agent Configuration"
        Agent["ChatCompletionAgent<br/>DocsAgent"]
        Instructions["instructions:<br/>'helpful assistant'<br/>'uses MCPDocs plugin'<br/>'formats answers clearly'"]
        Plugins["plugins=[mcp_plugin]"]
    end
    
    subgraph "Plugin Registration"
        MCPPlugin["MCPDocsPlugin<br/>mcp_server_url"]
        SearchFunc["@kernel_function<br/>name='search_docs'<br/>description='Search Microsoft Docs'"]
        PluginName["plugin_name='MCPDocs'"]
    end
    
    Kernel -->|add_service| AzureChat
    Kernel -->|get_prompt_execution_settings| Settings
    Settings -->|configure| FunctionChoice
    
    Kernel -->|add_plugin| MCPPlugin
    MCPPlugin -->|register| PluginName
    MCPPlugin -->|expose| SearchFunc
    
    Agent -->|use service| AzureChat
    Agent -->|follow| Instructions
    Agent -->|invoke| Plugins
    
    FunctionChoice -->|enable| Agent
```

The `FunctionChoiceBehavior.Auto()` setting enables automatic plugin invocation when the AI model determines a function call is needed to answer user queries.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:72-87]()

### MCP Client Session Management

The `MCPDocsPlugin` class encapsulates MCP server communication using the official Python SDK. The plugin implements the `@kernel_function` decorator to expose MCP tools as Semantic Kernel functions.

**Class structure:**

| Component | Type | Purpose |
|-----------|------|---------|
| `MCPDocsPlugin.__init__` | Constructor | Stores MCP server URL |
| `search_docs` | Async method | Decorated with `@kernel_function` |
| `streamablehttp_client` | Context manager | Manages HTTP/SSE connection |
| `ClientSession` | Context manager | Handles MCP protocol lifecycle |
| `call_tool` | Async method | Invokes `microsoft_docs_search` tool |

The implementation uses nested async context managers to ensure proper resource cleanup:

```
streamablehttp_client (HTTP/SSE connection)
  └── ClientSession (MCP protocol session)
        └── session.initialize() → session.call_tool()
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:23-46]()

### Azure OpenAI Service Configuration

The application requires four environment variables for Azure OpenAI connectivity:

| Variable | Purpose |
|----------|---------|
| `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` | Model deployment identifier |
| `AZURE_OPENAI_API_KEY` | Authentication credential |
| `AZURE_OPENAI_ENDPOINT` | Service endpoint URL |
| `AZURE_OPENAI_API_VERSION` | API version string |

These credentials are automatically loaded by the `AzureChatCompletion` service through environment variable resolution. The `AzureKeyCredential` class handles secure credential management.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/README.md:40-51](), [09-CaseStudy/docs-mcp/solution/python/scenario2.py:12-13]()

## Implementation Details

### MCPDocsPlugin Class

The `MCPDocsPlugin` class bridges Semantic Kernel's plugin system with the MCP protocol. The `search_docs` method performs the following operations:

1. **Connection establishment:** Creates HTTP streaming client to MCP server URL
2. **Session initialization:** Establishes MCP protocol handshake
3. **Tool invocation:** Calls `microsoft_docs_search` with user question
4. **Response parsing:** Extracts JSON content from tool result
5. **Formatting:** Converts document list to markdown-formatted string

The method handles two response formats:
- JSON arrays containing document objects with `title` and `content` fields
- Plain text responses (fallback)

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:23-46]()

### Application Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Chainlit
    participant Handler as "@cl.on_chat_start"
    participant Session as "cl.user_session"
    participant Kernel
    participant Plugin as "MCPDocsPlugin"
    participant Agent as "ChatCompletionAgent"
    
    User->>Chainlit: Open web application
    Chainlit->>Handler: Trigger initialization
    Handler->>Kernel: Create Kernel()
    Handler->>Kernel: add_service(AzureChatCompletion)
    Handler->>Kernel: add_plugin(MCPDocsPlugin)
    Handler->>Agent: Create ChatCompletionAgent
    Handler->>Session: Store kernel, agent, settings
    Handler->>Chainlit: Send welcome message
    Chainlit->>User: Display UI ready
    
    Note over User,Chainlit: User enters query
    
    User->>Chainlit: Submit question
    Chainlit->>Handler: "@cl.on_message" trigger
    Handler->>Session: Retrieve agent
    Handler->>Agent: invoke(user_query)
    Agent->>Plugin: search_docs(question)
    Plugin-->>Agent: Return formatted docs
    Agent->>Agent: Generate response with docs
    Agent-->>Handler: Stream content chunks
    Handler->>Chainlit: stream_token(chunk)
    Chainlit->>User: Display streaming response
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:69-115]()

### Message Handling Flow

The `handle_message` function processes user queries through several stages:

1. **Session retrieval:** Extracts agent from `cl.user_session`
2. **Input validation:** Checks for empty queries
3. **Response initialization:** Creates placeholder message with "Processing..." status
4. **Agent invocation:** Calls `agent.invoke(user_query)` asynchronously
5. **Streaming output:** Iterates over response chunks using async for loop
6. **Token streaming:** Sends each content chunk via `answer.stream_token()`
7. **Finalization:** Calls `answer.update()` to complete message

The streaming approach provides real-time feedback to users as the AI generates responses, improving perceived responsiveness.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:92-115]()

### Response Content Processing

The implementation handles nested content structures from the agent response:

```python
async for content in agent.invoke(user_query):
    msg = content.content
    if hasattr(msg, "content"):
        msg = msg.content  # Handle nested content objects
    if msg:
        await answer.stream_token(str(msg))
```

This double-unwrapping pattern accommodates Semantic Kernel's response envelope structure, where content may be wrapped in multiple layers depending on the agent's internal processing.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:103-109]()

## Data Flow Architecture

```mermaid
flowchart TB
    subgraph "User Input Processing"
        UserQuery["User Query:<br/>'AI-900 certification, 8 weeks'"]
        ChainlitReceive["Chainlit receives message"]
        ValidateInput["Validate non-empty input"]
    end
    
    subgraph "Agent Processing"
        RetrieveAgent["Retrieve agent from<br/>cl.user_session"]
        InvokeAgent["agent.invoke(user_query)"]
        DetermineIntent["Azure OpenAI:<br/>Parse intent, decide function call"]
    end
    
    subgraph "MCP Tool Execution"
        CallPlugin["Invoke MCPDocsPlugin.search_docs"]
        StreamableClient["Create streamablehttp_client<br/>to learn.microsoft.com/api/mcp"]
        InitSession["Initialize ClientSession"]
        CallTool["session.call_tool(<br/>'microsoft_docs_search',<br/>{'question': query})"]
        ParseResponse["Parse JSON response:<br/>[{title, content}, ...]"]
        FormatMarkdown["Format as markdown:<br/>**title**\\ncontent"]
    end
    
    subgraph "Response Generation"
        AgentSynthesis["Azure OpenAI:<br/>Synthesize docs into<br/>structured response"]
        StreamChunks["Stream response chunks:<br/>async for content"]
        DisplayUI["Update Chainlit UI:<br/>stream_token() for each chunk"]
    end
    
    subgraph "Error Handling"
        CatchException["Try/except wrapper"]
        ErrorMessage["Display error message<br/>in chat"]
    end
    
    UserQuery --> ChainlitReceive
    ChainlitReceive --> ValidateInput
    ValidateInput -->|Valid| RetrieveAgent
    ValidateInput -->|Invalid| ErrorMessage
    
    RetrieveAgent --> InvokeAgent
    InvokeAgent --> DetermineIntent
    DetermineIntent -->|Function call needed| CallPlugin
    
    CallPlugin --> StreamableClient
    StreamableClient --> InitSession
    InitSession --> CallTool
    CallTool --> ParseResponse
    ParseResponse --> FormatMarkdown
    FormatMarkdown -->|Return to agent| AgentSynthesis
    
    AgentSynthesis --> StreamChunks
    StreamChunks --> DisplayUI
    DisplayUI --> UserQuery
    
    CatchException -.monitors.-> InvokeAgent
    CatchException -.monitors.-> CallPlugin
    CatchException -->|On error| ErrorMessage
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:92-115](), [09-CaseStudy/docs-mcp/solution/python/scenario2.py:28-46]()

## Code Organization

### File Structure

```
09-CaseStudy/docs-mcp/solution/python/
├── scenario2.py              # Main Chainlit application
├── requirements.txt          # Python dependencies
├── README.md                 # Setup and usage instructions
└── .env                      # Environment variables (not in repo)
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/README.md:1-98]()

### Dependency Requirements

The application requires three primary Python packages:

| Package | Purpose | Version Source |
|---------|---------|----------------|
| `chainlit` | Web framework for conversational AI | [requirements.txt:1]() |
| `mcp` | Official MCP Python SDK | [requirements.txt:2]() |
| `semantic-kernel` | Microsoft's AI orchestration framework | [requirements.txt:3]() |

**Sources:** [09-CaseStudy/docs-mcp/solution/python/requirements.txt:1-3]()

### Execution Command

The application is launched using Chainlit's CLI:

```bash
chainlit run scenario2.py
```

This command starts a local web server (default: `http://localhost:8000`) and opens the Chainlit interface in the default browser. The server supports hot-reloading during development.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/README.md:32-34]()

## Sample Interaction Flow

When a user submits the query "AI-900 certification, 8 weeks", the system processes it through the following pipeline:

1. **Chainlit captures** the user input and invokes the `handle_message` function
2. **Agent receives** the query and sends it to Azure OpenAI for intent analysis
3. **Azure OpenAI determines** that documentation search is needed and triggers the `search_docs` function
4. **MCPDocsPlugin establishes** HTTP/SSE connection to `learn.microsoft.com/api/mcp`
5. **MCP server** executes `microsoft_docs_search` tool with the query
6. **Plugin formats** the returned documents into markdown structure
7. **Agent synthesizes** the documentation into a week-by-week study plan
8. **Chainlit streams** the response tokens to the browser in real-time
9. **User sees** the formatted study plan appear progressively in the chat interface

The entire flow maintains asynchronous operation, ensuring the web UI remains responsive throughout the processing.

**Sources:** [09-CaseStudy/docs-mcp/README.md:86-101](), [09-CaseStudy/docs-mcp/solution/python/scenario2.py:92-115]()

## Configuration Requirements

### Environment Variables

Create a `.env` file in the `python/` directory with the following structure:

```
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=<your-deployment-name>
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_ENDPOINT=<your-endpoint-url>
AZURE_OPENAI_API_VERSION=<api-version>
```

The application loads these variables automatically through the Azure SDK's environment resolution mechanism.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/README.md:40-49]()

### MCP Server Endpoint

The MCP server URL is hardcoded in the application:

```python
MCP_SERVER_URL = "https://learn.microsoft.com/api/mcp"
```

This endpoint provides access to the Microsoft Learn documentation search tool via the MCP protocol over HTTP/SSE transport.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:18]()

## Error Handling Strategy

The application implements multi-layer error handling:

1. **Input validation:** Checks for empty queries before processing
2. **Connection errors:** Managed by context managers in `streamablehttp_client` and `ClientSession`
3. **Tool invocation errors:** Caught by try-except block in `search_docs` method
4. **Agent invocation errors:** Caught by try-except block in `handle_message` function
5. **Graceful degradation:** Displays error messages in chat UI without crashing the application

All errors are logged and displayed to users through the Chainlit message interface, maintaining a consistent user experience even during failures.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario2.py:92-115](), [09-CaseStudy/docs-mcp/solution/python/scenario2.py:36-46]()

## Comparison with Other Scenarios

| Aspect | Scenario 1 (Console) | Scenario 2 (Chainlit) | Scenario 3 (VS Code) |
|--------|---------------------|----------------------|---------------------|
| **Interface** | Terminal/CLI | Web browser | VS Code editor |
| **Framework** | asyncio only | Chainlit + Semantic Kernel | VS Code extension API |
| **AI Integration** | None | Azure OpenAI | GitHub Copilot |
| **User Experience** | Command-line prompts | Conversational chat | In-editor search panel |
| **Deployment** | Local script | Web server | Extension installation |
| **Use Case** | Quick lookups | Extended research sessions | Developer workflows |

**Sources:** [09-CaseStudy/docs-mcp/README.md:22-165]()

---

