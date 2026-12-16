<!-- source: DeepWiki mcp.deepwiki.com · repo raga-ai-hub/RagaAI-Catalyst · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docs/agentic_tracing.md](docs/agentic_tracing.md)
- [docs/dataset_management.md](docs/dataset_management.md)
- [docs/prompt_management.md](docs/prompt_management.md)
- [docs/trace_management.md](docs/trace_management.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



RagaAI Catalyst is a comprehensive platform designed for developing, evaluating, and monitoring LLM (Large Language Model) applications. It provides developers with a suite of tools for project management, dataset handling, evaluation, tracing, prompt management, synthetic data generation, guardrails implementation, and red teaming capabilities.

For detailed information on specific components, please refer to these related wiki pages:
- [Core Tracing System](#2)
- [Agentic Tracing](#2.1)
- [LLM and Tool Tracing](#2.2)
- [Dataset and Evaluation](#3)
- [Red Teaming and Security](#4)
- [Framework Integrations](#5)

## System Architecture

The following diagram illustrates the high-level architecture of RagaAI Catalyst:

```mermaid
graph TD
    RagaAICatalyst["RagaAICatalyst"] --> Tracer["Tracing System"]
    RagaAICatalyst --> Dataset["Dataset"]
    RagaAICatalyst --> Evaluation["Evaluation"]
    RagaAICatalyst --> PromptManager["PromptManager"]
    RagaAICatalyst --> SyntheticDataGeneration["SyntheticDataGeneration"]
    RagaAICatalyst --> GuardrailsManager["GuardrailsManager"]
    RagaAICatalyst --> RedTeaming["RedTeaming"]
    
    Tracer --> AgenticTracing["AgenticTracing"]
    AgenticTracing --> LLMTracerMixin["LLMTracerMixin"]
    AgenticTracing --> ToolTracerMixin["ToolTracerMixin"]
    AgenticTracing --> AgentTracerMixin["AgentTracerMixin"]
    AgenticTracing --> CustomTracerMixin["CustomTracerMixin"]
    AgenticTracing --> TraceExporter["TraceExporter"]
```

Sources: [pyproject.toml](), [README.md]()

## Key Components

The table below summarizes the primary components of RagaAI Catalyst and their functions:

| Component | Class | Description |
|-----------|-------|-------------|
| Core | `RagaAICatalyst` | Main class for initializing the platform with credentials |
| Tracing | `Tracer` | Captures execution details of LLM applications |
| Dataset | `Dataset` | Manages datasets for evaluation and testing |
| Evaluation | `Evaluation` | Evaluates LLM performance using various metrics |
| Prompt Management | `PromptManager` | Manages and compiles prompts with variable substitution |
| Synthetic Data | `SyntheticDataGeneration` | Generates synthetic data for training and testing |
| Guardrails | `GuardrailsManager` | Implements safety measures and content filtering |
| Red Teaming | `RedTeaming` | Tests for security vulnerabilities and biases |

Sources: [README.md](), [pyproject.toml]()

## Tracing System

The tracing system is a core component that captures detailed information about LLM applications. It provides visibility into all aspects of LLM application execution:

```mermaid
graph TD
    Tracer["Tracer"] -->|"initialize"| ProjectDataset["Project & Dataset"]
    Tracer -->|"with statement"| ContextManager["Context Manager"]
    Tracer -->|"implements"| StartStop["start() & stop()"]
    
    ContextManager -->|"begins"| StartTracing["Start Tracing"]
    ContextManager -->|"ends"| StopTracing["Stop Tracing"]
    
    StartTracing -->|"initializes"| TraceObject["Trace Object"]
    StopTracing -->|"finalizes"| TraceUploading["Trace Upload"]
    
    TraceObject -->|"captures"| LLMCalls["LLM Calls"]
    TraceObject -->|"captures"| ToolUsage["Tool Usage"]
    TraceObject -->|"captures"| AgentSteps["Agent Steps"]
    TraceObject -->|"captures"| CustomEvents["Custom Events"]
    
    TraceUploading -->|"sends to"| RagaAIPlatform["RagaAI Platform"]
```

Sources: [docs/trace_management.md](), [docs/agentic_tracing.md]()

## Framework Integration

RagaAI Catalyst integrates with various LLM frameworks through its tracing system:

```mermaid
graph TB
    InitTracing["init_tracing()"] -->|"initializes"| TracerObject["Tracer Object"]
    
    TracerObject -->|"decorates"| TraceLLM["@trace_llm"]
    TracerObject -->|"decorates"| TraceTool["@trace_tool"]
    TracerObject -->|"decorates"| TraceAgent["@trace_agent"]
    TracerObject -->|"decorates"| TraceCustom["@trace_custom"]
    
    TraceLLM -->|"instruments"| LLMProviders["LLM Providers"]
    LLMProviders --> OpenAI["OpenAI"]
    LLMProviders --> Anthropic["Anthropic"]
    LLMProviders --> GoogleGenAI["GoogleGenAI"]
    LLMProviders --> LiteLLM["LiteLLM"]
    LLMProviders --> Groq["Groq"]
    
    TraceTool -->|"instruments"| Tools["Tools"]
    TraceAgent -->|"instruments"| Agents["Agents"]
    TraceCustom -->|"instruments"| CustomCode["Custom Code"]
    
    subgraph "Frameworks"
        LangChain["LangChain"]
        LlamaIndex["LlamaIndex"]
        CrewAI["CrewAI"]
        LangGraph["LangGraph"]
        SmolAgents["SmolAgents"]
        Haystack["Haystack"]
    end
    
    TraceLLM --> LangChain
    TraceLLM --> LlamaIndex
    TraceLLM --> CrewAI
    TraceTool --> LangChain
    TraceTool --> LlamaIndex
    TraceAgent --> LangChain
    TraceAgent --> CrewAI
    TraceAgent --> LangGraph
    TraceAgent --> SmolAgents
```

Sources: [README.md](), [pyproject.toml]()

## Evaluation Metrics

RagaAI Catalyst supports various evaluation metrics for assessing LLM applications:

| Metric Name | Purpose | Example Configuration |
|-------------|---------|---------------|
| Faithfulness | Evaluates factual consistency | `{"model": "gpt-4o-mini", "provider": "openai", "threshold": {"gte": 0.5}}` |
| Hallucination | Detects hallucinated content | `{"model": "gpt-4o-mini", "provider": "openai", "threshold": {"lte": 0.3}}` |
| Context Relevancy | Evaluates context relevance | `{"model": "gemini-1.5-flash", "provider": "gemini", "threshold": {"eq": 0.7}}` |

Sources: [README.md](), [docs/trace_management.md]()

## Data Flow

The following sequence diagram illustrates the typical data flow through RagaAI Catalyst:

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Catalyst as "RagaAICatalyst"
    participant Tracer as "Tracer"
    participant App as "LLM Application"
    participant LLMService as "LLM Service"
    participant Platform as "RagaAI Platform"
    
    User->>Catalyst: Initialize(access_key, secret_key)
    User->>Tracer: initialize(project_name, dataset_name)
    User->>App: Run application
    
    App->>Tracer: start() or with tracer:
    
    loop Application Execution
        App->>LLMService: Make LLM call
        LLMService-->>App: Return response
        Tracer->>Tracer: Capture LLM interaction
        
        App->>Tracer: add_context(context)
        App->>Tracer: add_metrics(name, score, reasoning)
    end
    
    App->>Tracer: stop()
    Tracer->>Platform: Upload trace data
    Platform-->>User: Visualize & analyze data
```

Sources: [README.md](), [docs/trace_management.md]()

## Installation and Dependencies

RagaAI Catalyst (version 2.1.6.4) is installed via pip and has several key dependencies:

```bash
pip install ragaai-catalyst
```

Key dependencies include:
- LLM framework libraries: `langchain-core`, `langchain`, `llama-index`
- LLM provider clients: `openai`, `groq`, `google-genai`, `litellm`
- Data handling: `pandas`, `pypdf`
- Instrumentation: Various OpenInference packages for tracing different frameworks

OpenInference instrumentation packages:
- `openinference-instrumentation-llama-index` - LlamaIndex instrumentation
- `openinference-instrumentation-langchain` - LangChain instrumentation
- `openinference-instrumentation-openai` - OpenAI API instrumentation
- `openinference-instrumentation-anthropic` - Anthropic API instrumentation
- `openinference-instrumentation-crewai` - CrewAI instrumentation
- `openinference-instrumentation-smolagents` - SmolAgents instrumentation

Sources: [pyproject.toml](), [requirements.txt]()

## Basic Setup and Configuration

To use RagaAI Catalyst, you need to configure it with credentials:

```python
from ragaai_catalyst import RagaAICatalyst

# Initialize the core RagaAI Catalyst instance
catalyst = RagaAICatalyst(
    access_key="YOUR_ACCESS_KEY",
    secret_key="YOUR_SECRET_KEY",
    base_url="BASE_URL"  # Optional
)

# Create a project
project = catalyst.create_project(
    project_name="Test-RAG-App-1",
    usecase="Chatbot"
)

# Initialize a tracer for capturing LLM application behavior
from ragaai_catalyst import Tracer
tracer = Tracer(
    project_name="Test-RAG-App-1",
    dataset_name="my_dataset",
    tracer_type="Agentic"
)
```

Sources: [README.md]()

This overview provides a technical foundation for understanding the RagaAI Catalyst platform. For more detailed information on specific components, please refer to the related wiki pages.

---

