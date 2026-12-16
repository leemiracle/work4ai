<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 7 Backend Service · fetched 2026-11-19 -->

# Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



The `genie-backend` service is the central orchestration layer of JoyAgent-JDGenie, implemented as a Spring Boot 3.2.2 application running on port 8080. It manages multi-agent workflows, coordinates task execution, maintains conversation state, and integrates with external tool services and LLM providers.

For information about the multi-agent framework that runs within the backend, see [Multi-Agent Framework](#3). For tool service integration, see [Tool Service](#7). For frontend integration, see [Frontend](#8).

## Backend Architecture

### Spring Boot Application Structure

The backend is built on Spring Boot 3.2.2 with Java 17, providing a production-ready foundation with embedded web server, dependency injection, and comprehensive configuration management.

**Backend Technology Stack**

```mermaid
graph TB
    subgraph "genie-backend:8080"
        App["GenieApplication<br/>Spring Boot 3.2.2<br/>Java 17"]
        
        subgraph "Web Layer"
            Controller["Controllers<br/>REST + SSE Endpoints"]
            Validation["Spring Validation<br/>Request Validation"]
        end
        
        subgraph "Data Layer"
            H2["H2 Database<br/>jdbc:h2:mem:genie<br/>MODE=MySQL"]
            MyBatisPlus["MyBatis-Plus 3.5.14<br/>ORM Framework"]
            Schema["schema.sql<br/>data.sql"]
        end
        
        subgraph "Integration Layer"
            OkHttp["OkHttp 4.9.3<br/>HTTP Client + SSE"]
            FastJSON["FastJSON 1.2.83<br/>JSON Serialization"]
        end
        
        subgraph "Agent Configuration"
            AutoAgents["autobots.autoagent<br/>Agent Definitions"]
            LLMConfig["llm Configuration<br/>Model Settings"]
            PromptConfig["Prompt Templates<br/>System Prompts"]
        end
    end
    
    App --> Controller
    App --> H2
    Controller --> Validation
    H2 --> MyBatisPlus
    MyBatisPlus --> Schema
    Controller --> OkHttp
    Controller --> FastJSON
    App --> AutoAgents
    AutoAgents --> LLMConfig
    AutoAgents --> PromptConfig
```

**Sources:** [genie-backend/pom.xml:1-220](), [genie-backend/src/main/resources/application.yml:1-34]()

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `spring-boot-starter-web` | 3.2.2 | Web server and REST API |
| `spring-boot-starter-validation` | 3.2.2 | Request validation |
| `mybatis-plus-spring-boot3-starter` | 3.5.14 | Database ORM |
| `h2` | runtime | In-memory database |
| `okhttp` + `okhttp-sse` | 4.9.3 | HTTP client and SSE support |
| `fastjson` | 1.2.83 | JSON processing |
| `lombok` | included | Boilerplate code reduction |

**Sources:** [genie-backend/pom.xml:25-80]()

### Database Configuration

The backend uses H2 as an in-memory database configured in MySQL compatibility mode. The database is initialized on startup with schema and seed data.

```mermaid
graph LR
    subgraph "H2 Database Configuration"
        DataSource["spring.datasource<br/>driver: org.h2.Driver"]
        URL["url: jdbc:h2:mem:genie<br/>MODE=MySQL"]
        Console["H2 Console<br/>/h2-console"]
        Init["SQL Initialization<br/>schema.sql + data.sql<br/>mode: always"]
    end
    
    DataSource --> URL
    DataSource --> Console
    DataSource --> Init
```

**Configuration Details:**

| Property | Value | Purpose |
|----------|-------|---------|
| `driver-class-name` | `org.h2.Driver` | H2 database driver |
| `url` | `jdbc:h2:mem:genie` | In-memory database URL |
| `MODE` | `MySQL` | MySQL compatibility mode |
| `DB_CLOSE_DELAY` | `-1` | Keep database open |
| `console.enabled` | `true` | Enable H2 web console |
| `console.path` | `/h2-console` | Console access path |
| `init.mode` | `always` | Always run initialization scripts |

**Sources:** [genie-backend/src/main/resources/application.yml:6-22]()

### MyBatis-Plus Configuration

The backend uses MyBatis-Plus for database access with automatic CRUD operations and mapper support.

| Property | Value | Purpose |
|----------|-------|---------|
| `mapper-locations` | `classpath:mapper/*.xml` | XML mapper file location |
| `map-underscore-to-camel-case` | `true` | Field name conversion |
| `id-type` | `auto` | Auto-increment primary keys |
| `logic-delete-field` | `yn` | Logical delete field name |
| `logic-delete-value` | `0` | Deleted state value |
| `logic-not-delete-value` | `1` | Active state value |

**Sources:** [genie-backend/src/main/resources/application.yml:23-32]()

### External Service Integration

The backend integrates with multiple external services through HTTP endpoints configured in the `autobots.autoagent` section.

**Service URL Configuration**

```mermaid
graph TB
    Backend["genie-backend:8080"]
    
    Backend -->|"code_interpreter_url"| CodeInterp["genie-tool:1601<br/>/code_interpreter"]
    Backend -->|"deep_search_url"| DeepSearch["genie-tool:1601<br/>/deep_search"]
    Backend -->|"knowledge_url"| Knowledge["genie-tool:1601<br/>/knowledge"]
    Backend -->|"data_analysis_url"| DataAnalysis["genie-tool:1601<br/>/data_analysis"]
    Backend -->|"mcp_client_url"| MCPClient["mcp-client:8188<br/>/mcp"]
    Backend -->|"mcp_server_url"| MCPServer["modelscope.net<br/>/sse"]
```

| Configuration Key | Default URL | Target Service |
|-------------------|-------------|----------------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | Python code execution service |
| `deep_search_url` | `http://127.0.0.1:1601` | Deep search pipeline service |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge base service |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis service |
| `mcp_client_url` | `http://127.0.0.1:8188` | MCP protocol client |
| `mcp_server_url` | `https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse` | External MCP server |

**Sources:** [genie-backend/src/main/resources/application.yml:126-131]()

## LLM Configuration

The backend manages LLM provider connections through a hierarchical configuration system, with default settings that cascade to agent-specific and tool-specific overrides.

### LLM Configuration Hierarchy

```mermaid
graph TB
    Default["llm.default<br/>Base Configuration"]
    Settings["llm.settings<br/>Model-Specific Overrides"]
    
    subgraph "Agent Models"
        Planner["Planner Agent<br/>model_name: gpt-4.1"]
        Executor["Executor Agent<br/>model_name: gpt-4.1"]
        React["React Agent<br/>model_name: gpt-4.1"]
    end
    
    subgraph "Tool Models"
        CodeInterp["code_agent<br/>via code_interpreter_url"]
        DeepSearch["deep_search_tool<br/>via deep_search_url"]
        DataAnalysis["data_analysis<br/>via data_analysis_url"]
    end
    
    Default -.->|"Fallback"| Planner
    Default -.->|"Fallback"| Executor
    Default -.->|"Fallback"| React
    Settings -.->|"Override"| Planner
    Settings -.->|"Override"| Executor
    Settings -.->|"Override"| React
```

**Sources:** [genie-backend/src/main/resources/application.yml:38-53]()

### Default LLM Configuration

The default LLM configuration provides base settings for all agents unless overridden by model-specific settings.

| Property | Value | Description |
|----------|-------|-------------|
| `base_url` | `<input llm server here>` | LLM API endpoint |
| `apikey` | `<input llm key here>` | API authentication key |
| `interface_url` | `/chat/completions` | API interface path |
| `model` | `gpt-4.1` | Default model name |
| `max_tokens` | `16384` | Maximum response tokens |

**Configuration Example:**

```yaml
llm:
  default:
    base_url: '<input llm server here>'
    apikey: '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
```

**Sources:** [genie-backend/src/main/resources/application.yml:38-44]()

### Model-Specific Settings

The `llm.settings` section allows configuration of multiple LLM providers with different parameters. This is stored as a JSON string.

**Example Configuration:**

```json
{
  "claude-3-7-sonnet-v1": {
    "model": "claude-3-7-sonnet-v1",
    "max_tokens": 8192,
    "temperature": 0,
    "base_url": "<input llm server here>",
    "apikey": "<input llm key here>",
    "interface_url": "/chat/completions",
    "max_input_tokens": 128000
  }
}
```

**Sources:** [genie-backend/src/main/resources/application.yml:45-53]()

### Agent-Specific Model Configuration

Each agent type can specify its own model through the `model_name` property within its configuration block.

| Agent Type | Config Path | Model Name | Max Steps |
|------------|-------------|------------|-----------|
| Planner | `autobots.autoagent.planner.model_name` | `gpt-4.1` | 40 |
| Executor | `autobots.autoagent.executor.model_name` | `gpt-4.1` | 40 |
| React | `autobots.autoagent.react.model_name` | `gpt-4.1` | 40 |

**Sources:** [genie-backend/src/main/resources/application.yml:61-75]()

### Default Model Selection

The backend also maintains a `default_model_name` for fallback scenarios.

```yaml
autobots:
  autoagent:
    default_model_name: gpt-4.1
```

**Sources:** [genie-backend/src/main/resources/application.yml:294]()

## Agent Prompts

Agent behavior is controlled through system prompts and next-step prompts configured in the `application.yml` file. These prompts are stored as JSON strings containing Chinese-language instructions.

### Prompt Configuration Structure

```mermaid
graph TB
    subgraph "Agent Prompt Types"
        SystemPrompt["system_prompt<br/>Role Definition<br/>Task Description<br/>Constraints"]
        NextStepPrompt["next_step_prompt<br/>Action Instructions<br/>Tool Selection Logic<br/>Completion Criteria"]
        PrePrompt["pre_prompt<br/>Task Initialization<br/>Context Setting"]
    end
    
    subgraph "Planner Agent Prompts"
        PlannerSys["planner.system_prompt<br/>Task Decomposition<br/>Planning Tool Usage"]
        PlannerNext["planner.next_step_prompt<br/>mark_step/finish<br/>Step Status"]
        PlannerPre["planner.pre_prompt<br/>Step-by-step Analysis"]
    end
    
    subgraph "Executor Agent Prompts"
        ExecutorSys["executor.system_prompt<br/>Reasoning-Acting<br/>Tool Invocation"]
        ExecutorNext["executor.next_step_prompt<br/>Task Completion Check<br/>Tool Selection"]
    end
    
    subgraph "React Agent Prompts"
        ReactSys["react.system_prompt<br/>Thought-Action-Observation<br/>Iterative Reasoning"]
        ReactNext["react.next_step_prompt<br/>Continue/Finish Logic"]
    end
    
    SystemPrompt --> PlannerSys
    NextStepPrompt --> PlannerNext
    PrePrompt --> PlannerPre
    
    SystemPrompt --> ExecutorSys
    NextStepPrompt --> ExecutorNext
    
    SystemPrompt --> ReactSys
    NextStepPrompt --> ReactNext
```

**Sources:** [genie-backend/src/main/resources/application.yml:56-75]()

### Planner Agent Prompts

The Planner agent uses prompts to guide task decomposition into executable sub-tasks.

**System Prompt Key Components:**

| Section | Content | Purpose |
|---------|---------|---------|
| Role | "你是一个智能助手，名叫Genie" | Agent identity |
| Capabilities | Task decomposition, logical planning | Core skills |
| Constraints | Max 5 sub-tasks, 500字 reasoning | Operational limits |
| Output Format | "执行顺序 + 编号、任务短标题：任务描述" | Structured task list |

**Next Step Prompt Commands:**

The planner uses the `plan_tool` with the following commands:

| Command | Purpose | Parameters |
|---------|---------|------------|
| `mark_step` | Update task status | `step_status`, `step_index` |
| `finish` | Complete planning | None |

**Step Status Values:**

- `not_started`: Task not begun
- `in_progress`: Task executing
- `completed`: Task finished
- `blocked`: Task cannot proceed

**Sources:** [genie-backend/src/main/resources/application.yml:57-63]()

### Executor Agent Prompts

The Executor agent follows a Reasoning-Acting-Reflection cycle to complete tasks using available tools.

**System Prompt Structure:**

```mermaid
graph LR
    Reasoning["Reasoning<br/>200字以内<br/>分析任务维度"]
    Acting["Acting<br/>Tool Invocation<br/>Multi-source Search"]
    Reflection["Reflection<br/>Result Evaluation<br/>Retry Logic"]
    
    Reasoning --> Acting
    Acting --> Reflection
    Reflection -.->|"If Needed"| Reasoning
```

**Key Instructions:**

| Component | Requirement | Details |
|-----------|-------------|---------|
| Reasoning | 200字以内 | Step-by-step thinking before action |
| Tool Invocation | 2+ times for search | Multiple dimensions per task |
| Time Handling | Expand time ranges | "最近三年" → "2023, 2024, 2025" |
| File Management | Save important results | Use `file_tool` for outputs |
| Error Handling | Max 3 retries per tool | Switch tools after failures |

**Sources:** [genie-backend/src/main/resources/application.yml:64-70]()

### React Agent Prompts

The React agent implements a Thought-Action-Observation loop for simpler tasks.

**Core Pattern:**

```mermaid
graph LR
    Thought["Thought<br/>推理和反思<br/>200字以内"]
    Action["Action<br/>工具调用或Finish"]
    Observation["Observation<br/>记录结果"]
    
    Thought --> Action
    Action --> Observation
    Observation -.->|"Continue"| Thought
```

**Action Types:**

| Action | Purpose | Format |
|--------|---------|--------|
| Tool Call | Execute specific tool | `搜索["query"]` |
| Finish | Complete task | `Finish[answer]` |

**Sources:** [genie-backend/src/main/resources/application.yml:71-75]()

### Summary Agent Prompts

The Summary agent aggregates results and extracts final deliverables from task execution history.

**System Prompt Purpose:**

Extract answers and file names from task history, filtering out intermediate artifacts.

**Output Format:**

```
<answer>$$$<filename1>、<filename2>、<filename3>
```

**File Filtering Rules:**

| File Type | Include | Reason |
|-----------|---------|--------|
| `*.html` | Yes | Final deliverable reports |
| `*_search_result.txt` | No | Intermediate search results |
| `*.png`, `*.jpg`, `*.img` | No | Intermediate artifacts |
| `*.md` (final reports) | Yes | Final documentation |
| `*.csv`, `*.xlsx` | Yes | Data outputs |

**Sources:** [genie-backend/src/main/resources/application.yml:132-209]()

### Tool Descriptions and Parameters

Tool configurations include descriptions and parameter schemas used by agents to select and invoke tools.

**Tool Configuration Structure:**

```mermaid
graph TB
    subgraph "Tool Definition Schema"
        Desc["desc<br/>Tool description<br/>Capabilities & constraints"]
        Params["params<br/>JSON Schema<br/>type, properties, required"]
        TruncateLen["truncate_len<br/>Content size limits<br/>file_tool: 30000"]
    end
    
    subgraph "Example: file_tool"
        FileDesc["desc:<br/>文件读写工具<br/>upload/get commands"]
        FileParams["params:<br/>filename, description<br/>command, content"]
        FileTruncate["truncate_len: 30000<br/>Max file size"]
    end
    
    Desc -.-> FileDesc
    Params -.-> FileParams
    TruncateLen -.-> FileTruncate
```

**Key Tool Configurations:**

| Tool | Description Path | Parameters Path | Special Settings |
|------|------------------|-----------------|------------------|
| `plan_tool` | `autobots.autoagent.tool.plan_tool.desc` | `.params` | Command enum, step format |
| `code_agent` | `autobots.autoagent.tool.code_agent.desc` | `.params` | Task description requirements |
| `report_tool` | `autobots.autoagent.tool.report_tool.desc` | `.params` | fileType: markdown/ppt/html |
| `file_tool` | `autobots.autoagent.tool.file_tool.desc` | `.params` | `truncate_len: 30000` |
| `deep_search_tool` | `autobots.autoagent.tool.deep_search_tool.desc` | `.params` | Empty params (configured elsewhere) |

**Sources:** [genie-backend/src/main/resources/application.yml:76-121]()

### Structured Prompt Configuration

The backend includes additional prompt templates for structured output parsing and tool invocation.

**System Prompts:**

| Prompt Type | Config Key | Purpose |
|-------------|------------|---------|
| Tool Format Instructions | `struct_parse_tool_system_prompt` | JSON output format, tool calling syntax |
| Pre/Post Prompts | `struct_pre_post_prompt_config` | Phase-specific prompt wrapping |
| Base Prompts | `genie_base_prompt` | General task handling instructions |
| SOP Prompts | `genie_sop_prompt` | Standard operating procedure templates |

**Sources:** [genie-backend/src/main/resources/application.yml:212-298]()

## Service Communication Patterns

The services communicate using various protocols and patterns optimized for real-time AI interactions and streaming responses.

### Inter-Service Communication Flow

```mermaid
sequenceDiagram
    participant UI as "genie-frontend:3000"
    participant BE as "genie-backend:8080" 
    participant TS as "genie-tool:1601"
    participant MCP as "mcp-client:8188"
    participant EXT as "External APIs"
    
    UI->>+BE: HTTP POST /api/chat<br/>sendMessage()
    BE->>BE: Agent Selection<br/>autobots.autoagent
    
    par Tool Service Calls
        BE->>+TS: HTTP POST /code_interpreter<br/>code_interpreter_url
        TS->>EXT: LLM API Call
        EXT-->>TS: Model Response
        TS-->>-BE: Tool Result
    and Search Service Calls  
        BE->>+TS: HTTP POST /deep_search<br/>deep_search_url
        TS->>EXT: Search API Call
        EXT-->>TS: Search Results
        TS-->>-BE: Search Data
    and MCP Protocol Calls
        BE->>+MCP: HTTP POST /mcp<br/>mcp_client_url
        MCP->>EXT: MCP Protocol Message
        EXT-->>MCP: Protocol Response
        MCP-->>-BE: Formatted Response
    end
    
    BE-->>UI: SSE Stream<br/>handleMessage()
    
    Note over UI,EXT: All responses stream via<br/>Server-Sent Events for<br/>real-time user feedback
```

**Sources:** [ui/src/components/ChatView/index.tsx:139-147](), [genie-backend/src/main/resources/application.yml:126-131]()

### Frontend Service Integration Points

The frontend integrates with backend services through specific communication patterns and message handling mechanisms.

| Message Type | Handler | Service Endpoint | Purpose |
|-------------|---------|------------------|---------|
| `tool_result` | `useContent.ts` | `/api/chat` | Tool execution results |
| `code` | `useContent.ts` | `/api/chat` | Code interpreter output |
| `data_analysis` | `useContent.ts` | `/data/chatQuery` | Data analysis results |
| `deep_search` | `useContent.ts` | `/api/chat` | Search results |
| `report` | `useContent.ts` | `/api/chat` | Generated reports |

**Sources:** [ui/src/components/ActionPanel/useContent.ts:18-45](), [ui/src/components/ChatView/index.tsx:236-237]()

## Service Configuration Management

Each service maintains its configuration through dedicated files that define runtime behavior, external integrations, and operational parameters.

### Configuration File Structure

| Service | Config File | Key Sections | Purpose |
|---------|-------------|--------------|---------|
| Backend | `application.yml` | `spring`, `autobots`, `llm` | Agent configs, DB settings, LLM providers |
| Tool Service | `.env_template` | API keys, model names, URLs | External service integration |
| Frontend | `vite.config.ts` | Proxy settings, build config | Development and production builds |

### Service URL Configuration Matrix

| Backend Config Key | Target Service | Default URL | Purpose |
|-------------------|----------------|-------------|---------|
| `code_interpreter_url` | genie-tool | `http://127.0.0.1:1601` | Code execution |
| `deep_search_url` | genie-tool | `http://127.0.0.1:1601` | Search operations |  
| `knowledge_url` | genie-tool | `http://127.0.0.1:1601` | Knowledge base queries |
| `data_analysis_url` | genie-tool | `http://127.0.0.1:1601` | Data analysis |
| `mcp_client_url` | mcp-client | `http://127.0.0.1:8188` | Protocol communication |

**Sources:** [genie-backend/src/main/resources/application.yml:126-131]()

---

