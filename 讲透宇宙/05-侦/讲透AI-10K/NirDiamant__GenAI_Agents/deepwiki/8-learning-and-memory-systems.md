<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 8 Learning and Memory Systems · fetched 2026-11-19 -->

# Learning and Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/memory-agent-tutorial.ipynb](all_agents_tutorials/memory-agent-tutorial.ipynb)
- [images/memory-enhanced-email-agent.svg](images/memory-enhanced-email-agent.svg)

</details>



## Purpose and Scope

This document covers memory-enhanced agent architectures that enable persistent learning and context retention across interactions. The system implements three distinct memory types—semantic, episodic, and procedural—that work together to create agents that improve over time. The implementation uses LangGraph's `InMemoryStore` and the LangMem library to provide memory capabilities.

For information about basic agent patterns without memory, see [Agent Architecture Patterns](#3). For multi-agent systems, see [Multi-Agent Systems](#6).

## Memory Types Overview

Memory-enhanced agents implement three distinct memory types, each serving a specific cognitive function:

| Memory Type | Purpose | Storage Content | Retrieval Method |
|-------------|---------|-----------------|------------------|
| **Semantic Memory** | Stores facts and knowledge | Contact information, preferences, domain facts | `search_memory_tool`, `manage_memory_tool` |
| **Episodic Memory** | Remembers past interactions | Specific examples, previous classifications | Vector similarity search via `store.search()` |
| **Procedural Memory** | Learns behavioral patterns | System prompts, instructions | Direct retrieval via `store.get()` |

The memory system enables agents to:
- Learn from specific examples (episodic)
- Maintain a knowledge base (semantic)
- Improve their own instructions based on feedback (procedural)

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:11-14](), [all_agents_tutorials/memory-agent-tutorial.ipynb:694-702]()

## Memory Architecture

```mermaid
graph TB
    subgraph "Memory Storage Layer"
        InMemoryStore["InMemoryStore<br/>(langgraph.store.memory)"]
        EmbeddingIndex["Embedding Index<br/>openai:text-embedding-3-small"]
        
        InMemoryStore --> EmbeddingIndex
    end
    
    subgraph "Semantic Memory"
        SemanticNS["Namespace:<br/>('email_assistant', user_id, 'collection')"]
        ManageTool["create_manage_memory_tool"]
        SearchTool["create_search_memory_tool"]
        
        SemanticNS --> ManageTool
        SemanticNS --> SearchTool
    end
    
    subgraph "Episodic Memory"
        EpisodicNS["Namespace:<br/>('email_assistant', user_id, 'examples')"]
        StoreSearch["store.search(namespace, query)"]
        FewShot["format_few_shot_examples()"]
        
        EpisodicNS --> StoreSearch
        StoreSearch --> FewShot
    end
    
    subgraph "Procedural Memory"
        ProceduralNS["Namespace:<br/>('email_assistant', user_id, 'prompts')"]
        StoreGet["store.get(namespace, key)"]
        Optimizer["create_multi_prompt_optimizer(llm)"]
        
        ProceduralNS --> StoreGet
        Optimizer --> ProceduralNS
    end
    
    InMemoryStore --> SemanticNS
    InMemoryStore --> EpisodicNS
    InMemoryStore --> ProceduralNS
```

**Memory Storage Implementation**

The system uses `InMemoryStore` with an embedding index for vector similarity search:

```python
store = InMemoryStore(index={"embed": "openai:text-embedding-3-small"})
```

All memory types share the same underlying store but use different namespace patterns to organize data. The namespace structure follows the pattern `(app_name, user_id, memory_type)`, enabling user-specific memory isolation and type-specific retrieval.

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:86](), [all_agents_tutorials/memory-agent-tutorial.ipynb:167](), [all_agents_tutorials/memory-agent-tutorial.ipynb:230-233](), [all_agents_tutorials/memory-agent-tutorial.ipynb:256]()

## Core Memory Components

### InMemoryStore and Namespace Organization

The `InMemoryStore` class from `langgraph.store.memory` provides the foundation for all memory operations:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Store Instance** | `InMemoryStore(index={...})` | Central storage for all memory types |
| **Namespace Tuple** | `(app, user_id, type)` | Isolates memories by application, user, and type |
| **Embedding Index** | `"openai:text-embedding-3-small"` | Enables semantic similarity search |

The namespace structure enables:
- **User Isolation**: `user_id` in namespace separates memories per user
- **Type Separation**: Different memory types use different namespace suffixes
- **Application Scoping**: App name prefix enables multi-application stores

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:69](), [all_agents_tutorials/memory-agent-tutorial.ipynb:86]()

### State Management

```mermaid
graph LR
    State["State (TypedDict)"]
    EmailInput["email_input: dict"]
    Messages["messages: Annotated[list, add_messages]"]
    TriageResult["triage_result: str"]
    
    State --> EmailInput
    State --> Messages
    State --> TriageResult
    
    EmailInput --> |"author, to, subject, email_thread"| TriageNode["triage_email()"]
    Messages --> ResponseAgent["response_agent"]
    TriageResult --> Router["route_based_on_triage()"]
```

The `State` TypedDict defines the agent's working memory:

- `email_input`: Dictionary containing email metadata and content
- `messages`: Conversation history with `add_messages` reducer for proper message accumulation
- `triage_result`: Classification result from triage node ("ignore", "notify", "respond")

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:102-106]()

## Episodic Memory Implementation

Episodic memory stores specific past interactions as few-shot examples that guide future decisions. The implementation retrieves relevant examples based on semantic similarity to the current input.

```mermaid
graph TB
    CurrentEmail["Current Email Input"]
    
    subgraph "Episodic Memory Retrieval"
        SearchCall["store.search(namespace, query=str(email))"]
        Examples["Retrieved Examples<br/>(eg.value['email'], eg.value['label'])"]
        Format["format_few_shot_examples(examples)"]
        FormattedExamples["Formatted String:<br/>From: ...<br/>Subject: ...<br/>Classification: ..."]
    end
    
    subgraph "Triage Process"
        PromptTemplate["PromptTemplate.from_template(...)"]
        Prompt["Complete Prompt<br/>with examples"]
        LLMRouter["llm_router.invoke(messages)"]
        Classification["Router.classification"]
    end
    
    CurrentEmail --> SearchCall
    SearchCall --> Examples
    Examples --> Format
    Format --> FormattedExamples
    
    FormattedExamples --> PromptTemplate
    CurrentEmail --> PromptTemplate
    PromptTemplate --> Prompt
    Prompt --> LLMRouter
    LLMRouter --> Classification
```

### Retrieval and Formatting

The `triage_email` function retrieves episodic memories:

```python
namespace = ("email_assistant", user_id, "examples")
examples = store.search(namespace, query=str(email))
formatted_examples = format_few_shot_examples(examples)
```

The `format_few_shot_examples` function converts retrieved examples into a prompt-ready format that includes the email content and its classification label. Each example is truncated to 300 characters and formatted with headers.

### Storage Pattern

Examples are stored using `store.put()`:

```python
example1 = {
    "email": {
        "author": "...",
        "to": "...",
        "subject": "...",
        "email_thread": "...",
    },
    "label": "ignore",  # or "notify", "respond"
}
store.put(("email_assistant", "test_user", "examples"), "spam_example", example1)
```

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:164-189](), [all_agents_tutorials/memory-agent-tutorial.ipynb:147-156](), [all_agents_tutorials/memory-agent-tutorial.ipynb:550-561]()

## Semantic Memory Implementation

Semantic memory provides a knowledge base accessible through LangMem tools that the agent can query and update during execution.

```mermaid
graph TB
    subgraph "Memory Tools"
        ManageTool["manage_memory_tool<br/>create_manage_memory_tool()"]
        SearchTool["search_memory_tool<br/>create_search_memory_tool()"]
        Namespace["namespace = ('email_assistant',<br/>'{langgraph_user_id}',<br/>'collection')"]
        
        Namespace --> ManageTool
        Namespace --> SearchTool
    end
    
    subgraph "Agent Integration"
        ReactAgent["create_react_agent(tools=[...,<br/>manage_memory_tool,<br/>search_memory_tool])"]
        AgentPrompt["create_agent_prompt(state, config, store)"]
        LLM["llm (GPT-4o-mini)"]
        
        ManageTool --> ReactAgent
        SearchTool --> ReactAgent
        AgentPrompt --> ReactAgent
        LLM --> ReactAgent
    end
    
    subgraph "Response Generation"
        ReactAgent --> |"tool calls"| ManageTool
        ReactAgent --> |"tool calls"| SearchTool
        ManageTool --> |"stores/updates"| InMemoryStore["InMemoryStore"]
        SearchTool --> |"retrieves"| InMemoryStore
    end
```

### Tool Creation and Configuration

LangMem tools are created with templated namespaces that resolve at runtime:

```python
manage_memory_tool = create_manage_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
search_memory_tool = create_search_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
```

The `{langgraph_user_id}` placeholder is replaced with the actual user ID from the config during execution.

### ReAct Agent Integration

The response agent is created using `create_react_agent` with memory tools:

```python
response_agent = create_react_agent(
    tools=[write_email, check_calendar_availability, manage_memory_tool, search_memory_tool],
    prompt=create_agent_prompt,
    store=store,
    model=llm
)
```

The agent can invoke memory tools to:
- Store new facts: "Remember that Alice prefers morning meetings"
- Search memories: "What do I know about Alice's preferences?"
- Update existing memories: "Alice now prefers afternoon meetings"

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:229-234](), [all_agents_tutorials/memory-agent-tutorial.ipynb:261-266]()

## Procedural Memory and Prompt Optimization

Procedural memory enables the agent to learn and improve its own instructions over time. The system stores prompts in memory and updates them based on user feedback.

```mermaid
graph TB
    subgraph "Initial Setup"
        InitialTriage["initial_triage_prompt"]
        InitialResponse["initial_response_prompt"]
        
        InitialTriage --> |"store.put()"| TriageStore["('email_assistant', user_id, 'prompts')<br/>key: 'triage_prompt'"]
        InitialResponse --> |"store.put()"| ResponseStore["('email_assistant', user_id, 'prompts')<br/>key: 'response_prompt'"]
    end
    
    subgraph "Runtime Retrieval"
        TriageFunc["triage_email_with_procedural_memory()"]
        ResponseFunc["create_agent_prompt()"]
        
        TriageStore --> |"store.get()"| TriageFunc
        ResponseStore --> |"store.get()"| ResponseFunc
    end
    
    subgraph "Feedback Loop"
        UserFeedback["User Feedback"]
        OptimizeFunc["optimize_prompts(feedback, config, store)"]
        Optimizer["create_multi_prompt_optimizer(llm)"]
        Trajectories["trajectories = [(conversation, {'feedback': feedback})]"]
        ImprovedPrompts["improved_triage_prompt<br/>improved_response_prompt"]
        
        UserFeedback --> OptimizeFunc
        OptimizeFunc --> Optimizer
        OptimizeFunc --> Trajectories
        Optimizer --> |"optimizer.invoke()"| ImprovedPrompts
        ImprovedPrompts --> |"store.put()"| TriageStore
        ImprovedPrompts --> |"store.put()"| ResponseStore
    end
```

### Prompt Storage and Retrieval

Initial prompts are stored during setup:

```python
store.put(("email_assistant", "test_user", "prompts"), "triage_prompt", initial_triage_prompt)
store.put(("email_assistant", "test_user", "prompts"), "response_prompt", initial_response_prompt)
```

Functions retrieve current prompts at runtime:

```python
# In triage_email_with_procedural_memory()
current_prompt_template = store.get(
    ("email_assistant", user_id, "prompts"), 
    "triage_prompt"
).value

# In create_agent_prompt()
system_prompt = store.get(
    ("email_assistant", user_id, "prompts"), 
    "response_prompt"
).value
```

### Prompt Optimization Process

The `optimize_prompts` function implements the feedback-driven improvement loop:

**Input Processing:**
1. Retrieves current prompts from store
2. Creates sample email and conversation trajectory
3. Formats prompts as list of `{"name": ..., "prompt": ...}` dictionaries

**Optimization:**
```python
optimizer = create_multi_prompt_optimizer(llm)
trajectories = [(conversation, {"feedback": feedback})]
result = optimizer.invoke({"trajectories": trajectories, "prompts": prompts})
```

**Fallback Mechanism:**
If the optimizer API fails, the system uses manual prompt improvement by appending specific guidance to existing prompts.

**Prompt Storage:**
```python
store.put(("email_assistant", user_id, "prompts"), "triage_prompt", improved_triage_prompt)
store.put(("email_assistant", user_id, "prompts"), "response_prompt", improved_response_prompt)
```

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:361-400](), [all_agents_tutorials/memory-agent-tutorial.ipynb:408-425](), [all_agents_tutorials/memory-agent-tutorial.ipynb:435-492]()

## Complete Workflow Integration

The following diagram shows how all memory types integrate into the complete agent workflow:

```mermaid
graph TB
    Start["Email Received"]
    
    subgraph "Triage Node"
        TriageFunc["triage_email_with_procedural_memory()"]
        EpisodicRetrieval["store.search(('email_assistant', user_id, 'examples'))"]
        ProceduralRetrieval["store.get(('email_assistant', user_id, 'prompts'), 'triage_prompt')"]
        FormatExamples["format_few_shot_examples()"]
        TriagePrompt["PromptTemplate.format()"]
        LLMRouter["llm_router.invoke()"]
        
        TriageFunc --> EpisodicRetrieval
        TriageFunc --> ProceduralRetrieval
        EpisodicRetrieval --> FormatExamples
        FormatExamples --> TriagePrompt
        ProceduralRetrieval --> TriagePrompt
        TriagePrompt --> LLMRouter
    end
    
    Decision{"Classification?"}
    
    subgraph "Response Agent Node"
        ResponseAgent["create_react_agent()"]
        ResponsePrompt["create_agent_prompt()<br/>retrieves response_prompt"]
        MemoryTools["search_memory_tool<br/>manage_memory_tool"]
        OtherTools["write_email<br/>check_calendar_availability"]
        
        ResponsePrompt --> ResponseAgent
        MemoryTools --> ResponseAgent
        OtherTools --> ResponseAgent
    end
    
    End["End"]
    
    subgraph "Procedural Learning (Separate Flow)"
        Feedback["User Feedback"]
        Optimize["optimize_prompts()"]
        UpdatePrompts["store.put() for both prompts"]
        
        Feedback --> Optimize
        Optimize --> UpdatePrompts
        UpdatePrompts -.->|"updates for next run"| ProceduralRetrieval
    end
    
    Start --> TriageFunc
    LLMRouter --> Decision
    Decision -->|"respond"| ResponseAgent
    Decision -->|"ignore/notify"| End
    ResponseAgent --> End
```

### Graph Construction with Memory

The complete agent is built using `StateGraph` with memory-aware nodes:

```python
def create_email_agent(store):
    workflow = StateGraph(State)
    
    # Triage node with procedural and episodic memory
    workflow.add_node("triage", 
        lambda state, config: triage_email_with_procedural_memory(state, config, store))
    
    # Response agent with semantic memory
    response_agent = create_react_agent(
        tools=tools,
        prompt=create_agent_prompt,  # Uses procedural memory
        store=store,
        model=llm
    )
    workflow.add_node("response_agent", response_agent)
    
    # Routing
    workflow.add_edge(START, "triage")
    workflow.add_conditional_edges("triage", route_based_on_triage, {...})
    
    return workflow.compile(store=store)
```

### Configuration and Execution

The agent requires configuration with user ID for memory namespace resolution:

```python
config = {"configurable": {"langgraph_user_id": "test_user"}}
inputs = {"email_input": email_data, "messages": []}

for output in agent.stream(inputs, config=config):
    # Process output
```

The `langgraph_user_id` in config:
- Resolves templated namespaces in memory tools
- Isolates memories per user
- Enables multi-tenant memory systems

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:576-601](), [all_agents_tutorials/memory-agent-tutorial.ipynb:282-302](), [all_agents_tutorials/memory-agent-tutorial.ipynb:534]()

## Memory Lifecycle Example

The complete memory enhancement cycle:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant EpisodicMem as Episodic Memory
    participant SemanticMem as Semantic Memory
    participant ProceduralMem as Procedural Memory
    
    Note over Agent: Initial Run with Base Prompts
    User->>Agent: Email about API docs
    Agent->>ProceduralMem: get('triage_prompt')
    ProceduralMem-->>Agent: initial_triage_prompt
    Agent->>EpisodicMem: search(query=email)
    EpisodicMem-->>Agent: []  (no examples yet)
    Agent->>Agent: Classify with base prompt
    Agent->>User: Generic response
    
    Note over User,ProceduralMem: Learning Phase
    User->>Agent: Feedback: "Recognize API docs as priority"
    Agent->>EpisodicMem: put('api_doc_example', {email, label})
    Agent->>ProceduralMem: get('triage_prompt', 'response_prompt')
    Agent->>Agent: optimize_prompts(feedback)
    Agent->>ProceduralMem: put('improved_triage_prompt')
    Agent->>ProceduralMem: put('improved_response_prompt')
    
    Note over Agent: Improved Run
    User->>Agent: Similar API docs email
    Agent->>ProceduralMem: get('triage_prompt')
    ProceduralMem-->>Agent: improved_triage_prompt
    Agent->>EpisodicMem: search(query=email)
    EpisodicMem-->>Agent: [api_doc_example]
    Agent->>Agent: Classify with improved prompt + example
    Agent->>SemanticMem: search_memory_tool("API preferences")
    SemanticMem-->>Agent: Retrieved context
    Agent->>User: Specific, contextual response
```

### Before and After Optimization

The tutorial demonstrates the improvement cycle:

**Before Optimization:**
- Uses `initial_response_prompt`: "You are a helpful assistant..."
- No episodic examples available
- Generic response: "How can I assist you today?"

**After Optimization:**
- Updated prompt includes: "...acknowledge the specific documentation issue mentioned..."
- Episodic memory contains API documentation example
- Improved response: "How can I assist you today? If you have any technical documentation inquiries or urgent topics to address, feel free to let me know!"

The procedural memory improvement persists across agent instances:
```python
# First agent with initial prompts
agent = create_email_agent(store)
agent.stream(inputs, config=config)

# Optimize based on feedback
optimize_prompts(feedback, config, store)

# New agent automatically uses improved prompts
new_agent = create_email_agent(store)  
new_agent.stream(inputs, config=config)  # Uses improved prompts
```

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:648-688](), [all_agents_tutorials/memory-agent-tutorial.ipynb:657-668]()

## Key Implementation Patterns

### Memory Isolation

Each user's memories are completely isolated:
```python
namespace = ("email_assistant", config["configurable"]["langgraph_user_id"], memory_type)
```

### Type-Specific Access Patterns

| Memory Type | Write Pattern | Read Pattern | Search Capability |
|-------------|--------------|--------------|-------------------|
| **Episodic** | `store.put(namespace, key, example)` | `store.search(namespace, query)` | Vector similarity |
| **Semantic** | Via `manage_memory_tool` (LLM-driven) | Via `search_memory_tool` (LLM-driven) | Vector similarity |
| **Procedural** | `store.put(namespace, key, prompt)` | `store.get(namespace, key).value` | Direct key lookup |

### Fresh Agent Pattern

To ensure prompt updates take effect, create new agent instances:
```python
def create_email_agent(store):
    # Fresh response_agent created each time
    response_agent = create_react_agent(
        prompt=create_agent_prompt,  # Retrieves latest prompts
        store=store,
        model=llm
    )
    workflow.add_node("response_agent", response_agent)
    return workflow.compile(store=store)
```

This pattern ensures that procedural memory updates (prompt improvements) are immediately used by new agent instances.

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:576-601]()

## Conclusion

The memory-enhanced agent architecture demonstrates three complementary memory systems:

- **Episodic Memory** enables few-shot learning from specific past interactions
- **Semantic Memory** provides a queryable knowledge base accessible during execution
- **Procedural Memory** allows the agent to learn and improve its own operational instructions

Together, these memory types create agents that learn from experience, maintain context across interactions, and continuously improve their performance through feedback. The implementation uses LangGraph's `InMemoryStore` for storage, LangMem for semantic memory tools, and prompt optimization for procedural learning.

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:1-727]()

---

