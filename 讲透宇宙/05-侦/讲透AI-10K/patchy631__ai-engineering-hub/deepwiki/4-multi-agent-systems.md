<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 4 Multi-Agent Systems · fetched 2026-11-19 -->

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-with-mcp-memory/.env.example](agent-with-mcp-memory/.env.example)
- [agent-with-mcp-memory/README.md](agent-with-mcp-memory/README.md)
- [agent-with-mcp-memory/assets/agent-crashcourse1.gif](agent-with-mcp-memory/assets/agent-crashcourse1.gif)
- [agent-with-mcp-memory/assets/agent-crashcourse2.gif](agent-with-mcp-memory/assets/agent-crashcourse2.gif)
- [agent-with-mcp-memory/assets/thumbnail.jpeg](agent-with-mcp-memory/assets/thumbnail.jpeg)
- [agent-with-mcp-memory/assets/zep-memory.gif](agent-with-mcp-memory/assets/zep-memory.gif)
- [agent-with-mcp-memory/demo.ipynb](agent-with-mcp-memory/demo.ipynb)
- [agent-with-mcp-memory/pyproject.toml](agent-with-mcp-memory/pyproject.toml)
- [agent-with-mcp-memory/server.py](agent-with-mcp-memory/server.py)
- [agent-with-mcp-memory/uv.lock](agent-with-mcp-memory/uv.lock)
- [financial-analyst-deepseek/.gitignore](financial-analyst-deepseek/.gitignore)
- [financial-analyst-deepseek/README.md](financial-analyst-deepseek/README.md)
- [financial-analyst-deepseek/building-financial-analyst.ipynb](financial-analyst-deepseek/building-financial-analyst.ipynb)
- [financial-analyst-deepseek/finance_crew.py](financial-analyst-deepseek/finance_crew.py)
- [financial-analyst-deepseek/pyproject.toml](financial-analyst-deepseek/pyproject.toml)
- [financial-analyst-deepseek/server.py](financial-analyst-deepseek/server.py)
- [financial-analyst-deepseek/uv.lock](financial-analyst-deepseek/uv.lock)
- [web-browsing-agent/.env.example](web-browsing-agent/.env.example)
- [web-browsing-agent/README.md](web-browsing-agent/README.md)
- [web-browsing-agent/flow.py](web-browsing-agent/flow.py)
- [web-browsing-agent/prompts.txt](web-browsing-agent/prompts.txt)
- [web-browsing-agent/pyproject.toml](web-browsing-agent/pyproject.toml)
- [web-browsing-agent/stagehand_tool.py](web-browsing-agent/stagehand_tool.py)
- [web-browsing-agent/uv.lock](web-browsing-agent/uv.lock)

</details>



This section covers CrewAI-based multi-agent workflows and orchestration systems for various domains including web automation, financial analysis, and memory-enhanced conversational AI. These systems demonstrate advanced agent coordination patterns, tool integration via MCP protocol, and state management across different use cases.

For RAG-based agent systems, see [Agentic RAG](#2.4). For MCP protocol implementations, see [MCP Protocol Systems](#5).

## Architecture Overview

The multi-agent systems in this repository follow a common architectural pattern built on CrewAI framework with specialized components for different domains:

```mermaid
graph TB
    subgraph "Agent Orchestration Layer"
        CrewAI["CrewAI Framework"]
        Flows["CrewAI Flows"]
        Tasks["Task Definitions"]
    end
    
    subgraph "Agent Types"
        PlannerAgent["Planner Agents"]
        ExecutionAgent["Execution Agents"]
        SynthesisAgent["Synthesis Agents"]
        MemoryAgent["Memory-Enhanced Agents"]
    end
    
    subgraph "Tool Integration"
        MCP["MCP Protocol"]
        StagehandTool["stagehand_browser_tool"]
        LinkupTool["web_search"]
        CodeInterpreter["CodeInterpreterTool"]
    end
    
    subgraph "State Management"
        FlowState["BrowserAutomationFlowState"]
        GraphitiMemory["Graphiti Memory"]
        SessionState["Session Persistence"]
    end
    
    subgraph "External Systems"
        Ollama["Ollama (Local LLMs)"]
        OpenAI["OpenAI API"]
        Stagehand["Stagehand Browser"]
        YFinance["yfinance API"]
    end
    
    CrewAI --> PlannerAgent
    CrewAI --> ExecutionAgent
    CrewAI --> SynthesisAgent
    Flows --> FlowState
    
    PlannerAgent --> MCP
    ExecutionAgent --> StagehandTool
    ExecutionAgent --> CodeInterpreter
    MemoryAgent --> GraphitiMemory
    
    MCP --> LinkupTool
    StagehandTool --> Stagehand
    CodeInterpreter --> YFinance
    
    PlannerAgent --> Ollama
    ExecutionAgent --> OpenAI
    SynthesisAgent --> Ollama
```

Sources: [web-browsing-agent/flow.py:1-162](), [financial-analyst-deepseek/finance_crew.py:1-103](), [agent-with-mcp-memory/server.py:1-22]()

## Core Agent Orchestration Patterns

### CrewAI Flow Architecture

The system implements sophisticated multi-agent workflows using CrewAI's Flow pattern, demonstrated in the browser automation system:

```mermaid
graph LR
    subgraph "BrowserAutomationFlow"
        StartFlow["start_flow()"]
        PlanTask["plan_task()"]
        HandleAutomation["handle_browser_automation()"]
        SynthesizeResult["synthesize_result()"]
    end
    
    subgraph "State Management"
        FlowState["BrowserAutomationFlowState"]
        Query["query: str"]
        Result["result: str"]
    end
    
    subgraph "Agent Specialization"
        PlannerAgent["planner_agent"]
        AutomationAgent["automation_agent"]
        SynthesisAgent["synthesis_agent"]
    end
    
    subgraph "Data Models"
        AutomationPlan["AutomationPlan"]
        TaskDescription["task_description: str"]
        WebsiteUrl["website_url: str"]
    end
    
    StartFlow --> PlanTask
    PlanTask --> HandleAutomation
    HandleAutomation --> SynthesizeResult
    
    FlowState --> Query
    FlowState --> Result
    
    PlanTask --> PlannerAgent
    HandleAutomation --> AutomationAgent
    SynthesizeResult --> SynthesisAgent
    
    PlannerAgent --> AutomationPlan
    AutomationPlan --> TaskDescription
    AutomationPlan --> WebsiteUrl
```

Sources: [web-browsing-agent/flow.py:45-144]()

### Sequential Agent Processing

Financial analysis demonstrates sequential agent coordination with structured outputs:

```mermaid
graph TD
    subgraph "Financial Analysis Crew"
        QueryInput["User Query Input"]
        QueryParser["query_parser_agent"]
        CodeWriter["code_writer_agent"]
        CodeExecutor["code_execution_agent"]
    end
    
    subgraph "Structured Outputs"
        QueryAnalysisOutput["QueryAnalysisOutput"]
        Symbols["symbols: list[str]"]
        Timeframe["timeframe: str"]
        Action["action: str"]
    end
    
    subgraph "Processing Tasks"
        ParsingTask["query_parsing_task"]
        WritingTask["code_writer_task"]
        ExecutionTask["code_execution_task"]
    end
    
    subgraph "External Integration"
        DeepseekR1["deepseek-r1:7b"]
        YFinanceAPI["yfinance API"]
        CodeInterpreterTool["CodeInterpreterTool"]
    end
    
    QueryInput --> QueryParser
    QueryParser --> CodeWriter
    CodeWriter --> CodeExecutor
    
    QueryParser --> QueryAnalysisOutput
    QueryAnalysisOutput --> Symbols
    QueryAnalysisOutput --> Timeframe
    QueryAnalysisOutput --> Action
    
    QueryParser --> ParsingTask
    CodeWriter --> WritingTask
    CodeExecutor --> ExecutionTask
    
    QueryParser --> DeepseekR1
    CodeWriter --> DeepseekR1
    CodeExecutor --> CodeInterpreterTool
    CodeInterpreterTool --> YFinanceAPI
```

Sources: [financial-analyst-deepseek/finance_crew.py:13-92]()

## Memory and State Management

### MCP Memory Integration

The agent memory system leverages MCP protocol for persistent storage and retrieval:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `web_search` | LinkupClient integration | Real-time web search capabilities |
| `FastMCP` | MCP server on port 8080 | Tool orchestration endpoint |
| Graphiti Memory | Graph-based storage | Human-like memory patterns |
| Opik | Observability framework | Agent tracing and monitoring |

```mermaid
graph TB
    subgraph "Memory Architecture"
        MCPServer["FastMCP('linkup-server')"]
        LinkupClient["LinkupClient()"]
        GraphitiStorage["Graphiti Memory"]
        OpikTracing["Opik Observability"]
    end
    
    subgraph "Agent Operations"
        WebSearchTool["web_search(query: str)"]
        MemoryRetrieval["Memory Retrieval"]
        ContextStorage["Context Storage"]
    end
    
    subgraph "Data Flow"
        UserQuery["User Query"]
        SearchResults["Search Results"]
        MemoryContext["Memory Context"]
        AgentResponse["Agent Response"]
    end
    
    MCPServer --> WebSearchTool
    LinkupClient --> WebSearchTool
    WebSearchTool --> SearchResults
    
    GraphitiStorage --> MemoryRetrieval
    MemoryRetrieval --> MemoryContext
    ContextStorage --> GraphitiStorage
    
    OpikTracing --> MCPServer
    OpikTracing --> GraphitiStorage
    
    UserQuery --> WebSearchTool
    SearchResults --> AgentResponse
    MemoryContext --> AgentResponse
    AgentResponse --> ContextStorage
```

Sources: [agent-with-mcp-memory/server.py:1-22](), [agent-with-mcp-memory/README.md:31-40]()

## Tool Integration Patterns

### Browser Automation Tools

The web browsing system integrates Stagehand for AI-powered browser automation:

```mermaid
graph LR
    subgraph "Tool Definition"
        StagehandBrowserTool["@tool('Stagehand Browser Tool')"]
        FunctionDef["stagehand_browser_tool()"]
        Parameters["task_description: str, website_url: str"]
    end
    
    subgraph "Stagehand Integration"
        BrowserAutomation["browser_automation()"]
        StagehandConfig["StagehandConfig"]
        StagehandAgent["stagehand.agent()"]
    end
    
    subgraph "Configuration"
        LocalEnv["env='LOCAL'"]
        ModelName["model_name='gpt-4o'"]
        SelfHeal["self_heal=True"]
        SystemPrompt["system_prompt"]
    end
    
    subgraph "Execution Flow"
        GotoPage["stagehand.page.goto()"]
        AgentExecute["agent.execute()"]
        MaxSteps["max_steps=20"]
        AutoScreenshot["auto_screenshot=True"]
    end
    
    StagehandBrowserTool --> FunctionDef
    FunctionDef --> Parameters
    FunctionDef --> BrowserAutomation
    
    BrowserAutomation --> StagehandConfig
    StagehandConfig --> LocalEnv
    StagehandConfig --> ModelName
    StagehandConfig --> SelfHeal
    
    StagehandConfig --> StagehandAgent
    StagehandAgent --> GotoPage
    StagehandAgent --> AgentExecute
    AgentExecute --> MaxSteps
    AgentExecute --> AutoScreenshot
```

Sources: [web-browsing-agent/stagehand_tool.py:11-55](), [web-browsing-agent/flow.py:19-33]()

### MCP Financial Analysis Tools

The financial analysis system exposes tools via MCP protocol:

| Tool Function | Parameters | Return Type | Purpose |
|---------------|------------|-------------|---------|
| `analyze_stock` | `query: str` | `str` | Generate Python analysis code |
| `save_code` | `code: str` | `str` | Save code to stock_analysis.py |
| `run_code_and_show_plot` | None | `str` | Execute saved analysis code |

```mermaid
graph TD
    subgraph "MCP Tool Server"
        FastMCPServer["FastMCP('financial-analyst')"]
        AnalyzeStockTool["@mcp.tool() analyze_stock"]
        SaveCodeTool["@mcp.tool() save_code"]
        RunCodeTool["@mcp.tool() run_code_and_show_plot"]
    end
    
    subgraph "Core Processing"
        RunFinancialAnalysis["run_financial_analysis(query)"]
        CrewKickoff["crew.kickoff(inputs={'query': query})"]
        FileOperations["File I/O Operations"]
    end
    
    subgraph "Agent Workflow"
        QueryParser["Query Analysis"]
        CodeGeneration["Python Code Generation"]
        CodeExecution["Code Execution"]
    end
    
    subgraph "Output Artifacts"
        StockAnalysisPy["stock_analysis.py"]
        PlotGeneration["Matplotlib Plots"]
        AnalysisResults["Analysis Results"]
    end
    
    FastMCPServer --> AnalyzeStockTool
    FastMCPServer --> SaveCodeTool
    FastMCPServer --> RunCodeTool
    
    AnalyzeStockTool --> RunFinancialAnalysis
    RunFinancialAnalysis --> CrewKickoff
    
    CrewKickoff --> QueryParser
    QueryParser --> CodeGeneration
    CodeGeneration --> CodeExecution
    
    SaveCodeTool --> FileOperations
    FileOperations --> StockAnalysisPy
    RunCodeTool --> StockAnalysisPy
    StockAnalysisPy --> PlotGeneration
    PlotGeneration --> AnalysisResults
```

Sources: [financial-analyst-deepseek/server.py:7-60](), [financial-analyst-deepseek/finance_crew.py:94-98]()

## Agent Specialization and LLM Configuration

### Multi-LLM Architecture

Different agents use specialized LLMs optimized for their tasks:

| Agent Type | LLM Configuration | Use Case |
|------------|------------------|----------|
| `planner_llm` | `ollama/gpt-oss` | Task planning and decomposition |
| `automation_llm` | `openai/gpt-4` | Complex browser automation |
| `response_llm` | `ollama/gpt-oss` | Response synthesis |
| `deepseek_llm` | `ollama/deepseek-r1:7b` | Financial analysis reasoning |

### Agent Role Definitions

The system defines specialized agent roles with specific capabilities:

```mermaid
graph TB
    subgraph "Planner Agents"
        AutomationPlanner["Automation Planner Specialist"]
        StockAnalyst["Stock Data Analyst"]
        PlannerGoal["Plan automation tasks / Extract stock details"]
    end
    
    subgraph "Execution Agents"
        BrowserSpecialist["Browser Automation Specialist"]
        PythonDeveloper["Senior Python Developer"]
        ExecutionGoal["Execute browser automation / Write visualization code"]
    end
    
    subgraph "Synthesis Agents"
        ResponseSpecialist["Response Synthesis Specialist"]
        CodeExecutor["Senior Code Execution Expert"]
        SynthesisGoal["Craft user-friendly responses / Execute and fix code"]
    end
    
    subgraph "Agent Capabilities"
        ToolIntegration["tools=[stagehand_browser_tool]"]
        CodeExecution["allow_code_execution=True"]
        Delegation["allow_delegation=True"]
        Memory["memory=True"]
    end
    
    AutomationPlanner --> PlannerGoal
    StockAnalyst --> PlannerGoal
    
    BrowserSpecialist --> ExecutionGoal
    PythonDeveloper --> ExecutionGoal
    
    ResponseSpecialist --> SynthesisGoal
    CodeExecutor --> SynthesisGoal
    
    BrowserSpecialist --> ToolIntegration
    CodeExecutor --> CodeExecution
    CodeExecutor --> Delegation
    StockAnalyst --> Memory
```

Sources: [web-browsing-agent/flow.py:60-102](), [financial-analyst-deepseek/finance_crew.py:31-85]()

## Development and Deployment Patterns

### Environment Configuration

Multi-agent systems require careful environment setup with model serving and API configurations:

| Configuration | Web Browsing | Financial Analysis | Memory Agent |
|---------------|--------------|-------------------|--------------|
| Local Models | `ollama/gpt-oss` | `ollama/deepseek-r1:7b` | `ollama/llama3.2` |
| External APIs | OpenAI GPT-4 | None | LinkupClient |
| Ports | Default | Default | MCP on 8080 |
| Dependencies | Playwright, Stagehand | yfinance, matplotlib | Graphiti, Opik |

### Execution Patterns

The systems demonstrate different execution patterns suited to their domains:

1. **Flow-based Execution** - Browser automation uses sequential flow with state passing
2. **Sequential Processing** - Financial analysis uses linear agent pipeline  
3. **Event-driven Processing** - Memory agents respond to MCP tool calls

```mermaid
graph LR
    subgraph "Execution Models"
        FlowExecution["Flow.kickoff_async()"]
        CrewExecution["crew.kickoff()"]
        MCPExecution["mcp.run(transport='sse')"]
    end
    
    subgraph "State Management"
        FlowState["Flow State Persistence"]
        CrewInputs["Crew Input Variables"]
        MCPContext["MCP Request Context"]
    end
    
    subgraph "Output Handling"
        AsyncResults["Async Result Handling"]
        SyncResults["Synchronous Results"]
        StreamingResults["SSE Streaming"]
    end
    
    FlowExecution --> FlowState
    CrewExecution --> CrewInputs
    MCPExecution --> MCPContext
    
    FlowState --> AsyncResults
    CrewInputs --> SyncResults
    MCPContext --> StreamingResults
```

Sources: [web-browsing-agent/flow.py:147-161](), [financial-analyst-deepseek/finance_crew.py:95-103](), [agent-with-mcp-memory/server.py:21-22]()

---

