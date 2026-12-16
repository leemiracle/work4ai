<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 11 Extension Guide · fetched 2026-11-19 -->

# Extension Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



JoyAgent-JDGenie provides three extension mechanisms: custom sub-agents via `BaseTool` interface, external MCP tools, and custom LLM models. This guide documents implementation patterns and configuration requirements for each extension type.

**Related Pages**: System Architecture (page 1.2), Tool System (page 6), Multi-Agent Framework (page 3)

## Extension Architecture

### Extension Points and Integration Paths

```mermaid
graph TB
    subgraph ExtensionTypes["Extension Types"]
        CustomAgent["Custom Sub-Agent<br/>com.jd.genie.tool.BaseTool"]
        MCPTool["MCP External Tool<br/>mcp_server_url"]
        CustomModel["Custom LLM Model<br/>llm.default"]
    end
    
    subgraph CoreCode["Core Code Entities"]
        BaseTool["BaseTool<br/>interface"]
        ToolCollection["ToolCollection<br/>class"]
        GenieController["GenieController<br/>buildToolCollection()"]
        MCPClientService["genie-client<br/>port 8188"]
    end
    
    subgraph ConfigFiles["Configuration Files"]
        ApplicationYml["genie-backend/src/main/<br/>resources/application.yml"]
        EnvTemplate["genie-tool/.env_template"]
        UIEnv["ui/.env"]
    end
    
    CustomAgent --> BaseTool
    BaseTool --> ToolCollection
    ToolCollection --> GenieController
    
    MCPTool --> ApplicationYml
    ApplicationYml --> MCPClientService
    MCPClientService --> GenieController
    
    CustomModel --> ApplicationYml
    CustomModel --> EnvTemplate
```

**Extension Comparison**

| Extension Type | Code Changes | Config Files | Restart Required | Integration Point |
|---------------|--------------|--------------|------------------|-------------------|
| Custom Sub-Agent | Yes (Java) | None | Yes | `GenieController.buildToolCollection()` |
| MCP External Tools | No | `application.yml` | Yes | `mcp_server_url` property |
| Custom LLM Models | No | `application.yml`, `.env_template` | Yes | `llm.default` section |

**Sources:** [README.md:310-356](), [genie-backend/src/main/resources/application.yml:1-343]()

---

## Custom Sub-Agents

### BaseTool Interface Contract

The `com.jd.genie.tool.BaseTool` interface defines the required methods for custom sub-agents:

**BaseTool Interface Structure**

```mermaid
classDiagram
    class BaseTool {
        <<interface>>
        +getName() String
        +getDescription() String
        +toParams() Map~String,Object~
        +execute(Object input) Object
    }
    
    class WeatherTool {
        +getName() String
        +getDescription() String
        +toParams() Map~String,Object~
        +execute(Object input) Object
    }
    
    class ToolCollection {
        +addTool(BaseTool tool) void
        -tools List~BaseTool~
    }
    
    class GenieController {
        +buildToolCollection() ToolCollection
        +queryAgentStreamIncr() void
    }
    
    BaseTool <|.. WeatherTool
    ToolCollection o-- BaseTool
    GenieController --> ToolCollection
```

**Method Specifications**

| Method | Return Type | Purpose | LLM Usage |
|--------|-------------|---------|-----------|
| `getName()` | `String` | Tool identifier (e.g., `"agent_weather"`) | Function name in tool calls |
| `getDescription()` | `String` | Natural language description | Tool selection reasoning |
| `toParams()` | `Map<String,Object>` | JSON schema as map | Parameter validation |
| `execute(Object input)` | `Object` | Tool execution logic | Result processing |

**Sources:** [README.md:310-323]()
</thinking>

### Implementation Steps

#### Step 1: Implement BaseTool Interface

Create a Java class implementing `com.jd.genie.tool.BaseTool`:

```java
package com.jd.genie.tool;

import java.util.Map;

public class WeatherTool implements BaseTool {
    @Override
    public String getName() {
        return "agent_weather";
    }

    @Override
    public String getDescription() {
        return "这是一个可以查询天气的智能体";
    }

    @Override
    public Map<String, Object> toParams() {
        // JSON schema as String, parsed to Map
        return "{\"type\":\"object\",\"properties\":{\"location\":{\"description\":\"地点\",\"type\":\"string\"}},\"required\":[\"location\"]}";
    }

    @Override
    public Object execute(Object input) {
        // Implementation logic
        return "今日天气晴朗";
    }
}
```

**Sources:** [README.md:322-346]()

#### Step 2: Register in GenieController

Add tool to `com.jd.genie.controller.GenieController.buildToolCollection()`:

```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

**Registration Location:** `genie-backend/src/main/java/com/jd/genie/controller/GenieController.java`

**Sources:** [README.md:346-353]()

#### Step 3: Restart Services

```bash
sh Genie_start.sh
```

**Sources:** [README.md:354-360]()

### Step-by-Step Implementation

#### 1. Create Tool Class

Implement the `BaseTool` interface with your custom logic:

```java
public class WeatherTool implements BaseTool {
    @Override
    public String getName() {
        return "agent_weather";
    }

    @Override
    public String getDescription() {
        return "这是一个可以查询天气的智能体";
    }

    @Override
    public Map<String, Object> toParams() {
        return "{\"type\":\"object\",\"properties\":{\"location\":{\"description\":\"地点\",\"type\":\"string\"}},\"required\":[\"location\"]}";
    }

    @Override
    public Object execute(Object input) {
        // Custom implementation logic
        return "今日天气晴朗";
    }
}
```

**Sources:** [README.md:322-343]()

#### 2. Register in ToolCollection

Add the tool to the `buildToolCollection()` method in `GenieController`:

The registration point is located at:
- File: `genie-backend/src/main/java/com/jd/genie/controller/GenieController.java`
- Method: `buildToolCollection()`

```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

**Sources:** [README.md:346-350]()

#### 3. Restart Services

Execute the startup script to load the new tool:

```bash
sh start_genie.sh
```

**Sources:** [README.md:354-356]()

### Parameter Schema Format

The `toParams()` method returns a JSON schema as `Map<String, Object>`:

**Schema Structure**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be `"object"` |
| `properties` | object | Yes | Parameter definitions |
| `required` | array | No | Mandatory parameter names |

**Multi-Parameter Example**

```json
{
  "type": "object",
  "properties": {
    "location": {
      "description": "Target location for query",
      "type": "string"
    },
    "date": {
      "description": "Target date (YYYY-MM-DD)",
      "type": "string"
    },
    "units": {
      "description": "Temperature units",
      "type": "string",
      "enum": ["celsius", "fahrenheit"]
    }
  },
  "required": ["location"]
}
```

**Sources:** [README.md:336-340](), [genie-backend/src/main/resources/application.yml:77-115]()

### Tool Discovery and Invocation

**Tool Lifecycle Flow**

```mermaid
sequenceDiagram
    participant Controller as "GenieController<br/>buildToolCollection()"
    participant Collection as "ToolCollection<br/>addTool()"
    participant Executor as "ExecutorAgent<br/>autobots.executor"
    participant Custom as "WeatherTool<br/>execute()"
    participant LLM as "LLM Service<br/>llm.default.model"
    
    Note over Controller: Initialization
    Controller->>Custom: new WeatherTool()
    Controller->>Collection: addTool(weatherTool)
    Collection->>Collection: Store in tools list
    
    Note over Executor: Task Execution
    Executor->>LLM: Send prompt + available tools
    LLM-->>Executor: Tool selection: agent_weather
    Executor->>Custom: execute({"location": "Beijing"})
    Custom->>Custom: Process input
    Custom-->>Executor: Return result
    Executor->>LLM: Send result for reflection
```

**Sources:** [README.md:310-356](), [genie-backend/src/main/resources/application.yml:64-70]()

---

## MCP Tool Integration

### Configuration

MCP (Model Context Protocol) enables external tool discovery without code changes via SSE.

**MCP Server URL Configuration**

Edit `genie-backend/src/main/resources/application.yml`:

```yaml
autobots:
  autoagent:
    mcp_client_url: "http://127.0.0.1:8188"
    mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

**Configuration Properties**

| Property | Default | Purpose |
|----------|---------|---------|
| `mcp_client_url` | `http://127.0.0.1:8188` | Local MCP client service endpoint |
| `mcp_server_url` | (none) | Comma-separated external MCP server URLs |

**Sources:** [README.md:287-295](), [genie-backend/src/main/resources/application.yml:126-129]()

### MCP Architecture

**MCP Integration Components**

```mermaid
graph TB
    subgraph Config["Configuration"]
        AppYml["application.yml<br/>mcp_server_url<br/>mcp_client_url"]
    end
    
    subgraph Backend["genie-backend"]
        Controller["GenieController<br/>queryAgentStreamIncr()"]
        AgentContext["AgentContext<br/>tool discovery"]
    end
    
    subgraph Client["genie-client (Port 8188)"]
        MCPClient["MCP Client Service<br/>SSE Protocol Handler"]
    end
    
    subgraph External["External MCP Servers"]
        MCP1["MCP Server 1<br/>/sse endpoint"]
        MCP2["MCP Server 2<br/>/sse endpoint"]
    end
    
    AppYml --> Controller
    Controller --> MCPClient
    MCPClient --> MCP1
    MCPClient --> MCP2
    MCP1 -.->|"SSE: Tool Metadata"| MCPClient
    MCP2 -.->|"SSE: Tool Metadata"| MCPClient
    MCPClient -.->|"Register Tools"| AgentContext
```

**Sources:** [README.md:285-308](), [genie-backend/src/main/resources/application.yml:126-129]()

### Configuration Steps

#### Step 1: Configure MCP Servers

Edit `genie-backend/src/main/resources/application.yml`:

```yaml
autobots:
  autoagent:
    mcp_server_url: "http://localhost:8000/sse"  # Single server
```

**Multiple Servers (comma-separated)**:
```yaml
mcp_server_url: "http://localhost:8000/sse,http://192.168.1.100:9000/sse"
```

**Sources:** [README.md:287-295](), [genie-backend/src/main/resources/application.yml:129-129]()

#### Step 2: Optional Frontend Configuration

If backend is not at `localhost:8080`, edit `ui/.env`:

```bash
VITE_API_URL=http://your-backend-host:8080
```

**Sources:** [README.md:290-292]()

#### Step 3: Restart Services

```bash
sh Genie_start.sh
```

**Sources:** [README.md:298-300]()

### MCP Invocation Flow

**MCP Tool Execution Sequence**

```mermaid
sequenceDiagram
    participant Executor as "ExecutorAgent"
    participant Controller as "GenieController"
    participant MCPClient as "genie-client<br/>Port 8188"
    participant MCPServer as "External MCP Server<br/>/sse endpoint"
    participant LLM as "LLM<br/>llm.default.model"
    
    Note over Controller: Initialization
    Controller->>MCPClient: GET mcp_client_url
    MCPClient->>MCPServer: SSE Connect to mcp_server_url
    MCPServer-->>MCPClient: Stream tool metadata
    MCPClient-->>Controller: Return tool registry
    
    Note over Executor: Task Execution
    Executor->>LLM: Prompt + available tools
    LLM-->>Executor: Select MCP tool
    Executor->>Controller: Invoke tool
    Controller->>MCPClient: POST tool execution
    MCPClient->>MCPServer: Execute via SSE
    MCPServer-->>MCPClient: Tool result
    MCPClient-->>Controller: Return result
    Controller-->>Executor: Tool output
```

**Sources:** [README.md:299-308](), [genie-backend/src/main/resources/application.yml:126-129]()

### MCP Example: 12306 Train Tickets

**User Query**: "规划7月7天2人从北京出发去新疆旅行计划，并查询相关火车票信息"

**Execution Steps**:

1. **Planner Agent** (`autobots.autoagent.planner`): Decomposes into sub-tasks
   - Task 1: Travel itinerary planning
   - Task 2: Train ticket queries

2. **Executor Agent** (`autobots.autoagent.executor`): Executes sub-tasks
   - Generates travel itinerary
   - Invokes MCP 12306 tool for ticket data

3. **Summary Agent** (`autobots.summary`): Synthesizes results
   - Combines itinerary + ticket information
   - Generates final report

**Sources:** [README.md:301-308]()

### MCP Protocol Implementation

The `genie-client` service on port 8188 implements SSE-based MCP protocol:

**Protocol Operations**

| Operation | Method | Endpoint | Purpose |
|-----------|--------|----------|---------|
| Discovery | SSE | `/sse` | Stream tool metadata |
| Invocation | POST | Tool-specific | Execute tool |
| Streaming | SSE | Tool-specific | Stream results |

**Configuration Reference**: [genie-backend/src/main/resources/application.yml:128-129]()

**Sources:** [genie-backend/src/main/resources/application.yml:126-129]()

---

## Adding Custom Models

### LLM Configuration Hierarchy

JoyAgent-JDGenie uses cascading LLM configuration with three levels:

**Configuration Cascade**

```mermaid
graph TB
    subgraph Level1["Level 1: Default Configuration"]
        Default["llm.default<br/>base_url<br/>apikey<br/>model: gpt-4.1<br/>max_tokens: 16384"]
    end
    
    subgraph Level2["Level 2: Agent Overrides"]
        Planner["autobots.autoagent.planner<br/>model_name: gpt-4.1"]
        Executor["autobots.autoagent.executor<br/>model_name: gpt-4.1"]
        React["autobots.autoagent.react<br/>model_name: gpt-4.1"]
    end
    
    subgraph Level3["Level 3: Tool Service"]
        EnvDefault["DEFAULT_MODEL<br/>in .env_template"]
        ToolModels["Tool-specific models<br/>DEEP_SEARCH_MODEL<br/>NL2SQL_MODEL"]
    end
    
    Default --> Planner
    Default --> Executor
    Default --> React
    Default --> EnvDefault
    EnvDefault --> ToolModels
```

**Priority Order**: Tool-specific > Agent-specific > Default

**Sources:** [genie-backend/src/main/resources/application.yml:38-53](), [genie-backend/src/main/resources/application.yml:56-75]()

### Backend Configuration

Edit `genie-backend/src/main/resources/application.yml`:

**LLM Configuration Properties**

| Property | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `base_url` | string | Yes | None | LLM API endpoint |
| `apikey` | string | Yes | None | Authentication key |
| `interface_url` | string | No | `/chat/completions` | API path |
| `model` | string | Yes | None | Model identifier |
| `max_tokens` | integer | Yes | None | Token limit |

**Default Configuration Example**:

```yaml
llm:
  default:
    base_url: '<input llm server here>'
    apikey: '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
```

**Agent-Level Overrides**:

```yaml
autobots:
  autoagent:
    planner:
      model_name: gpt-4.1
    executor:
      model_name: gpt-4.1
    react:
      model_name: gpt-4.1
```

**Sources:** [genie-backend/src/main/resources/application.yml:38-44](), [genie-backend/src/main/resources/application.yml:60-75]()

### Tool Service Configuration

Edit `genie-tool/.env_template`:

**Base Configuration Variables**

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `OPENAI_API_KEY` | Yes | Authentication | `sk-...` |
| `OPENAI_BASE_URL` | Yes | API endpoint | `https://api.openai.com/v1` |
| `DEFAULT_MODEL` | Yes | Fallback model | `gpt-4o` |

**Tool-Specific Model Overrides** (Optional):

| Variable | Default Fallback | Used By |
|----------|------------------|---------|
| `DEEP_SEARCH_MODEL` | `DEFAULT_MODEL` | Deep search tool |
| `NL2SQL_MODEL` | `DEFAULT_MODEL` | SQL generation |
| `TABLE_RAG_MODEL` | `DEFAULT_MODEL` | TableRAG filtering |

**Configuration Example**:

```bash
# Base configuration
OPENAI_API_KEY=sk-your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
DEFAULT_MODEL=gpt-4o

# Tool-specific overrides
DEEP_SEARCH_MODEL=gpt-4.1
NL2SQL_MODEL=gpt-4o
TABLE_RAG_MODEL=gpt-4o-mini
```

**Sources:** [README.md:244-249]()

### DeepSeek Configuration

DeepSeek models require specific `max_tokens` configuration:

**Backend Configuration** (`genie-backend/src/main/resources/application.yml`):

```yaml
llm:
  default:
    base_url: "https://api.deepseek.com/v1"
    apikey: "your-deepseek-api-key"
    model: "deepseek-chat"
    max_tokens: 8192  # DeepSeek-specific limit
```

**Tool Service Configuration** (`genie-tool/.env_template`):

```bash
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
DEFAULT_MODEL=deepseek/deepseek-chat

# Tool model overrides
DEEP_SEARCH_MODEL=deepseek/deepseek-chat
NL2SQL_MODEL=deepseek/deepseek-chat
TABLE_RAG_MODEL=deepseek/deepseek-chat
```

**Token Limit**: DeepSeek models have `max_tokens: 8192` (not 16384 like GPT-4)

**Sources:** [README.md:242-249]()

### Model Selection Priority

**Resolution Order**:

1. Tool-specific variable (e.g., `DEEP_SEARCH_MODEL` in `.env_template`)
2. Agent-specific `model_name` (e.g., `autobots.autoagent.planner.model_name`)
3. Default `llm.default.model` in `application.yml`

**Task-Specific Recommendations**:

| Task Type | Recommended Model | Reasoning |
|-----------|-------------------|-----------|
| Task Planning | `gpt-4.1` | Complex reasoning required |
| Task Execution | `gpt-4.1` | Multi-step tool orchestration |
| SQL Generation | `gpt-4o` | High accuracy for data queries |
| Text Filtering | `gpt-4o-mini` | Cost-efficient for simple tasks |

**Sources:** [genie-backend/src/main/resources/application.yml:38-75]()

### Configuration File Reference

**Configuration File Locations and Purposes**

```mermaid
graph TB
    subgraph Services["Service Architecture"]
        Backend["genie-backend<br/>Port 8080<br/>GenieController"]
        Tool["genie-tool<br/>Port 1601<br/>FastAPI"]
        UI["ui<br/>Port 3000<br/>Vite+React"]
    end
    
    subgraph Configs["Configuration Files"]
        AppYml["application.yml<br/>llm.default<br/>autobots.autoagent<br/>mcp_server_url"]
        EnvTemplate[".env_template<br/>OPENAI_API_KEY<br/>DEFAULT_MODEL<br/>*_MODEL vars"]
        UIEnv[".env<br/>VITE_API_URL"]
    end
    
    Backend -.->|"Read at startup"| AppYml
    Tool -.->|"Read at startup"| EnvTemplate
    UI -.->|"Build time"| UIEnv
```

**File Paths**:
- Backend: `genie-backend/src/main/resources/application.yml`
- Tool Service: `genie-tool/.env_template`
- Frontend: `ui/.env`

**Sources:** [genie-backend/src/main/resources/application.yml:1-343](), [README.md:241-249]()

---

## Best Practices

### Custom Sub-Agent Development

| Practice | Guideline | Rationale |
|----------|-----------|-----------|
| Naming | Use `agent_` prefix | Consistent tool identification |
| Description | LLM-friendly natural language | Improves tool selection accuracy |
| Parameters | JSON schema validation | Prevents runtime errors |
| Error Handling | Structured error returns | Enables agent reflection |
| Idempotency | Avoid side effects | Safe for retry logic |

**Example Naming**:
- Good: `agent_weather`, `agent_calculator`, `agent_translator`
- Avoid: `weather_tool`, `calc`, `translate`

**Sources:** [README.md:310-356]()

### MCP Server Requirements

| Requirement | Specification | Purpose |
|-------------|---------------|---------|
| Protocol | SSE (Server-Sent Events) | Real-time tool discovery |
| Endpoint | `/sse` path | Standard discovery interface |
| Uptime | >99% availability | Reliable tool access |
| Timeout | <30s per operation | Responsive execution |

**Sources:** [README.md:285-308](), [genie-backend/src/main/resources/application.yml:126-129]()

### Model Configuration

**Token Limit Verification**:

| Provider | Model | max_tokens |
|----------|-------|------------|
| OpenAI | gpt-4.1 | 16384 |
| OpenAI | gpt-4o | 16384 |
| DeepSeek | deepseek-chat | 8192 |

**Cost Optimization Strategy**:
- Planner/Executor: High-capability models (`gpt-4.1`)
- Simple filtering: Cost-efficient models (`gpt-4o-mini`)
- SQL generation: Accuracy-focused models (`gpt-4o`)

**Sources:** [README.md:242-249](), [genie-backend/src/main/resources/application.yml:38-75]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Custom tool not appearing | Not registered in `buildToolCollection()` | Verify tool added to `ToolCollection` |
| MCP tools unavailable | SSE connection failed | Check MCP server URL and network connectivity |
| Model authentication error | Incorrect API key | Verify `apikey` in `application.yml` or `.env_template` |
| Token limit exceeded | `max_tokens` too high | Adjust to provider's actual limit |

### Verification Steps

After making configuration changes:

1. Restart all services: `sh start_genie.sh`
2. Check logs for initialization errors
3. Verify service health on respective ports (3000, 8080, 1601, 8188)
4. Test with simple query to validate tool availability

**Sources:** [README.md:234-279](), [README.md:275-279]()

---

