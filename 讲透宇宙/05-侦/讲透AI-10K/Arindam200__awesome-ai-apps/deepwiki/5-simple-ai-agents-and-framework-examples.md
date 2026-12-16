<!-- source: DeepWiki mcp.deepwiki.com · repo Arindam200/awesome-ai-apps · page 5 Simple AI Agents and Framework Examples · fetched 2026-11-19 -->

# Simple AI Agents and Framework Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb](simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb)
- [simple_ai_agents/agno_ai_examples/README.md](simple_ai_agents/agno_ai_examples/README.md)

</details>



This section covers foundational AI agent implementations using the Agno framework, demonstrating three core patterns: basic web-enabled agents, knowledge-enhanced agents with vector databases, and multi-agent coordination systems. These examples serve as practical templates for building AI agents with varying levels of complexity and specialization.

For advanced multi-agent systems with complex workflows, see [Advanced AI Agents](#2). For Model Context Protocol implementations, see [MCP Agents](#3). For document processing and RAG applications, see [RAG Applications](#4).

## Agent Architecture Patterns

The Agno framework provides three primary architectural patterns for building AI agents, each with increasing complexity and capability.

```mermaid
graph TB
    subgraph "Basic Agent Pattern"
        BasicAgent["Agent"]
        BasicModel["Nebius Model"]
        BasicTool["DuckDuckGoTools"]
        BasicAgent --> BasicModel
        BasicAgent --> BasicTool
    end
    
    subgraph "Knowledge-Enhanced Agent Pattern" 
        KnowledgeAgent["Agent"]
        KnowledgeModel["Nebius Model"]
        KnowledgeTools["DuckDuckGoTools"]
        KnowledgeBase["PDFUrlKnowledgeBase"]
        VectorDB["CouchbaseSearch"]
        Embedder["OpenAIEmbedder"]
        
        KnowledgeAgent --> KnowledgeModel
        KnowledgeAgent --> KnowledgeTools
        KnowledgeAgent --> KnowledgeBase
        KnowledgeBase --> VectorDB
        VectorDB --> Embedder
    end
    
    subgraph "Multi-Agent System Pattern"
        Coordinator["Agent (Coordinator)"]
        WebAgent["Agent (Web Specialist)"]
        FinanceAgent["Agent (Finance Specialist)"]
        CoordModel["Nebius Model"]
        WebModel["Nebius Model"] 
        FinanceModel["Nebius Model"]
        WebTools["DuckDuckGoTools"]
        FinanceTools["YFinanceTools"]
        
        Coordinator --> CoordModel
        Coordinator --> WebAgent
        Coordinator --> FinanceAgent
        WebAgent --> WebModel
        WebAgent --> WebTools
        FinanceAgent --> FinanceModel
        FinanceAgent --> FinanceTools
    end
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:107-122](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:302-341](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:416-460]()

## Core Agent Components

The fundamental building blocks of Agno agents map to specific code entities that handle different aspects of agent functionality.

```mermaid
graph LR
    subgraph "Core Components"
        Agent["agno.agent.Agent"]
        Model["agno.models.nebius.Nebius"]
        Tools["Tool Classes"]
        Knowledge["Knowledge Components"]
        VectorDB["Vector Database"]
    end
    
    subgraph "Tool Implementations"
        DuckDuckGo["agno.tools.duckduckgo.DuckDuckGoTools"]
        YFinance["agno.tools.yfinance.YFinanceTools"]
    end
    
    subgraph "Knowledge System"
        PDFKnowledge["agno.knowledge.pdf_url.PDFUrlKnowledgeBase"]
        CouchbaseDB["agno.vectordb.couchbase.CouchbaseSearch"]
        OpenAIEmbed["agno.embedder.openai.OpenAIEmbedder"]
    end
    
    Agent --> Model
    Agent --> Tools
    Agent --> Knowledge
    Tools --> DuckDuckGo
    Tools --> YFinance
    Knowledge --> PDFKnowledge
    Knowledge --> VectorDB
    VectorDB --> CouchbaseDB
    VectorDB --> OpenAIEmbed
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:108-111](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:282-287](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:411-414]()

## Basic Web-Enabled Agent

The simplest agent pattern combines the `Agent` class with `Nebius` model and `DuckDuckGoTools` for web search capabilities.

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| Model | `Nebius` | `meta-llama/Llama-3.3-70B-Instruct` |
| Tools | `DuckDuckGoTools` | Default search parameters |
| Output | Markdown rendering | `markdown=True` |

The basic agent initialization follows this pattern:

```python
agent = Agent(
    model=Nebius(
        id="meta-llama/Llama-3.3-70B-Instruct",
        api_key=os.getenv("NEBIUS_API_KEY")
    ),
    tools=[DuckDuckGoTools()],
    markdown=True
)
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:112-122]()

## Knowledge-Enhanced Agent Architecture

The knowledge-enhanced pattern extends the basic agent with specialized domain knowledge through `PDFUrlKnowledgeBase` and vector search via `CouchbaseSearch`.

```mermaid
graph TB
    subgraph "Knowledge Pipeline"
        PDF["PDF Source"]
        PDFLoader["PDFUrlKnowledgeBase"]
        VectorStore["CouchbaseSearch"]
        SearchIndex["vector_search_fts_index"]
        Embeddings["OpenAIEmbedder"]
    end
    
    subgraph "Agent System"
        KnowAgent["Agent"]
        SearchTool["search_knowledge_base"]
        WebTool["duckduckgo_search"]
        Model["Nebius Model"]
    end
    
    PDF --> PDFLoader
    PDFLoader --> VectorStore
    VectorStore --> SearchIndex
    VectorStore --> Embeddings
    KnowAgent --> SearchTool
    KnowAgent --> WebTool
    KnowAgent --> Model
    SearchTool --> VectorStore
```

### Vector Database Configuration

The `CouchbaseSearch` configuration requires specific parameters for proper vector storage and retrieval:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `bucket_name` | `"recipe_bucket"` | Couchbase bucket identifier |
| `scope_name` | `"recipe_scope"` | Document scope within bucket |
| `collection_name` | `"recipes"` | Collection for recipe documents |
| `search_index` | `"vector_search_fts_index"` | Full-text search index name |
| `embedder` | `OpenAIEmbedder` | Vector embedding generation |
| `dimensions` | `3072` | Embedding vector dimensions |

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:316-334](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:286-300]()

## Multi-Agent Coordination System

The multi-agent pattern implements specialized agents that coordinate through task delegation. The coordinator agent manages two specialist agents: `web_agent` and `finance_agent`.

### Agent Specialization Table

| Agent Role | Model | Tools | Specialization |
|------------|-------|-------|----------------|
| Web Agent | `Nebius` 70B | `DuckDuckGoTools` | General web search and information retrieval |
| Finance Agent | `Nebius` 70B | `YFinanceTools` | Stock data, analyst recommendations, company info |
| Coordinator | `Nebius` 70B | Agent team | Task delegation and result synthesis |

### Task Delegation Flow

```mermaid
sequenceDiagram
    participant User
    participant Coordinator as "agent_team (Coordinator)"
    participant WebAgent as "web_agent" 
    participant FinanceAgent as "finance_agent"
    participant Tools as "External APIs"
    
    User->>Coordinator: "Market outlook for AI semiconductors?"
    Coordinator->>WebAgent: transfer_task_to_web_agent()
    Coordinator->>FinanceAgent: transfer_task_to_finance_agent()
    
    WebAgent->>Tools: duckduckgo_search()
    FinanceAgent->>Tools: YFinanceTools API calls
    
    WebAgent-->>Coordinator: Market analysis results
    FinanceAgent-->>Coordinator: Stock price data
    
    Coordinator->>User: Synthesized response with tables
```

### Finance Agent Tool Configuration

The `YFinanceTools` provides multiple financial data capabilities:

```python
tools=[YFinanceTools(
    stock_price=True, 
    analyst_recommendations=True, 
    company_info=True
)]
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:440-444](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:447-460]()

## Implementation Examples

The notebook demonstrates three concrete implementations with specific use cases and configurations.

### Basic Agent Query Example

The basic agent handles general queries using web search:
- Query: `"How are the golden state warriors doing this 2024-2025 season?"`
- Tool call: `duckduckgo_search(query=Golden State Warriors 2024-2025 season, max_results=5)`
- Response includes web search results with source attribution

### Knowledge Agent Query Examples

The Thai cuisine expert agent demonstrates knowledge base integration:
- Query 1: `"How do I make chicken and galangal in coconut milk soup"`
- Query 2: `"What is the history of Thai curry?"`
- Tool calls: `search_knowledge_base()` followed by `duckduckgo_search()` for supplementary information

### Multi-Agent System Query Example

The coordinator agent delegates tasks to specialists:
- Query: `"What's the market outlook and financial performance of AI semiconductor companies?"`
- Delegation: `transfer_task_to_web_agent()` and `transfer_task_to_finance_agent()`
- Result synthesis includes formatted tables and multiple data sources

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:121](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:349-350](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:461]()

---

