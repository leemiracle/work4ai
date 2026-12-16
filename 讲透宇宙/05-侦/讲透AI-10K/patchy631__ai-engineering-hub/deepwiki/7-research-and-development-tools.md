<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 7 Research and Development Tools · fetched 2026-11-19 -->

# Research and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acp-code/acp_client.py](acp-code/acp_client.py)
- [acp-code/crew_acp_server.py](acp-code/crew_acp_server.py)
- [acp-code/smolagents_acp_server.py](acp-code/smolagents_acp_server.py)

</details>



This section covers experimental tools and utility systems designed for research workflows and development within the AI Engineering Hub. These tools focus on distributed agent architectures, asynchronous research processes, and multi-framework integrations for academic and experimental purposes.

For production-ready multi-agent systems, see [Multi-Agent Systems](#4). For model evaluation tools, see [Model Comparison and Evaluation](#3).

## Architecture Overview

The research and development tools implement distributed agent architectures using the Agent Communication Protocol (ACP) framework. The system demonstrates asynchronous research workflows with separate drafting and verification phases, utilizing different agent frameworks for comparative analysis.

### System Components

| Component | Framework | Purpose | Port |
|-----------|-----------|---------|------|
| Research Drafter | CrewAI | Initial research summarization | 8000 |
| Research Verifier | smolagents | Fact-checking and enhancement | 8001 |
| Workflow Client | ACP SDK | Orchestration and coordination | - |

### Distributed Research Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        client["acp_client.py<br/>run_workflow()"]
    end
    
    subgraph "Server Layer"
        subgraph "Draft Server :8000"
            crew_server["crew_acp_server.py<br/>research_drafter()"]
            crew_agent["CrewAI Agent<br/>Research summarizer"]
            crew_task["Task<br/>Brief summary generation"]
        end
        
        subgraph "Verification Server :8001"
            smol_server["smolagents_acp_server.py<br/>research_verifier()"]
            smol_agent["CodeAgent<br/>Fact-checker"]
            search_tool["DuckDuckGoSearchTool<br/>Web search validation"]
        end
    end
    
    subgraph "Model Layer"
        qwen_model["qwen2.5:14b<br/>via Ollama"]
    end
    
    client --> crew_server
    client --> smol_server
    crew_server --> crew_agent
    crew_agent --> crew_task
    smol_server --> smol_agent
    smol_agent --> search_tool
    crew_agent --> qwen_model
    smol_agent --> qwen_model
```

**Sources:** [acp-code/acp_client.py:1-24](), [acp-code/crew_acp_server.py:1-36](), [acp-code/smolagents_acp_server.py:1-30]()

## ACP Research Workflow Implementation

### Client Orchestration

The `acp_client.py` implements the main workflow orchestration using the ACP SDK `Client` class. The workflow follows a two-stage process:

1. **Draft Generation**: Connects to the CrewAI server for initial research summary
2. **Verification Enhancement**: Connects to the smolagents server for fact-checking and enrichment

```mermaid
sequenceDiagram
    participant C as "acp_client.py<br/>run_workflow()"
    participant D as "research_drafter<br/>:8000"
    participant V as "research_verifier<br/>:8001"
    
    C->>D: run_sync("research_drafter", topic)
    D->>D: Agent.backstory + Task.description
    D->>C: Message(draft_summary)
    
    C->>V: run_sync("research_verifier", enhanced_prompt)
    V->>V: CodeAgent + DuckDuckGoSearchTool
    V->>C: Message(verified_summary)
    
    C->>C: print(final_summary)
```

**Sources:** [acp-code/acp_client.py:4-24]()

### Agent Framework Comparison

The system demonstrates different agent implementation approaches:

#### CrewAI Implementation (`research_drafter`)

```mermaid
graph LR
    subgraph "CrewAI Components"
        agent["Agent<br/>role: Research summarizer<br/>goal: Draft summary<br/>backstory: Researcher"]
        task["Task<br/>description: Write brief summary<br/>expected_output: Concise paragraph"]
        crew["Crew<br/>agents=[agent]<br/>tasks=[task]"]
        llm["LLM<br/>ollama_chat/qwen2.5:14b<br/>max_tokens=8192"]
    end
    
    agent --> task
    task --> crew
    agent --> llm
    crew --> task_output["kickoff_async()<br/>task_output"]
```

**Sources:** [acp-code/crew_acp_server.py:14-33]()

#### smolagents Implementation (`research_verifier`)

```mermaid
graph LR
    subgraph "smolagents Components"
        code_agent["CodeAgent<br/>tools=[DuckDuckGoSearchTool()]"]
        model["LiteLLMModel<br/>ollama_chat/qwen2.5:14b<br/>num_ctx=8192"]
        search_tool["DuckDuckGoSearchTool<br/>Web search capability"]
    end
    
    code_agent --> model
    code_agent --> search_tool
    code_agent --> agent_run["agent.run(prompt)<br/>response"]
```

**Sources:** [acp-code/smolagents_acp_server.py:18-27]()

### Server Configuration and Protocol

Both servers implement the ACP protocol using the `@server.agent()` decorator pattern:

| Server Component | Configuration | Function Signature |
|------------------|---------------|-------------------|
| `research_drafter` | Port 8000, CrewAI backend | `async def research_drafter(input: list[Message])` |
| `research_verifier` | Port 8001, smolagents backend | `async def research_verifier(input: list[Message])` |

The servers utilize `AsyncGenerator[RunYield, RunYieldResume]` for streaming responses and `Message` objects with `MessagePart` content for structured communication.

**Sources:** [acp-code/crew_acp_server.py:6-36](), [acp-code/smolagents_acp_server.py:9-30]()

### Model Integration

Both frameworks connect to the same Ollama instance running `qwen2.5:14b` model:

- **CrewAI**: Uses `LLM` class with `base_url="http://localhost:11434"`
- **smolagents**: Uses `LiteLLMModel` with `api_base="http://localhost:11434"`

The configuration demonstrates framework-agnostic model serving through Ollama's REST API.

**Sources:** [acp-code/crew_acp_server.py:8-12](), [acp-code/smolagents_acp_server.py:11-16]()

## Workflow Execution Pattern

The research workflow implements an asynchronous two-stage pipeline:

1. **Topic Input**: Climate change agriculture research example
2. **Draft Generation**: CrewAI agent produces initial summary
3. **Verification Enhancement**: smolagents agent searches web and enriches content
4. **Output Consolidation**: Client displays both draft and final versions

This pattern enables comparative analysis between different agent frameworks while maintaining consistent research quality through the verification stage.

**Sources:** [acp-code/acp_client.py:7-21]()

---

