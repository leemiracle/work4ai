<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 4 Simple Agent Implementations · fetched 2026-11-13 -->

# Simple Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb](all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb)
- [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb](all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb)

</details>



## Purpose and Scope

This page documents the foundational agent implementations in the repository that demonstrate core concepts with minimal complexity. These agents follow the **Simple Agent Pattern** where user input flows directly to an LLM with optional tool integration, without complex state machines or multi-agent coordination. 

The two primary implementations covered are:
- **Conversational Agent**: Maintains conversation context across multiple interactions using message history
- **Data Analysis Agent**: Queries structured data (Pandas DataFrames) using natural language with custom tool integration

For more complex workflow-based agents that use state machines, see Task-Specific Agents ([#5](#5)). For multi-agent collaborative systems, see Multi-Agent Systems ([#6](#6)). For framework-specific details on PydanticAI, see PydanticAI Architecture ([#2.2](#2.2)).

---

## Simple Agent Pattern Overview

The Simple Agent Pattern represents the most straightforward agent architecture in the repository. It consists of direct LLM invocation with optional tool calls, suitable for tasks that don't require complex state management or multi-step workflows.

### Architecture Diagram

```mermaid
graph TB
    UserInput["User Input<br/>(Natural Language)"]
    Agent["Agent Instance<br/>pydantic_ai.Agent"]
    SystemPrompt["System Prompt<br/>system_prompt parameter"]
    MessageHistory["Message History<br/>ModelMessage list"]
    Tools["Optional Tools<br/>@agent.tool decorator"]
    LLM["Language Model<br/>openai:gpt-4o-mini"]
    Response["Response<br/>AgentRunResult"]
    
    UserInput --> Agent
    SystemPrompt --> Agent
    MessageHistory --> Agent
    Agent --> LLM
    LLM --> Tools
    Tools --> LLM
    LLM --> Response
    
    style Agent fill:#f9f9f9
    style Tools fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:266-276]()

### Pattern Characteristics

| Characteristic | Description | Implementation |
|----------------|-------------|----------------|
| **Invocation Model** | Direct, synchronous or asynchronous call | `agent.run_sync()` or `agent.run()` |
| **State Management** | Stateless or simple message history | `message_history` parameter |
| **Tool Integration** | Optional, single-step tool calls | `@agent.tool` decorator |
| **Control Flow** | Linear, no conditional routing | Single LLM call with optional tool use |
| **Complexity** | Minimal, suitable for learning | ~100-200 lines of code |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:1-435]()

---

## Conversational Agent Implementation

The conversational agent demonstrates context-aware conversations by maintaining message history across multiple interactions. This implementation uses PydanticAI's `Agent` class with an in-memory message store.

### System Architecture

```mermaid
graph LR
    subgraph "User Interaction Layer"
        UserQuery["User Query<br/>session_id + message"]
    end
    
    subgraph "Agent Layer"
        AskWithHistory["ask_with_history()<br/>Line 206"]
        GetHistory["get_chat_history()<br/>Line 171"]
        StoreMessages["store_messages_in_history()<br/>Line 182"]
    end
    
    subgraph "Storage Layer"
        Store["store: dict[str, list[bytes]]<br/>Line 164"]
        Session["Session Management<br/>create_session_if_not_exists()"]
    end
    
    subgraph "PydanticAI Components"
        AgentInstance["Agent<br/>model='openai:gpt-4o-mini'<br/>Line 141"]
        RunSync["agent.run_sync()<br/>Line 213"]
        ModelMessage["ModelMessage<br/>pydantic_ai.messages"]
    end
    
    UserQuery --> AskWithHistory
    AskWithHistory --> GetHistory
    GetHistory --> Store
    Store --> Session
    GetHistory --> ModelMessage
    ModelMessage --> RunSync
    AskWithHistory --> RunSync
    RunSync --> AgentInstance
    RunSync --> StoreMessages
    StoreMessages --> Store
    
    style Store fill:#f9f9f9
    style AgentInstance fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:164-219]()

### Core Components

#### Agent Initialization

The agent is created with minimal configuration:

```
Agent(
    model='openai:gpt-4o-mini',
    system_prompt='You are a helpful AI assistant.'
)
```

Located at [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144]()

#### Message Storage Schema

The storage layer uses a simple dictionary structure:

| Component | Type | Purpose |
|-----------|------|---------|
| `store` | `dict[str, list[bytes]]` | Maps session IDs to serialized message lists |
| Session Key | `str` | Unique identifier for each conversation (e.g., `'user_123'`) |
| Message Data | `list[bytes]` | Serialized `ModelMessage` objects via `ModelMessagesTypeAdapter` |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:164]()

#### Message History Flow

```mermaid
sequenceDiagram
    participant User
    participant ask_with_history
    participant get_chat_history
    participant store
    participant Agent
    participant store_messages_in_history
    
    User->>ask_with_history: "What was my previous message?"
    ask_with_history->>get_chat_history: session_id
    get_chat_history->>store: Retrieve bytes
    store-->>get_chat_history: list[bytes]
    get_chat_history->>get_chat_history: ModelMessagesTypeAdapter.validate_json()
    get_chat_history-->>ask_with_history: list[ModelMessage]
    ask_with_history->>Agent: run_sync(message, message_history)
    Agent-->>ask_with_history: AgentRunResult
    ask_with_history->>store_messages_in_history: session_id, result
    store_messages_in_history->>store: Store new_messages_json()
    ask_with_history-->>User: Response
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:206-218]()

### Key Functions

| Function | Location | Purpose | Return Type |
|----------|----------|---------|-------------|
| `create_session_if_not_exists()` | Line 166 | Initialize session in store | `None` |
| `get_chat_history()` | Line 171 | Retrieve and deserialize messages | `list[ModelMessage]` |
| `store_messages_in_history()` | Line 182 | Serialize and store new messages | `None` |
| `ask_with_history()` | Line 206 | Main entry point for conversations | `AgentRunResult[ModelMessage]` |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:166-218]()

### Message Serialization Pattern

The implementation uses `ModelMessagesTypeAdapter` for serialization:

1. **Storage**: `run_result.new_messages_json()` converts messages to `bytes`
2. **Retrieval**: `ModelMessagesTypeAdapter.validate_json(msg_group)` deserializes from `bytes`
3. **Flattening**: `chain.from_iterable()` combines multiple message groups into a single list

Located at [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:177-180](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:190]()

---

## Data Analysis Agent Implementation

The data analysis agent enables natural language querying of Pandas DataFrames using custom tool integration and retry logic. Unlike the conversational agent, this implementation demonstrates tool creation, dependency injection, and error handling.

### System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        Question["User Question<br/>Natural Language"]
    end
    
    subgraph "Agent Layer"
        AskAgent["ask_agent()<br/>Line 330"]
        AgentInstance["Agent<br/>deps_type=Deps<br/>retries=10<br/>Line 266"]
        RunSync["agent.run_sync()<br/>Line 334"]
    end
    
    subgraph "Dependency Injection"
        Deps["@dataclass Deps<br/>df: pd.DataFrame<br/>Line 254"]
        DataFrame["DataFrame Instance<br/>Car Sales Data"]
    end
    
    subgraph "Tool Layer"
        DfQuery["@agent.tool<br/>df_query()<br/>Line 297"]
        PdEval["pd.eval(query, target=df)<br/>Line 309"]
        ModelRetry["ModelRetry Exception<br/>Line 312"]
    end
    
    subgraph "LLM Layer"
        GPT4oMini["openai:gpt-4o-mini"]
    end
    
    Question --> AskAgent
    AskAgent --> Deps
    DataFrame --> Deps
    Deps --> RunSync
    AskAgent --> RunSync
    RunSync --> AgentInstance
    AgentInstance --> GPT4oMini
    GPT4oMini --> DfQuery
    DfQuery --> PdEval
    PdEval --> ModelRetry
    ModelRetry --> GPT4oMini
    
    style Deps fill:#f9f9f9
    style DfQuery fill:#f9f9f9
    style AgentInstance fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:266-336]()

### Dependency Injection System

PydanticAI's dependency injection provides type-safe access to external resources within tools:

```python
@dataclass
class Deps:
    df: pd.DataFrame
```

Located at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:254-257]()

The `deps_type=Deps` parameter connects the dependency to the agent at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:271]()

### Custom Tool Implementation

The `df_query` tool enables DataFrame operations through natural language:

```mermaid
graph TD
    ToolCall["Tool Invocation<br/>df_query(ctx, query)"]
    ValidateQuery["Validate Query Syntax"]
    ExecuteQuery["pd.eval(query, target=ctx.deps.df)"]
    Success["Return str(result)"]
    Error["Catch Exception"]
    Retry["Raise ModelRetry<br/>with error details"]
    
    ToolCall --> ValidateQuery
    ValidateQuery --> ExecuteQuery
    ExecuteQuery --> Success
    ExecuteQuery --> Error
    Error --> Retry
    Retry --> ToolCall
    
    style ToolCall fill:#f9f9f9
    style Retry fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-313]()

#### Tool Function Signature

| Component | Value | Purpose |
|-----------|-------|---------|
| Decorator | `@agent.tool` | Registers function as agent tool |
| Function Name | `df_query` | Called by LLM when querying data |
| Context Parameter | `ctx: RunContext[Deps]` | Provides access to injected dependencies |
| Query Parameter | `query: str` | LLM-generated query string |
| Return Type | `str` | Serializable result sent back to LLM |

Located at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-298]()

### Retry Logic Pattern

The agent uses `ModelRetry` exceptions to handle invalid queries:

1. **Configuration**: `retries=10` parameter in `Agent()` initialization at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:274]()
2. **Error Detection**: Try-except block catches query execution errors at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:307-312]()
3. **Feedback Loop**: `ModelRetry(f'query: `{query}` is not a valid query. Reason: `{e}`')` provides error context
4. **Reattempt**: LLM receives error message and generates corrected query

**Example Retry Sequence** (from execution logs at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:378-382]()):

```
Running query: `cars['price'].mean()`     # Error: 'cars' not defined
Running query: `df['price'].mean()`       # Error: 'price' column not found
Running query: `df.columns`               # Check column names
Running query: `df['Price'].mean()`       # Success: Capital 'P'
```

### Query Execution Safety

The implementation uses `pd.eval()` instead of Python's `eval()` for security:

| Approach | Security | Capability | Used By |
|----------|----------|------------|---------|
| `pd.eval()` | Restricted subset of Pandas operations | Limited but safer | This implementation |
| Python REPL | Full Python execution | Complete flexibility | LangChain's `create_pandas_dataframe_agent` |

Located at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:283-288](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:309]()

---

## Key Components and Integration Patterns

### PydanticAI Core Classes

```mermaid
graph TB
    subgraph "Agent Creation"
        Agent["pydantic_ai.Agent<br/>model parameter<br/>system_prompt parameter<br/>deps_type parameter<br/>retries parameter"]
    end
    
    subgraph "Message Management"
        ModelMessage["pydantic_ai.messages.ModelMessage<br/>Represents conversation messages"]
        ModelMessagesTypeAdapter["pydantic_ai.messages.ModelMessagesTypeAdapter<br/>Serialization/deserialization"]
        AgentRunResult["pydantic_ai.agent.AgentRunResult<br/>Contains run results and new messages"]
    end
    
    subgraph "Tool System"
        ToolDecorator["@agent.tool<br/>Registers tool function"]
        RunContext["pydantic_ai.RunContext<br/>Provides dependency access"]
        ModelRetry["pydantic_ai.ModelRetry<br/>Error handling exception"]
    end
    
    Agent --> ModelMessage
    Agent --> AgentRunResult
    ToolDecorator --> RunContext
    RunContext --> ModelRetry
    AgentRunResult --> ModelMessage
    ModelMessage --> ModelMessagesTypeAdapter
    
    style Agent fill:#f9f9f9
    style RunContext fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:111-113](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:74-76]()

### Common Implementation Patterns

| Pattern | Conversational Agent | Data Analysis Agent | Purpose |
|---------|---------------------|---------------------|---------|
| **Environment Setup** | Load `OPENAI_API_KEY` | Load `OPENAI_API_KEY` | API authentication |
| **Async Handling** | `nest_asyncio.apply()` | `nest_asyncio.apply()` | Jupyter notebook compatibility |
| **Agent Model** | `openai:gpt-4o-mini` | `openai:gpt-4o-mini` | LLM provider |
| **Execution Method** | `agent.run_sync()` | `agent.run_sync()` | Synchronous execution |
| **Context Management** | Message history | Dependency injection | Stateful operations |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:137-144](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:101-104]()

### Message History vs. Dependencies

The two agents demonstrate different approaches to providing context:

```mermaid
graph LR
    subgraph "Conversational Agent Context"
        CH_Input["User Input"]
        CH_History["message_history parameter<br/>list[ModelMessage]"]
        CH_Agent["Agent.run_sync()"]
    end
    
    subgraph "Data Analysis Agent Context"
        DA_Input["User Input"]
        DA_Deps["deps parameter<br/>Deps(df=dataframe)"]
        DA_Agent["Agent.run_sync()"]
    end
    
    CH_Input --> CH_Agent
    CH_History --> CH_Agent
    
    DA_Input --> DA_Agent
    DA_Deps --> DA_Agent
    
    style CH_History fill:#f9f9f9
    style DA_Deps fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:213](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:332-334]()

---

## Comparison with LangChain Implementations

Both agents are based on equivalent LangChain tutorials, demonstrating framework differences:

| Aspect | PydanticAI Approach | LangChain Approach | Files |
|--------|---------------------|-------------------|-------|
| **Control Flow** | Vanilla Python | LangChain abstractions | Conversational: Line 6-9 |
| **Type Safety** | Pydantic validation throughout | Optional typing | Both implementations |
| **Tool Creation** | Manual `@agent.tool` decorator | Built-in `create_pandas_dataframe_agent` | Data analysis: Line 230-233 |
| **Message Storage** | Custom implementation required | Built-in `ChatMessageHistory` | Conversational: Line 160-190 |
| **Execution Safety** | `pd.eval()` with retry logic | Python REPL in sandbox | Data analysis: Line 283-288 |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:6-16](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:6-13]()

---

## Best Practices and Considerations

### When to Use Simple Agent Pattern

✅ **Appropriate Use Cases**:
- Single-turn Q&A systems
- Basic conversational interfaces
- Simple data queries
- Prototyping and learning
- Tasks without complex state requirements

❌ **Not Suitable For**:
- Multi-step workflows (use LangGraph state machines, see [#5](#5))
- Collaborative tasks (use multi-agent systems, see [#6](#6))
- Complex decision trees with conditional logic
- Long-running background processes

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:60-72](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:34-40]()

### Message History Management

For production conversational agents, consider:

| Concern | Current Implementation | Production Recommendation |
|---------|----------------------|---------------------------|
| **Storage** | In-memory dictionary | Database (PostgreSQL, Redis) |
| **Serialization** | `new_messages_json()` to `bytes` | Same approach, persistent storage |
| **Session Management** | Simple string IDs | UUID with user authentication |
| **History Limits** | No limits | Implement token/message count limits |
| **Cleanup** | Manual | TTL-based expiration |

Located at [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:160-164]()

### Tool Safety Considerations

For data analysis agents with code execution:

| Security Layer | Implementation | Location |
|----------------|----------------|----------|
| **Query Sandboxing** | `pd.eval()` vs. full Python REPL | Line 309 |
| **Error Handling** | Try-except with `ModelRetry` | Lines 307-312 |
| **Input Validation** | Implicit through `pd.eval()` syntax limits | Line 301-302 |
| **Retry Limits** | `retries=10` parameter | Line 274 |
| **Dependency Isolation** | Type-safe `RunContext[Deps]` | Line 298 |

**Sources**: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:283-313]()

### Performance Optimization

Simple agents can be optimized through:

1. **Model Selection**: `gpt-4o-mini` balances cost and capability
2. **System Prompts**: Clear, concise instructions reduce token usage
3. **Message History Pruning**: Limit context window for long conversations
4. **Retry Configuration**: Balance between success rate and latency
5. **Tool Documentation**: Well-documented tools reduce retry attempts

Example system prompt at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:268-270]()

---

## Summary

Simple agent implementations provide the foundation for understanding AI agent development:

- **Conversational Agent**: Demonstrates message history management and session handling
- **Data Analysis Agent**: Showcases custom tool creation, dependency injection, and retry logic

Both implementations use PydanticAI's type-safe architecture with `Agent`, `RunContext`, and tool decorators. The patterns established here scale to more complex agents documented in Task-Specific Agents ([#5](#5)) and Multi-Agent Systems ([#6](#6)).

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:1-435]()

---

