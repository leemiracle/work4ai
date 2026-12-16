<!-- source: DeepWiki mcp.deepwiki.com · repo Arindam200/awesome-ai-apps · page 6 Starter Templates and Framework Integration · fetched 2026-11-19 -->

# Starter Templates and Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [starter_ai_agents/agno_starter/.env.example](starter_ai_agents/agno_starter/.env.example)
- [starter_ai_agents/agno_starter/Nebius.png](starter_ai_agents/agno_starter/Nebius.png)
- [starter_ai_agents/agno_starter/README.md](starter_ai_agents/agno_starter/README.md)
- [starter_ai_agents/agno_starter/banner.png](starter_ai_agents/agno_starter/banner.png)
- [starter_ai_agents/agno_starter/main.py](starter_ai_agents/agno_starter/main.py)
- [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb](starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb)
- [starter_ai_agents/agno_starter/requirements.txt](starter_ai_agents/agno_starter/requirements.txt)
- [starter_ai_agents/crewai_starter/.env.example](starter_ai_agents/crewai_starter/.env.example)
- [starter_ai_agents/crewai_starter/README.md](starter_ai_agents/crewai_starter/README.md)
- [starter_ai_agents/crewai_starter/banner.png](starter_ai_agents/crewai_starter/banner.png)
- [starter_ai_agents/crewai_starter/main.py](starter_ai_agents/crewai_starter/main.py)

</details>



This document covers the collection of starter templates and framework integration patterns available in the awesome-ai-apps repository. These templates provide getting-started examples for different AI frameworks, demonstrating how to integrate various tools and services with Nebius AI models.

For advanced AI agent implementations, see [Advanced AI Agents](#2). For RAG applications and document processing, see [RAG Applications](#4). For simple framework-specific examples, see [Simple AI Agents and Framework Examples](#5).

## Overview and Purpose

The starter templates serve as entry points for developers looking to build AI applications using different frameworks. Each template demonstrates:

- Framework-specific integration patterns with Nebius AI
- Common tool integrations (APIs, databases, external services)
- Best practices for agent configuration and deployment
- Reusable code patterns for rapid prototyping

## Framework Integration Architecture

The following diagram illustrates how different AI frameworks integrate with Nebius AI Studio and external services:

### Framework Integration Pattern
```mermaid
graph TB
    subgraph "Nebius AI Studio"
        NBI["Nebius API"]
        QW30["Qwen/Qwen3-30B-A3B"]
        LL70["meta-llama/Meta-Llama-3.1-70B-Instruct"]
    end
    
    subgraph "Framework Layer"
        AGNO["Agno Framework"]
        CREW["CrewAI Framework"] 
        LLAMA["LlamaIndex Framework"]
        OPENAI["OpenAI Agents SDK"]
    end
    
    subgraph "Application Templates"
        AGNO_START["agno_starter/main.py"]
        CREW_START["crewai_starter/main.py"]
        LLAMA_START["llamaindex_starter"]
        OPENAI_START["openai_agents_starter"]
    end
    
    subgraph "External Tools & APIs"
        HN["HackerNewsTools"]
        CAL["CalComTools"]
        RESEND["Resend Email API"]
        BRIGHT["Bright Data API"]
    end
    
    AGNO --> AGNO_START
    CREW --> CREW_START
    LLAMA --> LLAMA_START
    OPENAI --> OPENAI_START
    
    AGNO_START --> QW30
    CREW_START --> LL70
    LLAMA_START --> LL70
    OPENAI_START --> LL70
    
    AGNO_START --> HN
    AGNO_START --> CAL
    OPENAI_START --> RESEND
    
    QW30 --> NBI
    LL70 --> NBI
```

Sources: [starter_ai_agents/agno_starter/main.py:1-73](), [starter_ai_agents/crewai_starter/main.py:1-43]()

## Framework Comparison Matrix

| Framework | Primary Use Case | Model Integration | Tool Support | Complexity Level |
|-----------|------------------|-------------------|--------------|------------------|
| Agno | Interactive agents with tools | `Nebius()` class | Extensive built-in tools | Beginner |
| CrewAI | Multi-agent collaboration | `LLM()` wrapper | Custom role-based tools | Intermediate |
| LlamaIndex | RAG and data processing | Direct API integration | Data connectors focus | Intermediate |
| OpenAI SDK | Email and communication | OpenAI-compatible API | Communication-focused | Beginner |

Sources: [starter_ai_agents/agno_starter/main.py:40-51](), [starter_ai_agents/crewai_starter/main.py:8-26]()

## Agno Framework Starter Template

The Agno starter template demonstrates building a HackerNews analysis agent with interactive capabilities.

### Code Structure and Implementation
```mermaid
graph LR
    subgraph "agno_starter/"
        MAIN["main.py"]
        README["README.md"]
        ENV[".env.example"]
        REQ["requirements.txt"]
        NB["notebook/Agno_Nebius.ipynb"]
    end
    
    subgraph "Core Components"
        AGENT["Agent()"]
        MODEL["Nebius()"]
        TOOLS["HackerNewsTools()"]
        CALTOOLS["CalComTools()"]
    end
    
    subgraph "Configuration"
        INSTRUCTIONS["INSTRUCTIONS constant"]
        DOTENV["load_dotenv()"]
        APIKEY["NEBIUS_API_KEY"]
    end
    
    MAIN --> AGENT
    MAIN --> MODEL
    MAIN --> TOOLS
    AGENT --> INSTRUCTIONS
    MODEL --> APIKEY
    ENV --> APIKEY
    NB --> CALTOOLS
```

### Key Implementation Details

The Agno starter uses the following core pattern:

**Agent Initialization**: [starter_ai_agents/agno_starter/main.py:40-51]()
```python
agent = Agent(
    name="Tech News Analyst",
    instructions=[INSTRUCTIONS],
    tools=[hackernews_tools],
    show_tool_calls=True,
    model=Nebius(
        id="Qwen/Qwen3-30B-A3B",
        api_key=os.getenv("NEBIUS_API_KEY")
    ),
    markdown=True,
)
```

**Interactive Loop**: [starter_ai_agents/agno_starter/main.py:53-73]()
The template implements a command-line interface with timestamp logging and exit handling.

**Tool Integration**: [starter_ai_agents/agno_starter/main.py:37]()
The `HackerNewsTools()` class provides built-in functionality for analyzing tech news and trends.

### Jupyter Notebook Extension

The template includes a comprehensive Jupyter notebook demonstrating Cal.com integration: [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:1-317]()

This notebook shows:
- Environment setup for Colab compatibility
- Cal.com API integration with `CalComTools`
- Scheduling agent implementation
- Booking verification workflows

Sources: [starter_ai_agents/agno_starter/main.py:1-73](), [starter_ai_agents/agno_starter/README.md:1-75](), [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:1-317]()

## CrewAI Multi-Agent System

The CrewAI starter demonstrates building collaborative multi-agent research systems.

### Agent and Task Configuration
```mermaid
graph TB
    subgraph "CrewAI Components"
        RESEARCHER["researcher: Agent"]
        TASK["research_task: Task"]
        CREW["tech_crew: Crew"]
        LLM["LLM()"]
    end
    
    subgraph "Agent Properties"
        ROLE["role: 'Senior Researcher'"]
        GOAL["goal: 'Discover groundbreaking technologies'"]
        BACKSTORY["backstory: expertise description"]
        VERBOSE["verbose: True"]
    end
    
    subgraph "Task Properties"
        DESC["description: 'Identify the next big trend in AI'"]
        OUTPUT["expected_output: '5 paragraphs on the next big AI trend'"]
        ASSIGN["agent: researcher"]
    end
    
    subgraph "Execution"
        KICKOFF["tech_crew.kickoff()"]
        PROCESS["Process.sequential"]
    end
    
    RESEARCHER --> ROLE
    RESEARCHER --> GOAL
    RESEARCHER --> BACKSTORY
    RESEARCHER --> VERBOSE
    RESEARCHER --> LLM
    
    TASK --> DESC
    TASK --> OUTPUT
    TASK --> ASSIGN
    
    CREW --> RESEARCHER
    CREW --> TASK
    CREW --> PROCESS
    CREW --> KICKOFF
```

### Implementation Pattern

**LLM Configuration**: [starter_ai_agents/crewai_starter/main.py:8-12]()
```python
default_llm=LLM(
    model="openai/meta-llama/Meta-Llama-3.1-70B-Instruct",
    base_url="https://api.studio.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
),
```

**Agent Definition**: [starter_ai_agents/crewai_starter/main.py:14-26]()
The researcher agent is configured with role-specific properties and the Nebius model.

**Task Execution**: [starter_ai_agents/crewai_starter/main.py:28-43]()
Tasks are defined with clear descriptions and expected outputs, then executed sequentially.

Sources: [starter_ai_agents/crewai_starter/main.py:1-43](), [starter_ai_agents/crewai_starter/README.md:1-83]()

## Common Integration Patterns

### Environment Configuration Pattern

All starter templates follow a consistent environment setup pattern:

| File | Purpose | Common Variables |
|------|---------|------------------|
| `.env.example` | Template for environment variables | `NEBIUS_API_KEY` |
| `requirements.txt` | Python dependencies | Framework-specific packages |
| `README.md` | Setup and usage instructions | Installation and API key setup |

### Model Integration Pattern

Each framework implements Nebius AI integration differently:

**Agno Framework**: [starter_ai_agents/agno_starter/main.py:45-47]()
```python
model=Nebius(
    id="Qwen/Qwen3-30B-A3B",
    api_key=os.getenv("NEBIUS_API_KEY")
)
```

**CrewAI Framework**: [starter_ai_agents/crewai_starter/main.py:19-23]()
```python
llm=LLM(
    model="openai/meta-llama/Meta-Llama-3.1-70B-Instruct",
    base_url="https://api.studio.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
)
```

### Tool Integration Patterns

Different frameworks provide varying levels of tool integration:

- **Agno**: Built-in tool classes like `HackerNewsTools()` and `CalComTools()`
- **CrewAI**: Role-based tool assignment through agent configuration
- **LlamaIndex**: Data connector and retrieval tool focus
- **OpenAI SDK**: Communication and workflow-specific tools

Sources: [starter_ai_agents/agno_starter/main.py:37-47](), [starter_ai_agents/crewai_starter/main.py:8-26](), [starter_ai_agents/agno_starter/requirements.txt:1-7]()

## Deployment and Usage Patterns

### Command Line Interface Pattern

Most starters implement interactive CLI interfaces:

**Input Loop**: [starter_ai_agents/agno_starter/main.py:62-70]()
```python
while True:
    user_input = input("\nYou: ").strip()
    if user_input.lower() == 'exit':
        print("Goodbye! 👋")
        break
    
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}]")
    agent.print_response(user_input)
```

### Configuration Management

All templates use consistent configuration management:
- Environment variable loading with `python-dotenv`
- API key validation and error handling
- Timezone and locale configuration for international deployment

### Error Handling Patterns

Templates implement defensive programming with:
- API key validation before agent initialization
- Try-catch blocks for external service calls
- Graceful degradation when tools are unavailable

Sources: [starter_ai_agents/agno_starter/main.py:53-73](), [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:217-227]()

---

