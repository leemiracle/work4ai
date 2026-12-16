<!-- source: DeepWiki mcp.deepwiki.com · repo raga-ai-hub/RagaAI-Catalyst · page 5 Framework Integrations · fetched 2026-11-19 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/all_llm_provider/config.py](examples/all_llm_provider/config.py)
- [examples/all_llm_provider/run_all_llm_provider.py](examples/all_llm_provider/run_all_llm_provider.py)
- [examples/crewai/scifi_writer/scifi_writer.py](examples/crewai/scifi_writer/scifi_writer.py)
- [examples/custom_agents/travel_agent/config.py](examples/custom_agents/travel_agent/config.py)
- [examples/haystack/news_fetching/news_fetching.py](examples/haystack/news_fetching/news_fetching.py)
- [examples/langchain/medical_rag/diagnosis_agent.py](examples/langchain/medical_rag/diagnosis_agent.py)
- [examples/langgraph/personal_research_assistant/research_assistant.py](examples/langgraph/personal_research_assistant/research_assistant.py)
- [examples/llamaindex_examples/legal_research_rag/legal_rag.py](examples/llamaindex_examples/legal_research_rag/legal_rag.py)
- [examples/smolagents/most_upvoted_paper/most_upvoted_paper.py](examples/smolagents/most_upvoted_paper/most_upvoted_paper.py)
- [tests/README.md](tests/README.md)
- [tests/environment.yml](tests/environment.yml)
- [tests/examples/all_llm_provider/config.py](tests/examples/all_llm_provider/config.py)
- [tests/examples/crewai/scifi_writer/scifi_writer.py](tests/examples/crewai/scifi_writer/scifi_writer.py)
- [tests/examples/custom_agents/travel_agent/config.py](tests/examples/custom_agents/travel_agent/config.py)
- [tests/examples/haystack/news_fetching/news_fetching.py](tests/examples/haystack/news_fetching/news_fetching.py)
- [tests/examples/langchain/medical_rag/diagnosis_agent.py](tests/examples/langchain/medical_rag/diagnosis_agent.py)
- [tests/examples/langgraph/personal_research_assistant/research_assistant.py](tests/examples/langgraph/personal_research_assistant/research_assistant.py)
- [tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py](tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py)
- [tests/examples/smolagents/most_upvoted_paper/most_upvoted_paper.py](tests/examples/smolagents/most_upvoted_paper/most_upvoted_paper.py)

</details>



This document provides a technical overview of how RagaAI Catalyst integrates with popular LLM frameworks. The system supports seamless tracing, monitoring, and evaluation across different frameworks, enabling developers to gain insights into their LLM applications regardless of the underlying framework used.

For information about the core tracing system itself, see [Core Tracing System](#2).

## Integration Architecture

RagaAI Catalyst uses a standardized approach for integrating with various LLM frameworks. The integration architecture is designed to be minimally invasive while providing comprehensive tracing capabilities.

```mermaid
graph TD
    A["RagaAI Catalyst"] --> B["init_tracing()"]
    B --> C["Tracing System"]
    
    C --> D["Framework Integrations"]
    D --> E["LangChain"]
    D --> F["LlamaIndex"]
    D --> G["CrewAI"]
    D --> H["LangGraph"]
    D --> I["SmoLAgents"]
    D --> J["Haystack"]
    
    C --> K["Tracing Decorators"]
    K --> L["trace_llm"]
    K --> M["trace_agent"]
    K --> N["trace_tool"]
    K --> O["trace_custom"]
    
    L --> E
    L --> F
    L --> G
    L --> H
    L --> I
    L --> J
    
    M --> E
    M --> G
    M --> H
    M --> I
    M --> J
    
    N --> E
    N --> F
    N --> H
```

Sources:
- [examples/crewai/scifi_writer/scifi_writer.py:7-23]()
- [examples/langgraph/personal_research_assistant/research_assistant.py:16-34]()
- [examples/llamaindex_examples/legal_research_rag/legal_rag.py:14-31]()

## Standard Integration Pattern

All framework integrations follow a common pattern that makes it easy to add tracing to any LLM application:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RC as "RagaAICatalyst"
    participant Tracer as "Tracer"
    participant Framework as "LLM Framework"
    participant LLM as "LLM Provider"
    
    App->>RC: 1. Initialize RagaAICatalyst
    App->>Tracer: 2. Create Tracer with appropriate tracer_type
    App->>RC: 3. Call init_tracing(catalyst, tracer)
    
    Note over App,Framework: 4. Use the framework as usual
    
    opt Context Manager Approach
        App->>Tracer: Start context with 'with tracer:'
        App->>Framework: Use framework components
        Framework->>LLM: Make LLM calls
        LLM-->>Framework: Return responses
        Tracer->>Tracer: End context
    end
    
    Tracer->>RC: 5. Automatically upload trace data
```

### Integration Steps

1. **Initialize RagaAI Catalyst client**:
   ```python
   catalyst = RagaAICatalyst(
       access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'), 
       secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'), 
       base_url=os.getenv('RAGAAI_CATALYST_BASE_URL')
   )
   ```

2. **Create a Tracer instance with framework-specific type**:
   ```python
   tracer = Tracer(
       project_name=os.getenv('RAGAAI_PROJECT_NAME'),
       dataset_name=os.getenv('RAGAAI_DATASET_NAME'),
       tracer_type="agentic/[framework_name]",  # e.g., "agentic/langchain"
   )
   ```

3. **Initialize tracing**:
   ```python
   init_tracing(catalyst=catalyst, tracer=tracer)
   ```

4. **Use the tracer** (optional context manager approach):
   ```python
   with tracer:
       # Your framework code here
   ```

Sources:
- [examples/crewai/scifi_writer/scifi_writer.py:7-23]()
- [examples/langgraph/personal_research_assistant/research_assistant.py:16-36]()
- [examples/llamaindex_examples/legal_research_rag/legal_rag.py:14-31]()

## LangChain Integration

RagaAI Catalyst provides comprehensive integration with LangChain, capturing LLM interactions, chain executions, agent reasoning, and tool usage.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"]
        B["Tracer(tracer_type='agentic/langchain')"]
    end
    
    subgraph "LangChain Components"
        C["LLM"]
        D["Chain"]
        E["Agent"]
        F["Tool"]
        G["Retriever"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> H["LLM API Call"]
    D --> I["Chain Execution"]
    E --> J["Agent Reasoning"]
    F --> K["Tool Invocation"]
    G --> L["Document Retrieval"]
    
    H --> M["OpenAI/Anthropic/etc."]
```

### LangChain Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, init_tracing
from ragaai_catalyst.tracers import Tracer

# Initialize RagaAI Catalyst
catalyst = RagaAICatalyst(
    access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'), 
    secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'), 
    base_url=os.getenv('RAGAAI_CATALYST_BASE_URL')
)

# Initialize tracer for LangChain
tracer = Tracer(
    project_name=os.environ['RAGAAI_PROJECT_NAME'],
    dataset_name=os.environ['RAGAAI_DATASET_NAME'],
    tracer_type="agentic/langchain",
)

# Initialize tracing
init_tracing(catalyst=catalyst, tracer=tracer)

# Use the tracer as a context manager
with tracer:
    # Your LangChain code here
    main()
```

Sources:
- [examples/langchain/medical_rag/diagnosis_agent.py:14-31]()
- [examples/langchain/medical_rag/diagnosis_agent.py:151-152]()
- [tests/examples/langchain/medical_rag/diagnosis_agent.py:18-35]()

## LlamaIndex Integration

RagaAI Catalyst integrates with LlamaIndex to trace query engine operations, document retrieval, and LLM interactions.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"]
        B["Tracer(tracer_type='agentic/llamaindex')"]
    end
    
    subgraph "LlamaIndex Components"
        C["VectorStoreIndex"]
        D["RetrieverQueryEngine"]
        E["VectorIndexRetriever"]
        F["QueryEngine"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G["Document Loading"]
    C --> H["Indexing"]
    
    D --> I["Query Processing"]
    E --> J["Document Retrieval"]
    F --> K["Response Generation"]
    
    L["LLM Provider"] --> K
```

### LlamaIndex Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, init_tracing
from ragaai_catalyst.tracers import Tracer

# Initialize RagaAI Catalyst
catalyst = RagaAICatalyst(
    access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'), 
    secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'), 
    base_url=os.getenv('RAGAAI_CATALYST_BASE_URL')
)

# Initialize tracer for LlamaIndex
tracer = Tracer(
    project_name=os.getenv('RAGAAI_PROJECT_NAME'),
    dataset_name=os.getenv('RAGAAI_DATASET_NAME'),
    tracer_type="agentic/llamaindex",
)

# Initialize tracing
init_tracing(catalyst=catalyst, tracer=tracer)

# Use the tracer as a context manager
with tracer:
    main()
```

Sources:
- [examples/llamaindex_examples/legal_research_rag/legal_rag.py:14-31]()
- [examples/llamaindex_examples/legal_research_rag/legal_rag.py:97-98]()
- [tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py:19-35]()

## CrewAI Integration

RagaAI Catalyst provides integration with CrewAI for tracing multi-agent workflows, capturing agent interactions, task execution, and tool usage.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"] 
        B["Tracer(tracer_type='agentic/crewai')"]
    end
    
    subgraph "CrewAI Components"
        C["Agent"]
        D["Task"]
        E["Crew"]
        F["Process"]
        G["Tool"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> G
    
    C --> C1["Agent Execution"]
    D --> D1["Task Processing"]
    E --> E1["Crew Management"]
    G --> G1["Tool Invocation"]
    
    C --> E
    D --> E
    F --> E
    G --> C
```

### CrewAI Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, init_tracing
from ragaai_catalyst.tracers import Tracer
from crewai import Agent, Task, Crew, Process

# Initialize RagaAI Catalyst
catalyst = RagaAICatalyst(
    access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'), 
    secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'), 
    base_url=os.getenv('RAGAAI_CATALYST_BASE_URL')
)

# Initialize tracer for CrewAI
tracer = Tracer(
    project_name=os.getenv('RAGAAI_PROJECT_NAME'),
    dataset_name=os.getenv('RAGAAI_DATASET_NAME'),
    tracer_type="agentic/crewai",
)

# Initialize tracing
init_tracing(catalyst=catalyst, tracer=tracer)

# Define CrewAI components
# ...

# Run the crew
result = crew.kickoff()
```

Sources:
- [examples/crewai/scifi_writer/scifi_writer.py:7-23]()
- [examples/crewai/scifi_writer/scifi_writer.py:86-87]()
- [tests/examples/crewai/scifi_writer/scifi_writer.py:17-28]()

## LangGraph Integration

RagaAI Catalyst integrates with LangGraph to trace workflow execution, capturing node execution, state transitions, and LLM interactions.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"]
        B["Tracer(tracer_type='agentic/langgraph')"]
    end
    
    subgraph "LangGraph Components"
        C["StateGraph"]
        D["Node"]
        E["Edge"]
        F["ConditionalEdge"]
        G["State"]
    end
    
    A --> B
    B --> C
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    D --> D1["Node Execution"]
    E --> E1["State Transition"]
    F --> F1["Conditional Routing"]
    G --> G1["State Management"]
    
    H["LLM Provider"] --> D1
```

### LangGraph Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, init_tracing
from ragaai_catalyst.tracers import Tracer
from langgraph.graph import StateGraph, END

# Initialize RagaAI Catalyst
def initialize_catalyst():
    catalyst = RagaAICatalyst(
        access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'), 
        secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'), 
        base_url=os.getenv('RAGAAI_CATALYST_BASE_URL')
    )
    
    tracer = Tracer(
        project_name=os.environ['RAGAAI_PROJECT_NAME'],
        dataset_name=os.environ['RAGAAI_DATASET_NAME'],
        tracer_type="agentic/langgraph",
    )
    
    init_tracing(catalyst=catalyst, tracer=tracer)

# Define and compile the workflow
workflow = StateGraph(ResearchState)
# Add nodes, edges, etc.
app = workflow.compile()

# Run the workflow
result = app.invoke(initial_state)
```

Sources:
- [examples/langgraph/personal_research_assistant/research_assistant.py:16-36]()
- [examples/langgraph/personal_research_assistant/research_assistant.py:185-186]()
- [tests/examples/langgraph/personal_research_assistant/research_assistant.py:18-36]()

## SmoLAgents Integration

RagaAI Catalyst integrates with SmoLAgents for tracing lightweight agent-based systems.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"]
        B["Tracer(tracer_type='agentic/smolagents')"]
    end
    
    subgraph "SmoLAgents Components"
        C["CodeAgent"]
        D["tool"]
        E["LiteLLMModel"]
    end
    
    A --> B
    B --> C
    B --> D
    
    C --> C1["Agent Execution"]
    D --> D1["Tool Invocation"]
    E --> C
    
    C1 --> F["LLM API Call"]
    D1 --> G["Function Execution"]
```

### SmoLAgents Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, Tracer, init_tracing
from smolagents import CodeAgent, LiteLLMModel, tool

# Initialize RagaAI Catalyst
catalyst = RagaAICatalyst(
    access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'),
    secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'),
    base_url=os.getenv('RAGAAI_CATALYST_BASE_URL'),
)

# Initialize tracer for SmoLAgents
tracer = Tracer(
    project_name=os.getenv('RAGAAI_PROJECT_NAME'),
    dataset_name=os.getenv('RAGAAI_DATASET_NAME'),
    tracer_type="agentic/smolagents",
)

# Initialize tracing
init_tracing(catalyst=catalyst, tracer=tracer)

# Initialize agent
model = LiteLLMModel(
    model_id="openai/gpt-4o-mini",
    api_key=os.environ.get("OPENAI_API_KEY"),
)

agent = CodeAgent(
    tools=[...],
    model=model,
    add_base_tools=True
)

# Run the agent
agent.run("Your prompt here")
```

Sources:
- [examples/smolagents/most_upvoted_paper/most_upvoted_paper.py:26-40]()
- [examples/smolagents/most_upvoted_paper/most_upvoted_paper.py:150-168]()
- [tests/examples/smolagents/most_upvoted_paper/most_upvoted_paper.py:27-41]()

## Haystack Integration

RagaAI Catalyst integrates with Haystack for tracing retrieval-augmented generation pipelines.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"]
        B["Tracer(tracer_type='agentic/haystack')"]
    end
    
    subgraph "Haystack Components"
        C["Pipeline"]
        D["Component"]
        E["Tool"]
        F["ChatGenerator"]
    end
    
    A --> B
    B --> C
    
    C --> D
    D --> E
    D --> F
    
    D --> D1["Component Execution"]
    E --> E1["Tool Invocation"]
    F --> F1["LLM API Call"]
```

### Haystack Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, Tracer, init_tracing
from haystack import Pipeline

# Initialize RagaAI Catalyst
catalyst = RagaAICatalyst(
    access_key=os.getenv('RAGAAI_CATALYST_ACCESS_KEY'),
    secret_key=os.getenv('RAGAAI_CATALYST_SECRET_KEY'),
    base_url=os.getenv('RAGAAI_CATALYST_BASE_URL')
)

# Initialize tracer for Haystack
tracer = Tracer(
    project_name=os.getenv('RAGAAI_PROJECT_NAME'),
    dataset_name=os.getenv('RAGAAI_DATASET_NAME'),
    tracer_type="agentic/haystack",
)

# Initialize tracing
init_tracing(catalyst=catalyst, tracer=tracer)

# Define and run your Haystack pipeline
result = tool_agent.run({"messages": messages})
```

Sources:
- [examples/haystack/news_fetching/news_fetching.py:18-37]()
- [examples/haystack/news_fetching/news_fetching.py:94-97]()
- [tests/examples/haystack/news_fetching/news_fetching.py:18-37]()

## Custom Agent Integration

RagaAI Catalyst supports tracing custom agent implementations through its generic agentic tracing capabilities.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["init_tracing()"]
        B["Tracer(tracer_type='Agentic')"]
    end
    
    subgraph "Custom Agent Components"
        C["AgentLogic"]
        D["LLMIntegration"]
        E["ToolIntegration"]
        F["CustomFunctions"]
    end
    
    A --> B
    B --> C
    
    C --> D
    C --> E
    C --> F
    
    D --> D1["LLM API Call"]
    E --> E1["Tool Usage"]
    F --> F1["Custom Code Execution"]
```

### Custom Agent Example Implementation

```python
from ragaai_catalyst import RagaAICatalyst, init_tracing
from ragaai_catalyst.tracers import Tracer

def initialize_tracing():
    catalyst = RagaAICatalyst(
        access_key=os.getenv("RAGAAI_CATALYST_ACCESS_KEY"),
        secret_key=os.getenv("RAGAAI_CATALYST_SECRET_KEY"),
        base_url=os.getenv("RAGAAI_CATALYST_BASE_URL"),
    )

    tracer = Tracer(
        project_name=os.getenv("RAGAAI_PROJECT_NAME"),
        dataset_name=os.getenv("RAGAAI_DATASET_NAME"),
        tracer_type="Agentic",
    )

    init_tracing(catalyst=catalyst, tracer=tracer)
    return tracer

# Initialize tracing
tracer = initialize_tracing()

# Use the tracer as a context manager
with tracer:
    # Your custom agent code here
```

Sources:
- [examples/custom_agents/travel_agent/config.py:11-25]()
- [tests/examples/custom_agents/travel_agent/config.py:10-24]()
- [examples/all_llm_provider/config.py:11-25]()

## Multi-Provider Support

RagaAI Catalyst supports tracing across various LLM providers, enabling comprehensive monitoring regardless of which model provider you're using.

```mermaid
graph TD
    subgraph "RagaAICatalyst"
        A["LLM Tracing System"]
    end
    
    subgraph "LLM Providers"
        B["OpenAI"]
        C["Anthropic"]
        D["Google AI"]
        E["Azure OpenAI"]
        F["Groq"]
        G["LiteLLM"]
        H["Vertex AI"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    I["Framework Integrations"] --> A
```

### Supported Provider Configuration

The table below shows the currently supported providers and their configuration options:

| Provider | Models | Async Support |
|----------|--------|--------------|
| OpenAI | gpt-4o-mini, etc. | Yes |
| Anthropic | claude-3-opus, etc. | Yes |
| Google AI / Gemini | gemini-1.5-flash, etc. | Yes |
| Azure OpenAI | azure-gpt-4o-mini, etc. | Yes |
| Groq | llama3-8b-8192, etc. | Yes |
| LiteLLM | gpt-4o-mini, etc. | Yes |
| Vertex AI | gemini-1.5-flash, etc. | Yes |

Sources:
- [examples/all_llm_provider/run_all_llm_provider.py:12-66]()
- [tests/examples/all_llm_provider/config.py:11-25]()

For more specific details on integrating with individual frameworks, see [LangChain and LlamaIndex](#5.1) and [CrewAI and LangGraph](#5.2).

---

