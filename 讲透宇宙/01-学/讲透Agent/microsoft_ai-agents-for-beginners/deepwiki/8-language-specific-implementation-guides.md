<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 8 Language-Specific Implementation Guides · fetched 2026-11-13 -->

# Language-Specific Implementation Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [04-tool-use/code_samples/04-python-agent-framework.ipynb](04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-python-agent-framework.ipynb](05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [07-planning-design/code_samples/07-python-agent-framework.ipynb](07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [08-multi-agent/code_samples/08-python-agent-framework.ipynb](08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [09-metacognition/code_samples/09-python-agent-framework.ipynb](09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [13-agent-memory/13-agent-memory.ipynb](13-agent-memory/13-agent-memory.ipynb)
- [global.json](global.json)
- [translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb](translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb](translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb](translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb](translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb](translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)

</details>



## Purpose and Scope

This page provides practical implementation guides for building AI agents in **Python** and **.NET**, the two primary languages supported in this course. Each language guide covers framework usage patterns, async programming models, plugin development, memory management, and Azure service integration specific to that language ecosystem.

For framework architecture details and selection criteria, see [AI Agent Frameworks](#3). For production deployment patterns independent of language choice, see [Production Deployment](#7).

---

## Language Support Overview

The repository supports dual-language development with distinct framework ecosystems optimized for each language's strengths:

| Language | Primary Frameworks | Typical Use Cases | Notebook Count |
|----------|-------------------|-------------------|----------------|
| **Python** | Semantic Kernel, AutoGen, Azure AI Agent Service | Research, rapid prototyping, data science workflows, Jupyter-based development | ~40+ notebooks |
| **.NET** | Microsoft Agent Framework, Semantic Kernel | Enterprise applications, production systems, strongly-typed workflows, integration with .NET ecosystems | ~15+ notebooks |

Both languages share common infrastructure components (Azure AI Search, Azure OpenAI, GitHub Models) but differ in API patterns, type systems, and concurrency models.

Sources: [requirements.txt:1-31](), [.env.example:1-26]()

---

## Cross-Language Architecture

The following diagram maps how language-specific SDKs interact with shared infrastructure, showing actual class names and package structures from the codebase:

```mermaid
graph TB
    subgraph "Python Ecosystem"
        PythonSDK["semantic_kernel<br/>autogen_agentchat<br/>azure.ai.projects"]
        SKAgent["ChatCompletionAgent"]
        AGAgent["AssistantAgent"]
        AAAgent["AIProjectClient"]
        
        PythonSDK --> SKAgent
        PythonSDK --> AGAgent
        PythonSDK --> AAAgent
    end
    
    subgraph ".NET Ecosystem"
        DotNetSDK["Microsoft.Agents.AI<br/>Microsoft.Extensions.AI"]
        AIAgent["AIAgent"]
        AIFunctionFactory["AIFunctionFactory"]
        
        DotNetSDK --> AIAgent
        DotNetSDK --> AIFunctionFactory
    end
    
    subgraph "Shared Azure Services"
        GitHubModels["GitHub Models API<br/>base_url: models.inference.ai.azure.com"]
        AzureOpenAI["Azure OpenAI Service<br/>AZURE_OPENAI_ENDPOINT"]
        AzureSearch["Azure AI Search<br/>SearchClient"]
        Redis["Redis Cache<br/>Session Memory"]
    end
    
    SKAgent --> GitHubModels
    SKAgent --> AzureOpenAI
    SKAgent --> AzureSearch
    
    AGAgent --> GitHubModels
    AGAgent --> AzureOpenAI
    
    AAAgent --> AzureOpenAI
    AAAgent --> AzureSearch
    
    AIAgent --> GitHubModels
    AIAgent --> AzureOpenAI
    AIFunctionFactory --> AIAgent
```

**Key Observations:**
- **Python dominates** notebook count due to Jupyter ecosystem and data science focus
- **.NET emphasizes** workflow orchestration and enterprise patterns
- **Authentication** uses identical environment variables across languages (`GITHUB_TOKEN`, `AZURE_OPENAI_API_KEY`)
- **Service clients** (`SearchClient`, `AsyncOpenAI`) provide language-idiomatic APIs to same underlying services

Sources: [requirements.txt:1-31](), [02-semantic-kernel.ipynb:27-42](), [02-autogen.ipynb:27-37](), [14-human-loop.ipynb:99-124](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:67-76]()

---

## Common Implementation Patterns

### Environment Configuration Pattern

Both languages use `.env` files for configuration but load them differently:

**Python Pattern:**
```python
from dotenv import load_dotenv
load_dotenv()

# Access via os.environ or os.getenv()
github_token = os.getenv("GITHUB_TOKEN")
endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
```

**.NET Pattern:**
```csharp
// Extract configuration from environment variables
var github_endpoint = Environment.GetEnvironmentVariable("GH_ENDPOINT") ?? "https://models.github.ai/inference";
var github_model_id = Environment.GetEnvironmentVariable("GH_MODEL_ID") ?? "openai/gpt-5-mini";
var github_token = Environment.GetEnvironmentVariable("GH_TOKEN") ?? throw new InvalidOperationException("GH_TOKEN is not set.");
```

All samples consistently use these environment variables defined in [.env.example:1-26]():
- `GITHUB_TOKEN` - GitHub Models authentication
- `GITHUB_ENDPOINT` - Base URL for inference API  
- `AZURE_OPENAI_*` - Azure OpenAI service configuration
- `AZURE_SEARCH_*` - Azure AI Search endpoints
- `PROJECT_ENDPOINT` - Azure AI Foundry project endpoint

Sources: [.env.example:1-26](), [02-semantic-kernel.ipynb:103-119](), [14-human-loop.ipynb:126-133](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:45-51]()

### Async/Await Execution Pattern

Both languages use async patterns but with different syntax:

**Python (async/await):**
```python
async def main():
    thread: ChatHistoryAgentThread | None = None
    
    async for response in agent.invoke_stream(
        messages=user_input,
        thread=thread,
    ):
        thread = response.thread
        print(response)
```

**.NET (Task-based):**
```csharp
await foreach (var update in agent.RunStreamingAsync("Plan me a day trip", session))
{
    await Task.Delay(10);
    Console.Write(update);
}
```

Both patterns enable **streaming responses**, **cancellation**, and **concurrent operations**, but .NET uses `Task<T>` while Python uses `Coroutine[T]`.

Sources: [04-semantic-kernel-tool.ipynb:186-292](), [14-human-loop.ipynb:99-134](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:82-86]()

---

## Python-Specific Patterns

### Package Import Structure

Python notebooks follow a consistent import pattern across all frameworks:

```mermaid
graph LR
    subgraph "Core Imports (All Notebooks)"
        os["import os"]
        json["import json"]
        dotenv["from dotenv import load_dotenv"]
        typing["from typing import Annotated"]
    end
    
    subgraph "Semantic Kernel Imports"
        SKAgent["from semantic_kernel.agents import ChatCompletionAgent"]
        SKThread["from semantic_kernel.agents import ChatHistoryAgentThread"]
        SKConnector["from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion"]
        SKFunction["from semantic_kernel.functions import kernel_function"]
        SKContents["from semantic_kernel.contents import FunctionCallContent, StreamingTextContent"]
    end
    
    subgraph "AutoGen Imports"
        AGAgent["from autogen_agentchat.agents import AssistantAgent"]
        AGMessage["from autogen_agentchat.messages import TextMessage"]
        AGClient["from autogen_ext.models.azure import AzureAIChatCompletionClient"]
        AGCore["from autogen_core import CancellationToken"]
    end
    
    subgraph "Azure AI Imports"
        AzureProject["from azure.ai.projects import AIProjectClient"]
        AzureTools["from azure.ai.agents.models import CodeInterpreterTool"]
        AzureIdentity["from azure.identity import DefaultAzureCredential"]
    end
    
    subgraph "Display Utilities"
        IPython["from IPython.display import display, HTML"]
    end
```

**Framework Detection Pattern:**

The choice of imports indicates which framework a notebook uses:
- **Semantic Kernel**: Imports `semantic_kernel.agents.ChatCompletionAgent`
- **AutoGen**: Imports `autogen_agentchat.agents.AssistantAgent`  
- **Azure AI Agent Service**: Imports `azure.ai.projects.AIProjectClient`

Sources: [04-semantic-kernel-tool.ipynb:18-37](), [02-autogen.ipynb:27-37](), [02-azureaiagent.ipynb:9-17]()

### Plugin Development with @kernel_function

Semantic Kernel plugins use the `@kernel_function` decorator to expose Python functions as AI-callable tools:

```mermaid
graph TD
    PluginClass["class DestinationsPlugin"]
    Decorator["@kernel_function(description='...')"]
    Function["def get_destinations(self) -> Annotated[str, ...]"]
    Registration["plugins=[DestinationsPlugin()]"]
    Agent["ChatCompletionAgent(service=..., plugins=...)"]
    
    PluginClass --> Decorator
    Decorator --> Function
    Function --> Registration
    Registration --> Agent
    
    Agent -.Auto-generates schema.-> LLM["LLM Function Calling"]
    LLM -.Invokes.-> Function
```

**Example from codebase:**

The pattern in [04-semantic-kernel-tool.ipynb:57-82]() shows:
1. Define plugin class with descriptive docstring
2. Decorate methods with `@kernel_function(description="...")`
3. Use `Annotated[ReturnType, "Description"]` for type hints
4. Pass plugin instance to `ChatCompletionAgent(plugins=[...])`

The `@kernel_function` decorator:
- Automatically generates JSON schema for function calling
- Handles serialization/deserialization of parameters
- Provides metadata for LLM to understand tool purpose
- Enables automatic invocation during agent execution

Sources: [04-semantic-kernel-tool.ipynb:57-82](), [05-semantic-kernel-azuresearch.ipynb:94-155]()

### Streaming Response Handling

Python notebooks consistently use `async for` to handle streaming responses with content type inspection:

```mermaid
graph TD
    InvokeStream["agent.invoke_stream(messages=..., thread=...)"]
    AsyncFor["async for response in ..."]
    CheckType["isinstance(item, ContentType)?"]
    
    InvokeStream --> AsyncFor
    AsyncFor --> CheckType
    
    CheckType -->|FunctionCallContent| AccumulateArgs["argument_buffer += item.arguments"]
    CheckType -->|FunctionResultContent| DisplayResult["function_calls.append(item.result)"]
    CheckType -->|StreamingTextContent| AppendText["full_response.append(item.text)"]
    
    AccumulateArgs --> CheckType
    DisplayResult --> CheckType
    AppendText --> CheckType
```

**Implementation Pattern:**

[04-semantic-kernel-tool.ipynb:186-292]() demonstrates the canonical streaming pattern:
1. Initialize buffers (`full_response`, `function_calls`, `argument_buffer`)
2. Iterate with `async for response in agent.invoke_stream(...)`
3. Inspect `response.items` for content type
4. Accumulate `FunctionCallContent.arguments` until complete
5. Display `FunctionResultContent.result` when received
6. Append `StreamingTextContent.text` to response buffer
7. Update `thread = response.thread` for conversation continuity

This pattern enables:
- **Progressive rendering** of LLM output
- **Function call transparency** (show tool invocations to user)
- **Context preservation** via thread management
- **Error handling** at granular content level

Sources: [04-semantic-kernel-tool.ipynb:186-292](), [02-semantic-kernel.ipynb:166-243](), [05-semantic-kernel-azuresearch.ipynb:243-326]()

### ChatHistoryAgentThread for Memory

Python Semantic Kernel uses `ChatHistoryAgentThread` for conversation state management:

```python
# Initialize thread
thread: ChatHistoryAgentThread | None = None

# Thread automatically created on first invoke
async for response in agent.invoke_stream(messages=user_input, thread=thread):
    thread = response.thread  # Thread returned with conversation history
    
# Thread persists across multiple turns
for user_input in user_inputs:
    async for response in agent.invoke_stream(messages=user_input, thread=thread):
        thread = response.thread  # History accumulates
```

The `thread` object:
- Stores full conversation history (user + assistant messages)
- Automatically passed to LLM on subsequent calls
- Returned by `invoke_stream()` for persistence
- Supports `.delete()` for cleanup

Sources: [04-semantic-kernel-tool.ipynb:186-292](), [01-semantic-kernel.ipynb:160-187]()

### AutoGen Multi-Agent Pattern

AutoGen uses a different architecture focused on message-based agent communication:

```mermaid
graph LR
    Client["AzureAIChatCompletionClient(model='gpt-4o-mini')"]
    Agent["AssistantAgent(model_client=..., system_message=...)"]
    Message["TextMessage(content=..., source='user')"]
    OnMessages["agent.on_messages([message], CancellationToken())"]
    Response["response.chat_message.content"]
    
    Client --> Agent
    Message --> OnMessages
    Agent --> OnMessages
    OnMessages --> Response
```

**Key Differences from Semantic Kernel:**

| Aspect | Semantic Kernel | AutoGen |
|--------|----------------|---------|
| **Agent Creation** | `ChatCompletionAgent(service=..., plugins=...)` | `AssistantAgent(model_client=..., tools=...)` |
| **Message Format** | String or `ChatMessage` | `TextMessage(content=..., source=...)` |
| **Execution** | `invoke_stream(messages=...)` | `on_messages([messages], CancellationToken())` |
| **Response** | Streaming with `async for` | Single `response.chat_message.content` |
| **Memory** | `ChatHistoryAgentThread` | Agent state managed internally |

The AutoGen pattern emphasizes:
- **Event-driven** agent coordination
- **Message passing** between agents
- **Multi-agent teamwork** (not shown in basic sample)
- **Cancellation tokens** for workflow control

Sources: [02-autogen.ipynb:54-156](), [05-autogen-chromadb.ipynb:63-106]()

### Azure AI Search Integration

Python samples demonstrate vector database integration using `azure-search-documents`:

```mermaid
graph TD
    IndexClient["SearchIndexClient(endpoint=..., credential=...)"]
    CreateIndex["create_index(SearchIndex(fields=[...]))"]
    SearchClient["SearchClient(endpoint=..., index_name=..., credential=...)"]
    
    IndexClient --> CreateIndex
    CreateIndex --> SearchClient
    
    SearchClient --> Upload["upload_documents(documents=[...])"]
    SearchClient --> Query["search(query_texts=[...], n_results=...)"]
    
    Query --> Results["results['documents'][0]"]
    Results --> ContextString["context_strings.append(doc)"]
    ContextString --> AugmentedPrompt["f'Context: {context}\\n\\nQuery: {query}'"]
    AugmentedPrompt --> Agent["agent.invoke_stream(messages=augmented_prompt)"]
```

**Implementation in [05-semantic-kernel-azuresearch.ipynb:167-217]():**

1. **Index Schema Definition** (lines 188-194):
   - `SimpleField(name="id", type=SearchFieldDataType.String, key=True)`
   - `SearchableField(name="content", type=SearchFieldDataType.String)`

2. **Client Initialization** (lines 177-186):
   ```python
   search_client = SearchClient(
       endpoint=search_service_endpoint,
       index_name=index_name,
       credential=AzureKeyCredential(search_api_key)
   )
   ```

3. **Document Upload** (line 216):
   ```python
   search_client.upload_documents(documents)
   ```

4. **Retrieval in Plugin** (lines 115-124):
   ```python
   @kernel_function(description="Retrieve documents...")
   def get_retrieval_context(self, query: str) -> str:
       results = self.search_client.search(query)
       context_strings = [f"Document: {result['content']}" for result in results]
       return "\n\n".join(context_strings)
   ```

This pattern enables:
- **Persistent document storage** (survives notebook restarts)
- **Semantic search** over unstructured data
- **Context augmentation** for RAG patterns
- **Scalable retrieval** using Azure infrastructure

Sources: [05-semantic-kernel-azuresearch.ipynb:167-217](), [13-agent-memory.ipynb:154-191]()

### Memory Systems: Mem0 + Azure AI Search

Advanced Python samples combine `mem0ai` with Azure AI Search for persistent agent memory:

```mermaid
graph TD
    Mem0["Memory(config={<br/>'vector_store': {<br/>'provider': 'azure_ai_search'<br/>}})"]
    
    Add["memory.add(messages=[...], user_id='alice')"]
    Search["memory.search(query='...', user_id='alice')"]
    GetAll["memory.get_all(user_id='alice')"]
    
    Mem0 --> Add
    Mem0 --> Search
    Mem0 --> GetAll
    
    Add -.stores in.-> AzureSearch["Azure AI Search<br/>Index: mem0-memories"]
    Search -.retrieves from.-> AzureSearch
    GetAll -.retrieves from.-> AzureSearch
    
    Plugin["class MemoryPlugin"]
    KernelFunc["@kernel_function(description='Remember user preference')"]
    AddMemory["memory.add(messages=[...], user_id=user_id)"]
    
    Plugin --> KernelFunc
    KernelFunc --> AddMemory
    AddMemory --> Mem0
```

**Configuration Pattern from [13-agent-memory.ipynb:154-191]():**

```python
# Mem0 configuration with Azure AI Search backend
config = {
    "llm": {
        "provider": "azure_openai",
        "config": {
            "model": azure_openai_deployment,
            "azure_endpoint": azure_openai_endpoint,
            "api_key": azure_openai_api_key,
        }
    },
    "vector_store": {
        "provider": "azure_ai_search",
        "config": {
            "search_service_endpoint": search_service_endpoint,
            "api_key": search_api_key,
            "index_name": memory_index_name,
        }
    },
    "embedder": {
        "provider": "azure_openai",
        "config": {
            "model": "text-embedding-ada-002",
            "azure_endpoint": azure_openai_endpoint,
            "api_key": azure_openai_api_key,
        }
    }
}

memory = Memory.from_config(config)
```

**Memory Types Tracked:**
- **Short-term**: Current conversation context
- **Long-term**: User preferences across sessions
- **Episodic**: Past interactions and events
- **Entity**: Facts about people, places, things
- **Persona**: User characteristics and style

Sources: [13-agent-memory.ipynb:154-191]()

---

## .NET-Specific Patterns

### Microsoft Agent Framework Architecture

The .NET ecosystem centers on the `Microsoft.Agents.AI` and `Microsoft.Extensions.AI` packages with strong typing and workflow orchestration:

```mermaid
graph TB
    subgraph "Core Framework Classes"
        AIAgent["AIAgent"]
        AIFunctionFactory["AIFunctionFactory.Create(toolFunction)"]
        OpenAIClient["OpenAIClient(ApiKeyCredential, OpenAIClientOptions)"]
        IChatClient["IChatClient"]
    end
    
    subgraph "Agent Configuration"
        AgentName["name: AGENT_NAME"]
        AgentInstructions["instructions: AGENT_INSTRUCTIONS"]
        AgentTools["tools: [AIFunctionFactory.Create(...)]"]
    end
    
    subgraph "Execution"
        CreateSessionAsync["agent.CreateSessionAsync()"]
        RunStreamingAsync["agent.RunStreamingAsync(user_input, session)"]
    end
    
    OpenAIClient --> IChatClient
    IChatClient --> AIAgent
    AIFunctionFactory --> AgentTools
    
    AIAgent --> AgentName
    AIAgent --> AgentInstructions
    AIAgent --> AgentTools
    
    AIAgent --> CreateSessionAsync
    CreateSessionAsync --> RunStreamingAsync
```

**Fundamental Pattern from [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:67-76]():**

```csharp
// Initialize OpenAI Client with GitHub Models Configuration
var openAIClient = new OpenAIClient(new ApiKeyCredential(github_token), openAIOptions);

// Create AI Agent with Travel Planning Capabilities
AIAgent agent = openAIClient
    .GetChatClient(github_model_id)
    .AsIChatClient()
    .AsAIAgent(
        instructions: "You are a helpful AI Agent that can help plan vacations for customers at random destinations",
        tools: [AIFunctionFactory.Create(GetRandomDestination)]
    );
```

Sources: [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:67-76](), [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:93-100]()

### Tool Definition with `[Description]`

.NET samples define tools using static methods decorated with `[Description]` attributes, which the `AIFunctionFactory` uses to generate function schemas:

```csharp
// Tool Function: Random Destination Generator
[Description("Provides a random vacation destination. Returns a city and country.")]
static string GetRandomDestination()
{
    var destinations = new List<string>
    {
        "Paris, France",
        "Tokyo, Japan",
        // ... more destinations
    };
    var random = new Random();
    int index = random.Next(destinations.Count);
    return destinations[index];
}

// Tool Function: User Preference Storage
[Description("Saves user preferences for trip planning. Use this when the user specifies preferences like budget level (budget/moderate/luxury), trip style (adventure/relaxation/cultural), or duration preference.")]
static string SaveUserPreference(
    [Description("The type of preference being saved, e.g., 'budget', 'style', 'duration'")] string preferenceType,
    [Description("The value of the preference")] string preferenceValue)
{
    Console.WriteLine($"\n[TRANSPARENCY] Saving preference: {preferenceType} = {preferenceValue}");
    return $"Preference saved: {preferenceType} is now set to '{preferenceValue}'. I will remember this for future suggestions.";
}
```

**Key aspects:**
- `[Description]` attribute on the method provides the tool's overall purpose to the LLM.
- `[Description]` attribute on parameters provides details for each argument, enabling the LLM to correctly extract values.
- `AIFunctionFactory.Create(MethodName)` registers the method as a callable tool for the `AIAgent`.

Sources: [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:19-43](), [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:26-58]()

### Conversation Session Management

The `.NET` `AIAgent` uses `AgentSession` to maintain conversation context across multiple turns:

```csharp
// Create Conversation Session for Context Management
await using var session = await agent.CreateSessionAsync();

// First interaction
await foreach (var update in agent.RunStreamingAsync("Hello", session))
{
    Console.Write(update);
}

// Subsequent interaction, using the same session
await foreach (var update in agent.RunStreamingAsync("I prefer luxury travel and cultural experiences.", session))
{
    Console.Write(update);
}
```

The `AgentSession` object:
- Stores the history of messages exchanged within a conversation.
- Ensures the agent remembers previous interactions and maintains conversational state.
- Is passed to `RunStreamingAsync` to continue the conversation contextually.

Sources: [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131-131](), [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:106-106]()

---

## Framework-Specific Integration Patterns

### GitHub Models Client Configuration

Both languages use identical GitHub Models authentication but with different client libraries:

**Python (Semantic Kernel):**
```python
from openai import AsyncOpenAI
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion

client = AsyncOpenAI(
    api_key=os.environ["GITHUB_TOKEN"],
    base_url="https://models.inference.ai.azure.com/"
)

chat_completion_service = OpenAIChatCompletion(
    ai_model_id="gpt-4o-mini",
    async_client=client,
)
```

**Python (AutoGen):**
```python
from autogen_ext.models.azure import AzureAIChatCompletionClient
from azure.core.credentials import AzureKeyCredential

client = AzureAIChatCompletionClient(
    model="gpt-4o-mini",
    endpoint="https://models.inference.ai.azure.com",
    credential=AzureKeyCredential(os.getenv("GITHUB_TOKEN")),
    model_info={
        "json_output": True,
        "function_calling": True,
        "vision": True,
        "family": "unknown",
    },
)
```

**.NET (Microsoft Agent Framework):**
```csharp
// Configure OpenAI Client Options
var openAIOptions = new OpenAIClientOptions()
{
    Endpoint = new Uri(github_endpoint)
};

var openAIClient = new OpenAIClient(new ApiKeyCredential(github_token), openAIOptions);
```

All three patterns:
- Use `GITHUB_TOKEN` from environment
- Point to `https://models.inference.ai.azure.com`
- Support same model IDs (`gpt-4o-mini`, `gpt-4o`)
- Enable function calling capabilities

Sources: [02-semantic-kernel.ipynb:103-119](), [02-autogen.ipynb:54-76](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:54-63]()

### Azure OpenAI Client Configuration

For production deployments, samples use Azure OpenAI Service:

**Python (Azure AI Search + OpenAI):**
```python
from azure.identity import DefaultAzureCredential
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion

# Azure OpenAI configuration
azure_openai_deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT_NAME")
azure_openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
azure_openai_api_key = os.getenv("AZURE_OPENAI_API_KEY")

chat_completion_service = AzureChatCompletion(
    deployment_name=azure_openai_deployment,
    endpoint=azure_openai_endpoint,
    api_key=azure_openai_api_key,
)
```

**Python (Azure AI Agent Service):**
```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project_endpoint = os.environ["PROJECT_ENDPOINT"]

project_client = AIProjectClient(
    endpoint=project_endpoint,
    credential=DefaultAzureCredential(),  # Uses Azure AD authentication
)
```

**Environment Variables Required:**
- `AZURE_OPENAI_ENDPOINT` - Azure OpenAI resource endpoint
- `AZURE_OPENAI_API_KEY` - API key (or use DefaultAzureCredential)
- `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` - Deployment name (e.g., "gpt-4o")
- `AZURE_OPENAI_API_VERSION` - API version (e.g., "2024-02-15-preview")
- `PROJECT_ENDPOINT` - Azure AI Foundry project endpoint (for Agent Service)

Sources: [13-agent-memory.ipynb:119-142](), [02-azureaiagent.ipynb:21-34]()

---

## Code Organization Patterns

### Notebook Structure

All language implementations follow consistent notebook organization:

```mermaid
graph TD
    Title["# Framework Name + Pattern Name"]
    Imports["## Import the Needed Packages"]
    Client["## Creating the Client"]
    Plugin["## Creating the Plugins/Tools"]
    Agent["## Creating the Agent"]
    Run["## Running the Agent"]
    Output["## Expected Output"]
    
    Title --> Imports
    Imports --> Client
    Client --> Plugin
    Plugin --> Agent
    Agent --> Run
    Run --> Output
```

**Standard Sections:**

1. **Title Cell** - Markdown with lesson number and framework name
2. **Import Section** - All package imports with comments
3. **Client Configuration** - Model endpoint setup (GitHub Models or Azure OpenAI)
4. **Plugin/Tool Definition** - `@kernel_function` or `[Description]` decorated functions
5. **Agent Creation** - Framework-specific agent instantiation
6. **Execution Loop** - `async def main()` or `await foreach` with streaming response handling
7. **Output Examples** - Expected results in markdown

This structure ensures:
- **Reproducibility** - Clear setup steps
- **Learning progression** - Build complexity gradually
- **Self-contained examples** - Each notebook runs independently
- **Consistent patterns** - Easy to compare frameworks

Sources: [04-semantic-kernel-tool.ipynb:1-50](), [02-autogen.ipynb:1-50](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:1-10]()

### Display Utilities for Notebooks

Python notebooks use `IPython.display` for rich HTML formatting:

```python
from IPython.display import display, HTML

# Function call display
display(HTML(f"""
    <div style='padding: 15px; background: #e3f2fd; border-left: 4px solid #2196f3;'>
        <strong>🔍 Tool Invoked:</strong> hotel_booking("{destination}")
    </div>
"""))

# Condition check display
display(HTML(f"""
    <div style='padding: 12px; background: #c8e6c9; border-left: 4px solid #4caf50;'>
        <strong>✅ Condition Check:</strong> has_availability = <strong>{result.has_availability}</strong>
    </div>
"""))

# Error display
display(HTML(f"""
    <div style='padding: 12px; background: #ffcdd2; border-left: 4px solid #f44336;'>
        <strong>⚠️ Error:</strong> {str(e)}
    </div>
"""))
```

**Common Styling Patterns:**
- **Blue (#e3f2fd)** - Tool invocations
- **Green (#c8e6c9)** - Successful checks
- **Red (#ffcdd2)** - Errors
- **Orange/Yellow (gradient)** - Priority/special status

This provides:
- **Visual workflow tracking** - See execution flow in real-time
- **Debugging aid** - Identify where errors occur
- **Educational clarity** - Highlight important concepts
- **Professional appearance** - Polished notebook output

Sources: [14-conditional-workflow.ipynb:138-162](), [14-human-loop.ipynb:254-260](), [14-middleware.ipynb:189-254]()

---

## Language Selection Guidance

| Decision Factor | Choose Python | Choose .NET |
|----------------|---------------|-------------|
| **Primary Use Case** | Research, data science, rapid prototyping, Jupyter workflows | Enterprise applications, production systems, business process automation |
| **Framework Preference** | Semantic Kernel, AutoGen, Azure AI Agent Service | Microsoft Agent Framework, Semantic Kernel (.NET) |
| **Type Safety Needs** | Dynamic typing acceptable, prefer flexibility | Strong typing required, compile-time validation |
| **Existing Codebase** | Python/Flask/Django/FastAPI | ASP.NET/Blazor/.NET MAUI |
| **Team Expertise** | Data scientists, ML engineers | Enterprise developers, .NET architects |
| **Development Speed** | Fastest iteration (REPL, notebooks) | Slower initial setup, faster debugging |
| **Workflow Complexity** | Simple to moderate agent chains | Complex multi-step business processes with HITL |
| **Deployment Target** | Cloud functions, notebooks, APIs | Azure App Service, Kubernetes, Windows services |
| **Observability Needs** | Built-in with Langfuse/OpenLit | Built-in with OpenTelemetry + Azure Monitor |

**Recommendation:**
- **Start with Python** for learning and prototyping (60+ notebooks available)
- **Migrate to .NET** for production if you need workflow orchestration, middleware, or enterprise integration
- **Use both** - Python for data processing/RAG, .NET for workflow coordination

Sources: [requirements.txt:1-31](), [14-conditional-workflow.ipynb:1-400](), [02-semantic-kernel.ipynb:1-267]()

---

## Common Pitfalls and Solutions

### Python-Specific Issues

**Issue: Streaming Response Buffer Management**

```python
# ❌ WRONG - Loses function call context
async for response in agent.invoke_stream(...):
    for item in response.items:
        if isinstance(item, StreamingTextContent):
            print(item.text)  # Missing function calls!

# ✅ CORRECT - Track all content types
argument_buffer = ""
function_calls = []
full_response = []

async for response in agent.invoke_stream(...):
    for item in response.items:
        if isinstance(item, FunctionCallContent):
            if item.function_name:
                current_function_name = item.function_name
            if isinstance(item.arguments, str):
                argument_buffer += item.arguments
        elif isinstance(item, FunctionResultContent):
            # Process accumulated arguments
            function_calls.append(f"Function: {current_function_name}({argument_buffer})")
            argument_buffer = ""
        elif isinstance(item, StreamingTextContent):
            full_response.append(item.text)
```

Sources: [04-semantic-kernel-tool.ipynb:207-260]()

**Issue: Thread Memory Not Persisting**

```python
# ❌ WRONG - Thread not updated
thread = None
async for response in agent.invoke_stream(messages=input1, thread=thread):
    print(response)  # thread still None!

# Next call has no memory
async for response in agent.invoke_stream(messages=input2, thread=thread):
    print(response)  # No context from input1

# ✅ CORRECT - Update thread on each response
thread = None
async for response in agent.invoke_stream(messages=input1, thread=thread):
    thread = response.thread  # Capture updated thread
    print(response)

# Thread now contains input1 context
async for response in agent.invoke_stream(messages=input2, thread=thread):
    thread = response.thread
    print(response)
```

Sources: [04-semantic-kernel-tool.ipynb:186-292]()

### .NET-Specific Issues

**Issue: Missing `AgentSession` for Context**

```csharp
// ❌ WRONG - No session, agent loses context
// await using var session = await agent.CreateSessionAsync(); // Missing!

// First interaction
await foreach (var update in agent.RunStreamingAsync("Hello")) // No session passed
{
    Console.Write(update);
}

// Subsequent interaction, agent has no memory of "Hello"
await foreach (var update in agent.RunStreamingAsync("I prefer luxury travel and cultural experiences."))
{
    Console.Write(update);
}

// ✅ CORRECT - Use AgentSession for context
await using var session = await agent.CreateSessionAsync();

// First interaction
await foreach (var update in agent.RunStreamingAsync("Hello", session))
{
    Console.Write(update);
}

// Subsequent interaction, agent remembers previous messages
await foreach (var update in agent.RunStreamingAsync("I prefer luxury travel and cultural experiences.", session))
{
    Console.Write(update);
}
```

Sources: [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131-131](), [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:106-106]()

**Issue: Incorrect Tool Definition**

```csharp
// ❌ WRONG - Missing [Description] attribute, LLM won't know when to call
static string GetRandomDestination()
{
    return "Some destination";
}

// ✅ CORRECT - Add [Description] for LLM to understand tool purpose
[Description("Provides a random vacation destination.")]
static string GetRandomDestination()
{
    return "Some destination";
}
```

Sources: [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:19-19]()

---

## Performance Considerations

### Async Execution Best Practices

Both languages benefit from proper async patterns:

**Python:**
- Use `async for` for streaming responses (avoid blocking)
- Gather concurrent operations with `asyncio.gather()`
- Don't mix sync/async code (causes thread blocking)
- Use `nest_asyncio` if running in Jupyter with existing event loop

**Example from [05-autogen-chromadb.ipynb:22]():**
```python
import nest_asyncio
nest_asyncio.apply()  # Required for Jupyter notebooks
```

**.NET:**
- Use `await foreach` for streaming
- Avoid `Task.Wait()` or `Task.Result` (causes deadlocks)
- Use `ConfigureAwait(false)` in library code
- Leverage `IAsyncEnumerable<T>` for streaming

Sources: [05-autogen-chromadb.ipynb:22](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:82-86]()

### Memory Management

**Python:**
- Explicitly delete threads: `await thread.delete() if thread else None`
- Clear large context buffers between user inputs
- Use `gc.collect()` for long-running notebook sessions

**Example from [01-semantic-kernel.ipynb:184-186]():**
```python
# Clean up the thread
await thread.delete() if thread else None
```

**.NET:**
- Dispose `AgentSession` objects when no longer needed using `await using var session = ...`
- Limit conversation history size for long sessions by managing the `AgentSession` content.

Sources: [01-semantic-kernel.ipynb:184-186](), [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131-131]()

---

## Summary

This guide has covered language-specific patterns for implementing AI agents in **Python** and **.NET**, including:

**Python Ecosystem:**
- Semantic Kernel with `@kernel_function` plugins and `ChatHistoryAgentThread`
- AutoGen with event-driven `AssistantAgent` and message passing
- Azure AI Agent Service with `AIProjectClient` for managed deployments
- Azure AI Search integration for RAG patterns
- Mem0 for persistent agent memory

**.NET Ecosystem:**
- Microsoft Agent Framework with `AIAgent` for core agent functionality
- `[Description]` attributes for tool definition
- `AgentSession` for conversation context management
- Streaming responses with `await foreach`

Both languages share:
- GitHub Models and Azure OpenAI authentication
- Azure AI Search for vector storage
- OpenTelemetry for observability
- Consistent environment variable patterns

For detailed framework comparisons, see [AI Agent Frameworks](#3). For production deployment strategies, see [Production Deployment](#7). For specific implementation examples in your chosen language, see [Python Development Guide](#8.1) or [.NET Development Guide](#8.2).

---

