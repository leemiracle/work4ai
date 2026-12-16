<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 4 Agents · fetched 2026-11-19 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)
- [configs/agents/openai-chat.yaml](configs/agents/openai-chat.yaml)

</details>



## Purpose and Scope

This document describes the Agent system in AgentBench, which serves as the interface between Large Language Models (LLMs) and the benchmark tasks. The Agent component standardizes how LLMs interact with tasks, enabling fair evaluation of different models across diverse environments.

For information about specific agent implementations such as LLM-based agents, refer to [LLM Agents](#4.1). For information about baseline agent implementations, refer to [Naive Agents](#4.2).

## Agent Hierarchy

AgentBench utilizes an inheritance-based hierarchy to manage different model types. All agents inherit from a base `AgentClient` which defines the core `inference()` method used for processing task inputs.

```mermaid
classDiagram
    class AgentClient {
        <<abstract>>
        +inference(history) AgentOutput
    }
    class HTTPAgent {
        +url: str
        +prompter: Prompter
        +inference(history) AgentOutput
    }
    class FastchatClient {
        +model_name: str
        +inference(history) AgentOutput
    }
    class ClaudeAgent {
        +api_key: str
        +inference(history) AgentOutput
    }
    class TestAgent {
        +inference(history) AgentOutput
    }

    AgentClient <|-- HTTPAgent
    AgentClient <|-- FastchatClient
    AgentClient <|-- ClaudeAgent
    AgentClient <|-- TestAgent
```

Sources: [src/client/agents/__init__.py:1-3](), [configs/agents/openai-chat.yaml:1-1]()

## Agent Types

AgentBench supports several types of agents that can be evaluated on the benchmark tasks:

| Agent Type | Description | Use Case |
|------------|-------------|----------|
| **LLM Agents** | High-performance models (OpenAI, Claude, FastChat) | Primary evaluation targets for reasoning and tool use. |
| **Naive Agents** | Simple baseline agents like `TestAgent` | Smoke-testing the framework and establishing performance floors. |

For details on LLM-based implementations, see [LLM Agents](#4.1). For baseline details, see [Naive Agents](#4.2).

Sources: [configs/agents/api_agents.yaml:1-24](), [README.md:125-126]()

## Agent Configuration System

Agents are configured using a YAML-based system that supports inheritance and parameter overwriting. The `src.utils.ConfigLoader` handles these configurations, allowing common settings (like OpenAI API headers) to be shared across multiple model versions.

### Example: Configuration Inheritance
In `configs/agents/api_agents.yaml`, models like `gpt-3.5-turbo-0613` import a base configuration and provide specific overrides.

```yaml
gpt-3.5-turbo-0613:
    import: "./openai-chat.yaml"
    parameters:
        name: "gpt-3.5-turbo-0613"
        body:
            model: "gpt-3.5-turbo-0613"
            max_tokens: 512
```

The base `openai-chat.yaml` defines the `HTTPAgent` module and shared parameters:

```yaml
module: src.client.agents.HTTPAgent
parameters:
  url: https://api.openai.com/v1/chat/completions
  prompter:
    name: role_content_dict
  return_format: "{response[choices][0][message][content]}"
```

Sources: [configs/agents/api_agents.yaml:1-7](), [configs/agents/openai-chat.yaml:1-13]()

## Interaction Flow

The interaction between agents and tasks is mediated by a `Session` object. The Task invokes the session, which in turn calls the agent's inference engine.

```mermaid
sequenceDiagram
    participant T as "Task Implementation"
    participant S as "Session Proxy"
    participant A as "AgentClient (e.g. HTTPAgent)"
    participant API as "LLM Endpoint (OpenAI/Claude)"
    
    T->>S: action(observation)
    S->>A: inference(history)
    Note over A: Prompter transforms history<br/>into API-specific format
    A->>API: HTTP POST (JSON Body)
    API-->>A: JSON Response
    A->>A: Parse return_format
    A-->>S: AgentOutput(content, status)
    S-->>T: response_string
```

Sources: [configs/agents/openai-chat.yaml:1-13](), [docs/Extension_en.md:70-84]()

## Agent Diagnostic Tools

To ensure an agent is correctly configured and reachable before starting a long-running benchmark, AgentBench provides a diagnostic utility:

```bash
python -m src.client.agent_test --config configs/agents/api_agents.yaml --agent gpt-3.5-turbo-0613
```

This utility instantiates the agent and performs a simple "Hello" test to verify the `HTTPAgent` or specific client logic.

Sources: [README.md:118-126]()

---

