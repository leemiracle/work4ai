<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 6 AI Framework Integrations · fetched 2026-11-13 -->

# AI Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document describes how to integrate Memori with AI frameworks like LangChain and Pydantic AI. Unlike direct LLM provider integrations covered in [LLM Integrations](#4), framework integrations allow Memori to capture memory across complex multi-step agent executions and workflows managed by higher-level AI frameworks.

For direct integration with LLM providers (OpenAI, Anthropic, Google, xAI), see [LLM Integrations](#4).

## Overview

Memori provides native integrations with popular AI frameworks through its adapter/driver architecture. Framework integrations intercept agent interactions at the framework level, enabling memory capture across:

- Multi-step agent chains
- Tool-calling workflows  
- Complex agent orchestration patterns
- Framework-specific abstractions

**Supported Frameworks:**
- **LangChain** - Chains and agents with support for all LangChain chat models
- **Pydantic AI** - Type-safe agents with all Pydantic AI providers

Sources: [README.md:177-180](), [docs/features/LLM.md:12-13]()

## Integration Architecture

The following diagram illustrates how AI framework integrations fit into Memori's architecture:

**Diagram: Framework Integration Points in Memori Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["User Application"]
    end
    
    subgraph "Framework Layer"
        LC["LangChain Client<br/>(ChatOpenAI, ChatBedrock, etc)"]
        PA["Pydantic AI Agent<br/>(Agent class)"]
    end
    
    subgraph "Memori Wrappers"
        LCW["mem.langchain.register()"]
        PAW["mem.pydantic_ai.register()"]
    end
    
    subgraph "Memori Core"
        CORE["Memori Class"]
        ATTR["Attribution System<br/>(entity_id, process_id, session_id)"]
        STORAGE["Storage Manager"]
    end
    
    subgraph "Underlying LLMs"
        OAI["OpenAI API"]
        ANTH["Anthropic API"]
        BED["AWS Bedrock"]
        OTHER["Other Providers"]
    end
    
    subgraph "Database"
        DB[("Database<br/>(PostgreSQL, MySQL, MongoDB, etc)")]
    end
    
    APP --> LC
    APP --> PA
    
    LC --> LCW
    PA --> PAW
    
    LCW --> CORE
    PAW --> CORE
    
    CORE --> ATTR
    CORE --> STORAGE
    STORAGE --> DB
    
    LC -.->|"Framework calls"| OAI
    LC -.->|"Framework calls"| BED
    LC -.->|"Framework calls"| OTHER
    PA -.->|"Framework calls"| OAI
    PA -.->|"Framework calls"| ANTH
    PA -.->|"Framework calls"| OTHER
```

Sources: [README.md:177-180](), [docs/features/Architecture.md:19-21](), [docs/features/LLM.md:11-13]()

## Registration Pattern

All framework integrations follow a consistent registration pattern using the Memori adapter system:

| Framework | Registration Method | Returns |
|-----------|-------------------|---------|
| LangChain | `mem.langchain.register(client)` | Registered Memori instance |
| Pydantic AI | `mem.pydantic_ai.register(agent)` | Registered Memori instance |

The registration method wraps the framework client or agent to intercept interactions and automatically persist conversations to the configured database.

Sources: [docs/features/LLM.md:84-120]()

## LangChain Integration

### Overview

LangChain integration enables Memori to capture memory across all LangChain chat models, including chains, agents, and tool-calling workflows. This works with any LangChain-compatible provider such as `ChatOpenAI`, `ChatAnthropic`, `ChatBedrock`, and others.

### Registration Example

The following pattern from the codebase demonstrates LangChain registration:

```python
# From docs/features/LLM.md:86-101
from langchain_openai import ChatOpenAI
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///langchain_demo.db")
SessionLocal = sessionmaker(bind=engine)

client = ChatOpenAI(model="gpt-4o-mini")

mem = Memori(conn=SessionLocal).langchain.register(client)
mem.attribution(entity_id="user_123", process_id="langchain_agent")

response = client.invoke("Hello")
```

Sources: [docs/features/LLM.md:86-101](), [README.md:177-180]()

### Supported LangChain Models

Memori's LangChain integration works with all LangChain chat models that implement the standard LangChain interface. Common examples include:

| Provider | LangChain Class | Usage Pattern |
|----------|----------------|---------------|
| OpenAI | `ChatOpenAI` | Direct integration via LangChain |
| Anthropic | `ChatAnthropic` | Direct integration via LangChain |
| AWS Bedrock | `ChatBedrock` | Bedrock support via LangChain |
| Google | `ChatGoogleGenerativeAI` | Google models via LangChain |
| Custom | Any `BaseChatModel` | Any LangChain-compatible model |

The integration captures conversations regardless of which underlying LLM provider the LangChain client uses.

Sources: [docs/features/LLM.md:11](), [README.md:169-180]()

### Memory Capture in Chains

When using LangChain chains, Memori captures each interaction in the chain execution. This includes:

- Input messages to the chain
- Intermediate agent steps
- Tool invocations (when using agents with tools)
- Final responses

All captured interactions are stored with the same `entity_id`, `process_id`, and `session_id` for cohesive memory tracking.

Sources: [docs/features/Architecture.md:19-21](), [docs/features/LLM.md:84-101]()

## Pydantic AI Integration

### Overview

Pydantic AI integration enables type-safe agent memory capture. Pydantic AI provides strongly-typed agents with runtime validation, and Memori seamlessly integrates to persist agent interactions.

### Registration Example

The following pattern from the codebase demonstrates Pydantic AI registration:

```python
# From docs/features/LLM.md:103-120
from memori import Memori
from pydantic_ai import Agent
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///pydantic_demo.db")
SessionLocal = sessionmaker(bind=engine)

agent = Agent("openai:gpt-4o-mini")

mem = Memori(conn=SessionLocal).pydantic_ai.register(agent)
mem.attribution(entity_id="user_123", process_id="pydantic_agent")

result = agent.run_sync("Hello")
```

Sources: [docs/features/LLM.md:103-120](), [README.md:179-180]()

### Supported Pydantic AI Providers

Pydantic AI supports multiple LLM providers through its model string format. Memori works with all of them:

| Provider | Model String Format | Example |
|----------|-------------------|---------|
| OpenAI | `openai:model-name` | `openai:gpt-4o-mini` |
| Anthropic | `anthropic:model-name` | `anthropic:claude-3-5-sonnet-20241022` |
| Google | `google:model-name` | `google:gemini-pro` |
| Others | Provider-specific format | As supported by Pydantic AI |

The integration automatically captures conversations regardless of which provider string is used.

Sources: [docs/features/LLM.md:103-120](), [README.md:179-180]()

### Type Safety and Memory

Pydantic AI agents enforce type safety on inputs and outputs. Memori preserves this type information in the stored conversations, maintaining the structured data model while adding memory capabilities.

Sources: [docs/features/LLM.md:103-120]()

## Framework Memory Lifecycle

The following diagram shows how memory flows through framework integrations:

**Diagram: Memory Lifecycle with AI Frameworks**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant FW as "Framework<br/>(LangChain/Pydantic AI)"
    participant Wrapper as "Memori Wrapper<br/>(register method)"
    participant Core as "Memori Core"
    participant Storage as "Storage Manager"
    participant DB as "Database"
    participant Aug as "Advanced Augmentation<br/>(Background)"
    
    Note over App,Aug: Step 1: Registration
    App->>Core: Memori(conn=SessionLocal)
    App->>Wrapper: mem.langchain.register(client)
    Wrapper->>Core: Register wrapper
    
    Note over App,Aug: Step 2: Attribution
    App->>Core: mem.attribution(entity_id, process_id)
    Core->>Core: Set entity_id, process_id, session_id
    
    Note over App,Aug: Step 3: Framework Execution
    App->>FW: client.invoke("Hello") or agent.run_sync()
    FW->>Wrapper: Intercepted by Memori wrapper
    Wrapper->>Storage: Store user message
    Storage->>DB: INSERT into memori_conversation_message
    Wrapper->>FW: Continue to LLM
    FW->>FW: Execute framework logic<br/>(chains, tools, etc)
    FW->>Wrapper: Return response
    Wrapper->>Storage: Store assistant response
    Storage->>DB: INSERT response
    Wrapper->>App: Return result
    
    Note over App,Aug: Step 4: Background Augmentation
    Storage-->>Aug: Trigger async processing
    Aug->>Aug: Extract facts, preferences, skills
    Aug->>DB: Store augmented memories
```

Sources: [docs/features/Architecture.md:84-148](), [docs/features/LLM.md:84-120]()

## Framework vs Direct LLM Integration

The following table compares framework integrations with direct LLM provider integrations:

| Aspect | Direct LLM Integration | Framework Integration |
|--------|----------------------|----------------------|
| **Registration** | `mem.openai.register(client)` | `mem.langchain.register(client)` |
| **Use Case** | Simple LLM calls | Complex agent workflows |
| **Capture Granularity** | Individual API calls | Framework-level interactions |
| **Tool Support** | Function calling only | Full framework tool ecosystem |
| **Chain Support** | Manual implementation | Native chain support |
| **Type Safety** | Provider-specific | Framework-specific (Pydantic AI) |
| **Attribution** | Same - entity/process/session | Same - entity/process/session |
| **Memory Types** | Same - facts/preferences/etc | Same - facts/preferences/etc |

Both integration types provide the same memory capabilities but differ in how they capture and structure interactions.

Sources: [docs/features/LLM.md:1-120](), [README.md:167-180]()

## Integration Method Reference

The following table maps code entities to their purposes:

| Code Entity | Type | Purpose |
|-------------|------|---------|
| `Memori.langchain` | Property | Access point for LangChain integration adapter |
| `Memori.pydantic_ai` | Property | Access point for Pydantic AI integration adapter |
| `.register(client)` | Method | Register framework client with Memori |
| `entity_id` | Attribution parameter | Identifies user/entity for memory |
| `process_id` | Attribution parameter | Identifies agent/process for memory |
| `session_id` | Attribution parameter | Groups related interactions |

Sources: [docs/features/LLM.md:84-120](), [README.md:73-100]()

## Complete Integration Flow

The following diagram bridges the natural language concepts to actual code entities:

**Diagram: Code Entity Flow for Framework Integration**

```mermaid
graph LR
    subgraph "Python Code"
        IMPORT["from memori import Memori<br/>from langchain_openai import ChatOpenAI"]
        ENGINE["create_engine(url)"]
        SESSION["sessionmaker(bind=engine)"]
        CLIENT["ChatOpenAI(model=...)"]
        MEMORI["Memori(conn=SessionLocal)"]
        REG["mem.langchain.register(client)"]
        ATTR["mem.attribution(entity_id, process_id)"]
        INVOKE["client.invoke(message)"]
    end
    
    subgraph "Runtime Objects"
        CONN["SessionLocal callable"]
        WRAPPER["Wrapped LangChain client"]
        CONFIG["Config object<br/>(entity_id, process_id, session_id)"]
    end
    
    subgraph "Database"
        SCHEMA["memori_conversation_message table"]
        FACTS["memori_entity_fact table"]
    end
    
    IMPORT --> ENGINE
    ENGINE --> SESSION
    SESSION --> CONN
    CLIENT --> REG
    MEMORI --> REG
    CONN --> MEMORI
    REG --> WRAPPER
    ATTR --> CONFIG
    CONFIG --> WRAPPER
    WRAPPER --> INVOKE
    INVOKE --> SCHEMA
    SCHEMA -.->|"Async"| FACTS
```

Sources: [docs/features/LLM.md:86-120](), [docs/features/Architecture.md:66-82](), [docs/getting-started/Installation.md:13-84]()

## Best Practices

When integrating AI frameworks with Memori:

1. **Register once**: Call `.register()` once at application startup, not per request
2. **Set attribution early**: Call `.attribution()` before framework invocations
3. **Reuse sessions**: Use `.set_session()` to maintain context across multi-turn conversations
4. **Database setup**: Call `mem.config.storage.build()` during deployment to create schema
5. **Framework version compatibility**: Keep framework libraries up to date for best compatibility

Sources: [README.md:102-165](), [docs/features/Architecture.md:1-158]()

---

