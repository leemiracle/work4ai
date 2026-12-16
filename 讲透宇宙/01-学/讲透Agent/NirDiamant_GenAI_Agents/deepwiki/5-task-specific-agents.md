<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 5 Task-Specific Agents · fetched 2026-11-13 -->

# Task-Specific Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



Task-specific agents are specialized AI implementations designed for particular business and professional use cases. Unlike simple conversational agents that handle general queries, task-specific agents incorporate domain expertise, specialized workflows, and external tool integration to solve targeted problems. This category includes agents for project management, contract analysis, web testing, research automation, and other professional domains.

This page provides an overview of the task-specific agents in the repository. Each agent has a dedicated sub-page with detailed implementation information.

## Agent Categories

The repository includes eight task-specific agents addressing different professional domains:

| Agent | Primary Framework | Key Capabilities | Domain |
|-------|-------------------|------------------|---------|
| Car Buyer Agent | LangGraph | Web scraping (Playwright), filter generation, listing analysis | Shopping/Research |
| Project Manager Assistant | LangGraph | Task generation, dependency mapping, scheduling, risk assessment | Project Management |
| ClauseAI | LangGraph + Pinecone | Clause retrieval, multi-role review, contract modification tracking | Legal/Compliance |
| E2E Testing Agent | LangGraph + Playwright | Test generation from natural language, browser automation | Software QA |
| Taskifier | LangGraph | Work history analysis, behavioral patterns, workflow generation | Task Management |
| Journalism Assistant | LangGraph | Fact-checking, tone analysis, bias detection, quote extraction | Content Analysis |
| Academic Research Agent | LangGraph | Research planning, paper generation, literature workflows | Academic |
| Systematic Review Agent | LangGraph | Data extraction, meta-analysis, visualization pipelines | Scientific Research |

Sources:
- README.md:100-146


## Common Architecture Patterns

Task-specific agents in this repository share several implementation patterns:

**Framework Usage:**
- **LangGraph StateGraph**: Primary orchestration mechanism using `StateGraph` class with typed state objects
- **State Management**: `TypedDict` or Pydantic models extending `MessagesState` for conversation context
- **Node Functions**: Discrete processing functions registered as graph nodes
- **Conditional Routing**: Decision nodes using conditional edges for workflow branching

**Typical Workflow Structure:**
```mermaid
flowchart LR
    input[/"User Input"/] --> stateInit["State Initialization<br/>(TypedDict/Pydantic)"]
    stateInit --> node1["Processing Node 1<br/>(Python function)"]
    node1 --> decision{"Conditional<br/>Edge"}
    decision -- "Path A" --> nodeA["Node A"]
    decision -- "Path B" --> nodeB["Node B"]
    nodeA --> llmCall["LLM Call<br/>(ChatOpenAI)"]
    nodeB --> llmCall
    llmCall --> toolCall["External Tool<br/>(API/Service)"]
    toolCall --> output[/"Response"/]
```

**Core Components:**
- **State Classes**: Track context, inputs, outputs, and intermediate results (e.g., `State(MessagesState)`)
- **LLM Integration**: `ChatOpenAI` instances with model selection (typically GPT-4o or GPT-4o-mini)
- **Tool Integration**: External services via APIs, web scraping libraries, or database connectors
- **Workflow Compilation**: `StateGraph.compile()` generates executable workflows

Sources:
- README.md:100-146
- all_agents_tutorials/langgraph-tutorial.ipynb:84-180

## Agent Implementations

### Car Buyer Agent

Web scraping agent for finding vehicles matching user criteria. Uses Playwright for browser automation, LangGraph for workflow orchestration, and LLM-based filter generation.

**Core Classes:**
- `State(MessagesState)`: Tracks user needs, filters, and listings
- `AutotraderInterface(WebsiteInterface)`: Web scraping implementation
- Workflow nodes: `ask_user_needs`, `build_filters`, `crawl`, `provide_insights`

**Workflow:** User query → needs analysis → filter generation → web scraping → listing retrieval → insights

See [Car Buyer Agent](#5.1) for detailed implementation.

Sources:
- README.md:138-140

### Project Manager Assistant

Automates project planning from descriptions to executable plans. Uses GPT-4o-mini with structured outputs (Pydantic models) for task generation, dependency analysis, scheduling, allocation, and risk assessment. Includes self-reflection loop for iterative optimization.

**Core Components:**
- Task generation node with LLM-based breakdown
- Dependency mapping via directed graphs
- Gantt chart visualization across iterations
- Risk scoring with reflection-based improvements

**Workflow:** Project description → task generation → dependency mapping → scheduling → allocation → risk assessment → self-reflection loop

See [Project Manager Assistant](#5.2) for detailed implementation.

Sources:
- README.md:280-289

### ClauseAI (Contract Analysis)

Multi-agent system for contract review using `ClauseRetriever` with Pinecone vector store for clause comparison. Implements parallel test case generation and modification tracking.

**Core Components:**
- `ClauseRetriever`: Pinecone-based semantic clause search
- Multi-role review planning (legal, compliance, business perspectives)
- Pydantic models for data validation
- Customizable report generation

**Workflow:** Contract upload → clause extraction → vector embedding → multi-role analysis → parallel test generation → report compilation

See [ClauseAI: Contract Analysis](#5.3) for detailed implementation.

Sources:
- README.md:291-300

### E2E Testing Agent

Converts natural language test instructions into executable Playwright scripts. Uses LLM-based code generation with validation and execution steps.

**Core Components:**
- `TypedDict` state management for test lifecycle
- Playwright integration for browser automation
- DOM state analysis for accurate element targeting
- LLM-based code generation with error handling
- Comprehensive test reporting

**Workflow:** Natural language instructions → test parsing → code generation → validation → Playwright execution → results analysis

See [E2E Testing Agent](#5.4) for detailed implementation.

Sources:
- README.md:302-311

### Taskifier

Analyzes work history to understand behavioral patterns and generates customized task workflows. Implements information gathering and style-based task allocation.

**Core Components:**
- Behavioral analysis from historical work data
- Custom workflow generation based on working style
- Information gathering for context-aware planning
- Task decomposition and prioritization

**Workflow:** Task input → work history analysis → behavioral pattern detection → custom workflow generation

See [Taskifier: Task Management](#5.5) for detailed implementation.

Sources:
- README.md:141-142

### Journalism Assistant

Content analysis system for journalistic workflows. Integrates web search (DuckDuckGo), document parsing (PyMuPDFLoader, WebBaseLoader), and text splitting (RecursiveCharacterTextSplitter).

**Core Capabilities:**
- Summarization with structured JSON output
- Fact-checking via web search integration
- Tone analysis for content style
- Quote extraction from documents
- Bias detection and review

**Workflow:** Content input → document parsing → fact verification → tone analysis → bias detection → comprehensive report

See [Journalism Assistant](#5.6) for detailed implementation.

Sources:
- README.md:506-512

### Academic Research Agent

Research plan generation and paper writing using LangGraph workflows. Implements structured academic task execution.

**Core Components:**
- Multi-step research planning workflows
- Paper generation pipelines
- Literature review integration
- Academic writing assistance

See [Academic Research Agent](#5.7) for detailed implementation.

Sources:
- README.md:107-108

### Systematic Review Agent

Scientific article processing for systematic reviews. Includes data extraction, meta-analysis, and visualization.

**Core Components:**
- Data extraction pipelines from scientific papers
- Meta-analysis computation
- Statistical visualization generation
- Structured review protocols

See [Systematic Review Agent](#5.8) for detailed implementation.

Sources:
- README.md:144-146

## Code Entity Mapping

### Framework Components to Code Classes

**LangGraph StateGraph Pattern:**
```mermaid
flowchart TD
    userInput[/"Natural Language:<br/>'Find me a car under $20k'"/] --> stateClass["Code Entity:<br/>State(MessagesState)"]
    stateClass --> graphDef["StateGraph<br/>initialization"]
    graphDef --> addNode1["add_node()<br/>registering functions"]
    addNode1 --> addEdge["add_edge()<br/>add_conditional_edges()"]
    addEdge --> compile["graph.compile()"]
    compile --> invoke["graph.invoke()"]
    invoke --> nodeFunc["Node Function:<br/>ask_user_needs()"]
    nodeFunc --> llm["ChatOpenAI<br/>(model='gpt-4o-mini')"]
    llm --> toolClass["Tool Class:<br/>AutotraderInterface"]
    toolClass --> output[/"Output:<br/>Structured Results"/]
```

**External Service Integration:**
```mermaid
flowchart LR
    nodeFunc["Node Function"] --> apiCall["API/Service Call"]
    
    subgraph "External Services"
        playwright["Playwright<br/>(Browser Automation)"]
        pinecone["Pinecone<br/>(Vector Store)"]
        newsapi["NewsAPI<br/>(Content Retrieval)"]
        tavily["Tavily Search<br/>(Web Search)"]
    end
    
    apiCall --> playwright
    apiCall --> pinecone
    apiCall --> newsapi
    apiCall --> tavily
    
    playwright --> results["Scraped Data"]
    pinecone --> results["Semantic Search"]
    newsapi --> results["Articles"]
    tavily --> results["Search Results"]
```

Sources:
- README.md:100-146
- all_agents_tutorials/langgraph-tutorial.ipynb:84-180

## Conclusion

Task-specific agents represent a powerful approach to solving domain-specific problems using AI. By combining LLM capabilities with specialized knowledge and tools, these agents deliver superior performance in their targeted domains. The patterns and architectures demonstrated in this repository provide a foundation for developing custom task-specific agents for a wide range of applications.

For implementations of multi-agent systems that combine multiple specialized agents, see [Multi-Agent Systems](#5).

---

