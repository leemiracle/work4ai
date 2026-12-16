<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · extra page Azure AI Foundry Integration · fetched 2026-11-13 -->

# Azure AI Foundry Integration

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



This document explains how to integrate Model Context Protocol (MCP) servers with Azure AI Foundry agents, enabling enterprise AI applications to leverage standardized external data sources and tools. For general Azure integration patterns including Azure OpenAI and Azure ML, see [6.1](#6.1). For authentication details including Entra ID and OAuth2, see [5.2](#5.2).

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:1-11]()

## Overview

Azure AI Foundry provides an agent framework that combines LLM capabilities with tool orchestration. The MCP integration allows Foundry agents to access external MCP servers (such as Microsoft Learn, custom enterprise services, or community MCP servers) through a standardized protocol. This integration supports both Python and .NET SDKs with keyless authentication via `DefaultAzureCredential`.

**Regional Requirements:** MCP support in Azure AI Foundry Agent Service is currently available only in: `westus`, `westus2`, `uaenorth`, `southindia`, and `switzerlandnorth`.

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:1-32]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code<br/>(Python/C#)"]
    end
    
    subgraph "Azure AI Foundry SDK"
        APC["AIProjectClient<br/>(Python)"]
        PAC["PersistentAgentsClient<br/>(.NET)"]
        AgentAdmin["agents_client or<br/>Administration"]
    end
    
    subgraph "Agent Components"
        PA["PersistentAgent"]
        Thread["PersistentAgentThread"]
        Messages["Messages API"]
        Runs["Runs API"]
    end
    
    subgraph "MCP Integration Layer"
        MCPTool["McpTool (Python)<br/>MCPToolDefinition (.NET)"]
        MCPResource["MCPToolResource"]
        ToolApproval["ToolApproval /<br/>RequiredMcpToolCall"]
    end
    
    subgraph "External MCP Servers"
        MSLearn["Microsoft Learn<br/>learn.microsoft.com/api/mcp"]
        CustomMCP["Custom MCP Servers"]
    end
    
    subgraph "Authentication"
        DAC["DefaultAzureCredential"]
        Headers["Custom Headers<br/>(optional)"]
    end
    
    App --> APC
    App --> PAC
    APC --> AgentAdmin
    PAC --> AgentAdmin
    
    AgentAdmin --> PA
    PA --> Thread
    Thread --> Messages
    Thread --> Runs
    
    PA --> MCPTool
    MCPTool --> MCPResource
    Runs --> ToolApproval
    
    MCPTool --> MSLearn
    MCPTool --> CustomMCP
    
    MCPResource --> Headers
    APC --> DAC
    PAC --> DAC
    
    DAC -.->|authenticates| APC
    DAC -.->|authenticates| PAC
```

**Architecture Overview**

The integration consists of three primary layers: the SDK client layer (`AIProjectClient` or `PersistentAgentsClient`), the agent orchestration layer (`PersistentAgent`, threads, messages, runs), and the MCP integration layer (`McpTool`/`MCPToolDefinition` with tool approvals). Authentication flows through `DefaultAzureCredential` for keyless access.

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:41-99](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:117-178](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:129-166]()

## Core Components and Classes

### SDK Client Classes

| Language | Client Class | Authentication | Purpose |
|----------|-------------|----------------|---------|
| Python | `AIProjectClient` | `DefaultAzureCredential()` | Primary entry point for Azure AI Projects |
| .NET | `PersistentAgentsClient` | `new DefaultAzureCredential()` | Main client for agent operations |

The client initialization pattern differs between languages but provides equivalent functionality:

**Python:**
```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project_client = AIProjectClient(
    endpoint="https://your-project.services.ai.azure.com/api/projects/your-project",
    credential=DefaultAzureCredential()
)
```

**.NET:**
```csharp
using Azure.AI.Agents.Persistent;
using Azure.Identity;

PersistentAgentsClient agentClient = new(
    "https://your-project.services.ai.azure.com/api/projects/your-project",
    new DefaultAzureCredential()
);
```

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:52-88](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:175-178](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:150-166]()

### MCP Tool Definition Classes

```mermaid
graph LR
    subgraph "Python MCP Components"
        PyMcpTool["McpTool"]
        PyServerLabel["server_label: str"]
        PyServerUrl["server_url: str"]
        PyAllowedTools["allowed_tools: list"]
        PyDefinitions["definitions property"]
        PyResources["resources property"]
        PyHeaders["headers dict"]
    end
    
    subgraph ".NET MCP Components"
        NetMCPDef["MCPToolDefinition"]
        NetServerLabel["server_label: string"]
        NetServerUrl["server_url: string"]
        NetMCPRes["MCPToolResource"]
        NetToolRes["ToolResources"]
        NetHeaders["Headers dict"]
    end
    
    PyMcpTool --> PyServerLabel
    PyMcpTool --> PyServerUrl
    PyMcpTool --> PyAllowedTools
    PyMcpTool --> PyDefinitions
    PyMcpTool --> PyResources
    PyMcpTool --> PyHeaders
    
    NetMCPDef --> NetServerLabel
    NetMCPDef --> NetServerUrl
    NetMCPRes --> NetMCPDef
    NetMCPRes --> NetHeaders
    NetMCPRes --> NetToolRes
```

**MCP Tool Component Mapping**

Both Python and .NET provide MCP tool classes that encapsulate server connection details. Python uses `McpTool` with `definitions` and `resources` properties, while .NET uses `MCPToolDefinition` paired with `MCPToolResource` for resource management.

| Property | Python (`McpTool`) | .NET (`MCPToolDefinition`) | Purpose |
|----------|-------------------|---------------------------|---------|
| Server identifier | `server_label` | Constructor parameter 1 | Unique label for the MCP server |
| Server endpoint | `server_url` | Constructor parameter 2 | HTTPS URL of MCP server |
| Tool filtering | `allowed_tools` | N/A | Restrict which tools agent can use |
| Tool definitions | `definitions` property | Implicit in definition | Schema for available tools |
| Authentication | `update_headers()` method | `MCPToolResource.UpdateHeader()` | Add custom headers |

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:91-98](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:210-223](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:313-321]()

## Agent Creation and Configuration

### Python Agent Creation

The Python SDK uses a context manager pattern with `AIProjectClient`:

```python
with project_client:
    agents_client = project_client.agents
    
    agent = agents_client.create_agent(
        model="gpt-4-deployment-name",
        name="my-mcp-agent",
        instructions="You are a helpful agent that can use MCP tools...",
        tools=mcp_tool.definitions  # Pass MCP tool definitions
    )
```

Key classes in the creation flow:
- `project_client.agents` → Returns agents management interface
- `agents_client.create_agent()` → Creates `PersistentAgent` instance
- `mcp_tool.definitions` → Converts MCP configuration to tool schema

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:242-252](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:100-117]()

### .NET Agent Creation

The .NET SDK uses async/await with `PersistentAgentsClient`:

```csharp
PersistentAgent agent = await agentClient.Administration.CreateAgentAsync(
    model: modelDeploymentName,
    name: "my-learn-agent",
    instructions: "You are a helpful agent that can use MCP tools...",
    tools: [mcpTool]  // Pass MCPToolDefinition
);
```

Key classes:
- `agentClient.Administration` → Admin operations interface
- `CreateAgentAsync()` → Returns `PersistentAgent` instance
- `[mcpTool]` → Array of `MCPToolDefinition` objects

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:223-229](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:217-224]()

## Conversation Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "AgentsClient"
    participant Thread as "PersistentAgentThread"
    participant Agent as "PersistentAgent"
    participant Run as "ThreadRun"
    participant MCP as "MCP Server"
    
    App->>Client: create_agent(tools=mcp_tool.definitions)
    Client-->>App: agent_id
    
    App->>Client: threads.create()
    Client-->>App: thread_id
    
    App->>Client: messages.create(thread_id, role="user", content)
    Client-->>Thread: message stored
    
    App->>Client: runs.create(thread_id, agent_id, tool_resources)
    Client->>Agent: start processing
    Agent->>Agent: status="in_progress"
    
    Agent->>MCP: identify needed tools
    MCP-->>Agent: tool schemas
    
    Agent->>Client: status="requires_action"
    Client-->>App: RequiredMcpToolCall
    
    App->>App: create ToolApproval(approve=true)
    App->>Client: submit_tool_outputs(approvals)
    
    Client->>MCP: execute tool with headers
    MCP-->>Client: tool results
    
    Client->>Agent: continue with results
    Agent->>Agent: generate response
    Agent->>Thread: store assistant message
    Agent->>Client: status="completed"
    
    App->>Client: messages.list(thread_id)
    Client-->>App: conversation history
```

**Conversation and Tool Approval Flow**

The workflow involves creating a thread, sending messages, initiating runs, and handling tool approval requests. When an agent requires MCP tool access, it transitions to `requires_action` status, prompting the application to approve tool calls via `ToolApproval` objects.

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:118-177](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:226-295](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:242-367]()

## Tool Approval Mechanism

### Python Tool Approval Implementation

The Python SDK handles tool approvals through a polling loop that monitors `run.status`:

```python
while run.status in ["queued", "in_progress", "requires_action"]:
    time.sleep(1)
    run = agents_client.runs.get(thread_id=thread.id, run_id=run.id)
    
    if run.status == "requires_action":
        if isinstance(run.required_action, SubmitToolApprovalAction):
            tool_calls = run.required_action.submit_tool_approval.tool_calls
            
            tool_approvals = []
            for tool_call in tool_calls:
                if isinstance(tool_call, RequiredMcpToolCall):
                    tool_approvals.append(
                        ToolApproval(
                            tool_call_id=tool_call.id,
                            approve=True,
                            headers=mcp_tool.headers
                        )
                    )
            
            if tool_approvals:
                agents_client.runs.submit_tool_outputs(
                    thread_id=thread.id,
                    run_id=run.id,
                    tool_approvals=tool_approvals
                )
```

Key classes in approval flow:
- `SubmitToolApprovalAction` → Indicates tools require approval
- `RequiredMcpToolCall` → Specific MCP tool request
- `ToolApproval` → Approval object with `tool_call_id`, `approve` boolean, `headers`

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:132-163](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:283-327]()

### .NET Tool Approval Implementation

The .NET SDK uses similar polling with async/await:

```csharp
while (run.Status == RunStatus.Queued || 
       run.Status == RunStatus.InProgress || 
       run.Status == RunStatus.RequiresAction)
{
    await Task.Delay(TimeSpan.FromMilliseconds(1000));
    run = await agentClient.Runs.GetRunAsync(thread.Id, run.Id);
    
    if (run.Status == RunStatus.RequiresAction && 
        run.RequiredAction is SubmitToolApprovalAction toolApprovalAction)
    {
        var toolApprovals = new List<ToolApproval>();
        foreach (var toolCall in toolApprovalAction.SubmitToolApproval.ToolCalls)
        {
            if (toolCall is RequiredMcpToolCall mcpToolCall)
            {
                toolApprovals.Add(new ToolApproval(mcpToolCall.Id, approve: true)
                {
                    Headers = { ["SuperSecret"] = "123456" }
                });
            }
        }
        
        if (toolApprovals.Count > 0)
        {
            run = await agentClient.Runs.SubmitToolOutputsToRunAsync(
                thread.Id, 
                run.Id, 
                toolApprovals: toolApprovals
            );
        }
    }
}
```

Key classes:
- `RunStatus` enum → `Queued`, `InProgress`, `RequiresAction`, `Completed`, `Failed`
- `SubmitToolApprovalAction` → Required action type
- `RequiredMcpToolCall` → MCP tool call type
- `ToolApproval` constructor → `(string toolCallId, bool approve)`
- `Headers` dictionary → Optional authentication headers

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:245-270](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:360-391]()

## Authentication Patterns

### Keyless Authentication with DefaultAzureCredential

Both SDKs support keyless authentication, eliminating hardcoded API keys:

**Python Keyless Pattern:**
```python
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
project_client = AIProjectClient(
    endpoint=project_endpoint,
    credential=credential
)
```

**.NET Keyless Pattern:**
```csharp
using Azure.Identity;

var credential = new DefaultAzureCredential();
var agentClient = new PersistentAgentsClient(projectEndpoint, credential);
```

`DefaultAzureCredential` attempts authentication in this order:
1. `EnvironmentCredential` → Environment variables
2. `ManagedIdentityCredential` → Azure managed identity
3. `AzureCliCredential` → Azure CLI login
4. `VisualStudioCredential` → Visual Studio sign-in
5. `InteractiveBrowserCredential` → Browser-based login

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:33-81](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:28-41]()

### MCP Server Header Authentication

For MCP servers requiring custom authentication:

**Python Header Configuration:**
```python
mcp_tool = McpTool(
    server_label="mslearn",
    server_url="https://learn.microsoft.com/api/mcp",
    allowed_tools=[]
)

# Add custom headers
mcp_tool.update_headers("Authorization", "Bearer token")
mcp_tool.update_headers("CustomHeader", "value")
```

**.NET Header Configuration:**
```csharp
MCPToolResource mcpToolResource = new(mcpServerLabel);
mcpToolResource.UpdateHeader("Authorization", "Bearer token");
mcpToolResource.UpdateHeader("CustomHeader", "value");

ToolResources toolResources = mcpToolResource.ToToolResources();
```

Headers are passed to `ToolApproval` during approval:
- **Python:** `ToolApproval(..., headers=mcp_tool.headers)`
- **.NET:** `new ToolApproval(...) { Headers = { ... } }`

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:323-336](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:275-276](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:288-296]()

## Configuration Options

### MCP Tool Configuration

| Parameter | Python | .NET | Description |
|-----------|--------|------|-------------|
| Server identifier | `server_label` | Constructor arg 1 | Unique name for MCP server |
| Server endpoint | `server_url` | Constructor arg 2 | HTTPS URL |
| Tool filtering | `allowed_tools=[]` | Not available | Empty list = allow all tools |
| Tool definitions | `.definitions` | Implicit | Generated tool schemas |
| Tool resources | `.resources` | `ToToolResources()` | Resource configuration |

**Python Configuration Example:**
```python
mcp_tool = McpTool(
    server_label="mslearn",
    server_url="https://learn.microsoft.com/api/mcp",
    allowed_tools=[]  # Allow all tools
)

# Or restrict to specific tools:
mcp_tool = McpTool(
    server_label="custom",
    server_url="https://custom-mcp-server.com",
    allowed_tools=["tool1", "tool2"]  # Only these tools
)
```

**.NET Configuration Example:**
```csharp
// Basic configuration
MCPToolDefinition mcpTool = new("mslearn", "https://learn.microsoft.com/api/mcp");

// With resource configuration
MCPToolResource mcpToolResource = new("mslearn");
mcpToolResource.UpdateHeader("Header-Name", "header-value");
ToolResources toolResources = mcpToolResource.ToToolResources();
```

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:299-321]()

### Run Configuration

When creating a run, pass `tool_resources` to configure MCP server access:

**Python:**
```python
run = agents_client.runs.create(
    thread_id=thread.id,
    agent_id=agent.id,
    tool_resources=mcp_tool.resources
)
```

**.NET:**
```csharp
ThreadRun run = await agentClient.Runs.CreateRunAsync(
    thread,
    agent,
    toolResources  // From MCPToolResource.ToToolResources()
);
```

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:130-132](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:242-244]()

## Message Display and Results

After run completion, retrieve conversation messages:

**Python Message Retrieval:**
```python
messages = agents_client.messages.list(thread_id=thread.id)

for msg in messages:
    if msg.text_messages:
        last_text = msg.text_messages[-1]
        print(f"{msg.role.upper()}: {last_text.text.value}")
```

**.NET Message Retrieval:**
```csharp
using Azure;

AsyncPageable<PersistentThreadMessage> messages = agentClient.Messages.GetMessagesAsync(
    threadId: thread.Id,
    order: ListSortOrder.Ascending
);

await foreach (PersistentThreadMessage threadMessage in messages)
{
    foreach (MessageContent contentItem in threadMessage.ContentItems)
    {
        if (contentItem is MessageTextContent textItem)
        {
            Console.Write(textItem.Text);
        }
        else if (contentItem is MessageImageFileContent imageFileItem)
        {
            Console.Write($"<image from ID: {imageFileItem.FileId}>");
        }
    }
}
```

Message classes:
- **Python:** `msg.text_messages` → List of text content items
- **.NET:** `MessageTextContent` and `MessageImageFileContent` types

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:169-177](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:273-295](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb:443-466]()

## Troubleshooting Common Issues

### Connection Issues

| Problem | Possible Cause | Solution |
|---------|---------------|----------|
| `401 Unauthorized` | Missing/invalid credentials | Verify `DefaultAzureCredential` authentication chain |
| `404 Not Found` | Invalid MCP server URL | Check `server_url` parameter |
| `403 Forbidden` | Insufficient permissions | Verify Azure RBAC roles: `Cognitive Services OpenAI User`, `AI Developer` |
| Network timeout | Connectivity issues | Ensure network access to MCP server endpoint |

### Tool Call Failures

| Problem | Possible Cause | Solution |
|---------|---------------|----------|
| Tool not found | `allowed_tools` restriction | Remove restriction or add tool to allowed list |
| Invalid arguments | Schema mismatch | Check MCP server tool schema requirements |
| Approval loop | Missing `submit_tool_outputs` call | Ensure approval handling in `requires_action` state |

### Regional Availability

MCP support requires deployment in supported regions:
- `westus`
- `westus2`
- `uaenorth`
- `southindia`
- `switzerlandnorth`

If deployed in unsupported regions, create new Azure AI Foundry project in supported region.

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:338-354](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:11]()

## Implementation Checklist

1. **Environment Setup:**
   - [ ] Azure AI Foundry project deployed in supported region
   - [ ] Azure RBAC roles assigned: `Cognitive Services OpenAI User`, `AI Developer`
   - [ ] Azure CLI login or Managed Identity configured

2. **SDK Installation:**
   - **Python:** `pip install azure-ai-projects azure-ai-agents azure-identity mcp`
   - **.NET:** `Azure.AI.Agents.Persistent`, `Azure.Identity` NuGet packages

3. **Client Initialization:**
   - [ ] Create `AIProjectClient` (Python) or `PersistentAgentsClient` (.NET)
   - [ ] Use `DefaultAzureCredential()` for keyless auth

4. **MCP Configuration:**
   - [ ] Create `McpTool` or `MCPToolDefinition` with server URL
   - [ ] Configure `allowed_tools` if restricting access
   - [ ] Add custom headers via `update_headers()` or `UpdateHeader()` if needed

5. **Agent Creation:**
   - [ ] Call `create_agent()` or `CreateAgentAsync()`
   - [ ] Pass `tools=mcp_tool.definitions` or `tools: [mcpTool]`

6. **Conversation Workflow:**
   - [ ] Create thread: `threads.create()` or `CreateThreadAsync()`
   - [ ] Send message: `messages.create()` or `CreateMessageAsync()`
   - [ ] Start run: `runs.create()` or `CreateRunAsync()` with `tool_resources`
   - [ ] Implement approval loop for `requires_action` status
   - [ ] Submit `ToolApproval` objects with `approve=True`

7. **Results Processing:**
   - [ ] Wait for `completed` or `failed` status
   - [ ] Retrieve messages: `messages.list()` or `GetMessagesAsync()`
   - [ ] Display conversation history

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:23-32](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:52-99](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:84-94]()

## Additional Resources

- [Azure AI Foundry Documentation](https://learn.microsoft.com/azure/ai-foundry/)
- [Model Context Protocol Samples](https://learn.microsoft.com/azure/ai-foundry/agents/how-to/tools/model-context-protocol-samples)
- [Azure AI Foundry Agents Overview](https://learn.microsoft.com/azure/ai-foundry/agents/)
- [MCP Specification](https://spec.modelcontextprotocol.io/)

**Sources:** [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:364-377]()

---

