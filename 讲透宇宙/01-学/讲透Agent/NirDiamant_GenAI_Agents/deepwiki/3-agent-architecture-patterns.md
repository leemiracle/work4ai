<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 3 Agent Architecture Patterns · fetched 2026-11-13 -->

# Agent Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](all_agents_tutorials/car_buyer_agent_langgraph.ipynb)
- [all_agents_tutorials/memory-agent-tutorial.ipynb](all_agents_tutorials/memory-agent-tutorial.ipynb)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb](all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb)
- [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb](all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb)
- [images/car_buyer_agent_langgraph.png](images/car_buyer_agent_langgraph.png)
- [images/memory-enhanced-email-agent.svg](images/memory-enhanced-email-agent.svg)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the four core architectural patterns used throughout the GenAI_Agents repository for building AI agents with varying levels of complexity and capability. Each pattern represents a distinct approach to agent design, with specific code structures, framework integrations, and use cases.

For implementation details of specific frameworks, see [Agent Frameworks](#2). For simple beginner implementations, see [Simple Agent Implementations](#4). For complex task-specific agents, see [Task-Specific Agents](#5). For multi-agent coordination details, see [Multi-Agent Systems](#6).

## Pattern Overview

The repository implements four distinct architectural patterns, each optimized for different complexity levels and requirements:

| Pattern | Primary Framework | State Management | Complexity | Key Use Cases |
|---------|------------------|------------------|------------|---------------|
| Simple Agent | PydanticAI | Stateless/Message History | Low | Q&A, data analysis, basic conversations |
| State Machine | LangGraph | `TypedDict` state objects | Medium-High | Multi-step workflows, conditional logic |
| Multi-Agent | AutoGen | `GroupChat` shared context | High | Collaborative tasks, role specialization |
| Memory-Enhanced | LangChain + LangMem | Persistent memory stores | Medium-High | Personalization, learning from interactions |

**Comparison Diagram: Pattern Characteristics**

```mermaid
graph TB
    subgraph "Pattern Complexity Spectrum"
        Simple["Simple Agent<br/>Direct LLM calls<br/>Optional tools"]
        StateMachine["State Machine<br/>StateGraph workflow<br/>Conditional routing"]
        MultiAgent["Multi-Agent<br/>GroupChat coordination<br/>Speaker transitions"]
        Memory["Memory-Enhanced<br/>Memory stores<br/>Context retention"]
    end
    
    Simple --> StateMachine
    StateMachine --> MultiAgent
    StateMachine --> Memory
    
    Simple -.->|"PydanticAI<br/>Agent class"| SimpleTech["agent.run_sync()<br/>RunContext[Deps]"]
    StateMachine -.->|"LangGraph<br/>StateGraph"| StateTech["workflow.compile()<br/>MessagesState"]
    MultiAgent -.->|"AutoGen<br/>GroupChatManager"| MultiTech["GroupChat()<br/>allowed_transitions"]
    Memory -.->|"LangMem<br/>InMemoryStore"| MemTech["create_memory_tool()<br/>store.search()"]
```

Sources: [README.md:96-147](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1-1200](), [all_agents_tutorials/research_team_autogen.ipynb:1-400](), [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

## Simple Agent Pattern

### Architecture

The Simple Agent Pattern uses direct LLM invocation with optional tool calls. This pattern is implemented primarily using **PydanticAI** and involves minimal orchestration overhead.

**Simple Agent Pattern Structure**

```mermaid
graph LR
    UserInput["User Input<br/>str"] --> Agent["Agent<br/>pydantic_ai.Agent"]
    Agent --> Model["LLM<br/>openai:gpt-4o-mini"]
    Agent -.->|"optional"| Tools["@agent.tool<br/>decorated functions"]
    Tools -.-> RunContext["RunContext[Deps]<br/>dependency injection"]
    Model --> AgentRunResult["AgentRunResult<br/>result.data"]
    AgentRunResult --> Output["Response<br/>str or structured"]
    
    History["Optional:<br/>message_history<br/>list[ModelMessage]"] -.-> Agent
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:85-220]()

### Key Components

#### Agent Class
The core `pydantic_ai.Agent` class handles LLM communication and tool orchestration:

```python
from pydantic_ai import Agent

agent = Agent(
    model='openai:gpt-4o-mini',
    system_prompt='You are a helpful AI assistant.',
    deps_type=Deps  # Optional dependency injection
)
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144]()

#### Execution Methods
- `agent.run_sync(user_message, message_history=chat_history)` - Synchronous execution
- `agent.run(...)` - Asynchronous execution
- Returns `AgentRunResult[ModelMessage]` containing response and metadata

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:206-218]()

#### Tool Definition
Tools are defined using the `@agent.tool` decorator:

```python
@agent.tool
async def df_query(ctx: RunContext[Deps], query: str) -> str:
    """Tool docstring provides description to LLM"""
    return str(pd.eval(query, target=ctx.deps.df))
```

Sources: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-313]()

#### State Management
State is managed through:
1. **Message History**: `list[ModelMessage]` passed to each `run()` call
2. **Dependencies**: `RunContext[Deps]` for injecting external data/services
3. **No Persistent State**: Each invocation is independent unless history is provided

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:160-190]()

### Code Pattern Mapping

**Simple Agent Pattern: Code-to-Concept Mapping**

```mermaid
graph TB
    subgraph "User Code"
        CreateAgent["agent = Agent(model, system_prompt)"]
        DefineTools["@agent.tool decorator"]
        RunAgent["agent.run_sync(message, deps=deps)"]
        StoreHistory["store[session_id].append(result.new_messages_json())"]
    end
    
    subgraph "Framework Classes"
        AgentClass["pydantic_ai.Agent"]
        RunContextClass["pydantic_ai.RunContext[Deps]"]
        ResultClass["pydantic_ai.result.AgentRunResult"]
        MessageClass["pydantic_ai.messages.ModelMessage"]
    end
    
    subgraph "Execution Flow"
        LLMCall["LLM API call"]
        ToolExec["Tool execution if needed"]
        RetryLogic["ModelRetry on errors"]
    end
    
    CreateAgent --> AgentClass
    DefineTools --> RunContextClass
    RunAgent --> LLMCall
    LLMCall --> ToolExec
    ToolExec --> RetryLogic
    RetryLogic --> ResultClass
    ResultClass --> MessageClass
    MessageClass --> StoreHistory
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-190](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:250-337]()

### When to Use

Use the Simple Agent Pattern when:
- Task requires single LLM call or simple tool usage
- No complex state transitions needed
- Linear conversation flow is sufficient
- Type safety and validation are priorities (PydanticAI strength)
- Quick prototyping is needed

**Example Applications**: Basic Q&A ([README.md:163-168]()), data analysis queries ([README.md:170-178]()), simple conversational interfaces ([README.md:152-161]())

Sources: [README.md:150-178](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:24-72]()

## State Machine Pattern

### Architecture

The State Machine Pattern uses **LangGraph**'s `StateGraph` to orchestrate complex, multi-step workflows with conditional routing. State flows through nodes, with edges determining transitions based on state values.

**State Machine Pattern Structure**

```mermaid
graph TB
    Input["User Input"] --> StateInit["State Initialization<br/>TypedDict/MessagesState"]
    StateInit --> Node1["Node 1<br/>def function(state: State)"]
    Node1 --> StateUpdate1["State Update<br/>return dict"]
    StateUpdate1 --> ConditionalEdge["Conditional Edge<br/>def route_fn(state)"]
    ConditionalEdge -->|"condition A"| Node2A["Node 2A<br/>process()"]
    ConditionalEdge -->|"condition B"| Node2B["Node 2B<br/>alternative()"]
    Node2A --> StateUpdate2["State Update"]
    Node2B --> StateUpdate2
    StateUpdate2 --> FinalCheck{{"More steps?"}}
    FinalCheck -->|"yes"| Node3["Node 3"]
    FinalCheck -->|"no"| END["END"]
    Node3 --> StateUpdate3["State Update"]
    StateUpdate3 --> FinalCheck
    
    START["START"] --> StateInit
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:593-608]()

### Key Components

#### State Definition
State is defined using `TypedDict` or by extending `MessagesState`:

```python
from langgraph.graph import MessagesState
from typing import TypedDict

class State(MessagesState):
    """Extends MessagesState for message handling"""
    user_needs: str
    web_interfaces: List[WebsiteInterface]
    listings: List[Dict[str, str]]
    selected_listing: Dict[str, str]
    next_node: str
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:600-608]()

#### Node Functions
Nodes are Python functions that receive state and return state updates:

```python
def ask_user_needs(state: State) -> State:
    """Node function processes state and returns updates"""
    messages = state.get("messages", [])
    # Process with LLM
    response = USER_NEEDS_GPT.invoke(messages)
    # Return state updates
    return {
        "user_needs": response.user_needs,
        "next_node": response.next_step
    }
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:692-850]()

#### Graph Construction
`StateGraph` builds the workflow:

```python
from langgraph.graph import StateGraph, START, END

workflow = StateGraph(State)
workflow.add_node("ask_user_needs", ask_user_needs)
workflow.add_node("build_filters", build_filters)
workflow.add_edge(START, "ask_user_needs")
workflow.add_conditional_edges(
    "ask_user_needs",
    route_based_on_needs,
    {
        "build_filters": "build_filters",
        END: END
    }
)
graph = workflow.compile()
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:850-1000]()

#### Conditional Routing
Router functions determine next node based on state:

```python
def route_based_on_triage(state):
    if state["triage_result"] == "respond":
        return "response_agent"
    else:
        return END
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:288-292]()

### State Machine Code Mapping

**State Machine Pattern: Implementation Details**

```mermaid
graph TB
    subgraph "State Definition"
        StateClass["class State(MessagesState):<br/>user_needs: str<br/>next_node: str"]
        TypedDictBase["TypedDict base class"]
    end
    
    subgraph "Node Implementation"
        NodeFunc["def node_function(state: State):"]
        LLMCall["llm.invoke(messages)"]
        StateReturn["return {'key': 'value'}"]
    end
    
    subgraph "Graph Construction"
        CreateGraph["workflow = StateGraph(State)"]
        AddNodes["workflow.add_node('name', func)"]
        AddEdges["workflow.add_edge(START, 'node')"]
        ConditionalEdges["workflow.add_conditional_edges()"]
        CompileGraph["graph = workflow.compile()"]
    end
    
    subgraph "Execution"
        Invoke["graph.invoke({'messages': [...]})"]
        StateFlow["State flows through nodes"]
        FinalState["Returns final State"]
    end
    
    StateClass --> NodeFunc
    NodeFunc --> LLMCall
    LLMCall --> StateReturn
    StateReturn --> StateFlow
    CreateGraph --> AddNodes
    AddNodes --> AddEdges
    AddEdges --> ConditionalEdges
    ConditionalEdges --> CompileGraph
    CompileGraph --> Invoke
    Invoke --> StateFlow
    StateFlow --> FinalState
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:147-850](), [all_agents_tutorials/memory-agent-tutorial.ipynb:102-303]()

### Advanced Features

#### Structured Outputs
Use Pydantic models for LLM responses within nodes:

```python
from pydantic import BaseModel

class Router(BaseModel):
    reasoning: str
    classification: Literal["ignore", "respond", "notify"]

llm_router = llm.with_structured_output(Router)
result = llm_router.invoke(messages)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:125-131]()

#### Subgraphs
LangGraph supports nested graphs for complex workflows:

```python
from langgraph.prebuilt import create_react_agent

response_agent = create_react_agent(
    tools=tools,
    prompt=create_agent_prompt,
    store=store,
    model=llm
)
workflow.add_node("response_agent", response_agent)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:249-266]()

### When to Use

Use the State Machine Pattern when:
- Workflow requires multiple sequential steps
- Conditional logic determines execution path
- State must be passed between processing stages
- Complex decision trees are needed
- Human-in-the-loop interactions are required

**Example Applications**: Car buyer agent ([README.md:139-140]()), project manager ([README.md:113-114]()), contract analysis ([README.md:115-116]()), E2E testing ([README.md:117-118]())

Sources: [README.md:96-147](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1-1200]()

## Multi-Agent Pattern

### Architecture

The Multi-Agent Pattern uses **AutoGen**'s `GroupChat` to coordinate multiple specialized agents communicating through a shared conversation context. A `GroupChatManager` orchestrates speaker transitions based on defined rules.

**Multi-Agent Pattern Structure**

```mermaid
graph TB
    Task["User Task"] --> Manager["GroupChatManager<br/>manages speaker selection"]
    Manager --> GroupChat["GroupChat<br/>shared message context"]
    
    GroupChat --> Agent1["UserProxyAgent<br/>'Admin'<br/>human_input_mode=ALWAYS"]
    GroupChat --> Agent2["AssistantAgent<br/>'Planner'<br/>creates execution plans"]
    GroupChat --> Agent3["AssistantAgent<br/>'Developer'<br/>writes code"]
    GroupChat --> Agent4["UserProxyAgent<br/>'Executor'<br/>runs code<br/>code_execution_config"]
    GroupChat --> Agent5["AssistantAgent<br/>'Quality_assurance'<br/>validates results"]
    
    Agent1 --> Manager
    Agent2 --> Manager
    Agent3 --> Manager
    Agent4 --> Manager
    Agent5 --> Manager
    
    Manager -->|"allowed_transitions<br/>dict"| SpeakerSelection["Next Speaker Selection"]
    SpeakerSelection --> GroupChat
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

### Key Components

#### Agent Types

**AssistantAgent** - AI-powered agents with specific roles:

```python
from autogen.agentchat import AssistantAgent

developer = AssistantAgent(
    name="Developer",
    llm_config=gpt4_config,
    system_message="""You are an AI developer...""",
    description="""Call this Agent if: You need to write code."""
)
```

**UserProxyAgent** - Agents that can execute code or get human input:

```python
from autogen.agentchat import UserProxyAgent

executor = UserProxyAgent(
    name="Executor",
    system_message="Execute code written by developer",
    human_input_mode="NEVER",
    code_execution_config={
        "last_n_messages": 20,
        "work_dir": "dream",
        "use_docker": True
    }
)
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:140-218]()

#### GroupChat Configuration

```python
from autogen.agentchat import GroupChat, GroupChatManager

# Define allowed transitions between agents
allowed_transitions = {
    user_proxy: [planner, quality_assurance],
    planner: [user_proxy, developer, quality_assurance],
    developer: [executor, quality_assurance, user_proxy],
    executor: [developer],
    quality_assurance: [planner, developer, executor, user_proxy]
}

groupchat = GroupChat(
    agents=[user_proxy, developer, planner, executor, quality_assurance],
    allowed_or_disallowed_speaker_transitions=allowed_transitions,
    speaker_transitions_type="allowed",
    messages=[],
    max_round=30,
    send_introductions=True
)

manager = GroupChatManager(
    groupchat=groupchat,
    llm_config=gpt4_config,
    system_message="You are the manager of a research group"
)
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:234-254]()

#### Execution Flow

```python
user_proxy.initiate_chat(
    manager,
    message="Research and implement solution for X"
)
```

The manager handles:
1. Message routing between agents
2. Speaker selection based on `allowed_transitions`
3. Conversation history maintenance
4. Termination conditions (max rounds)

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

### Multi-Agent Code Mapping

**Multi-Agent Pattern: Agent Coordination**

```mermaid
graph TB
    subgraph "Agent Definitions"
        Admin["UserProxyAgent('Admin')<br/>human_input_mode='ALWAYS'"]
        Planner["AssistantAgent('Planner')<br/>system_message='create plans'"]
        Developer["AssistantAgent('Developer')<br/>system_message='write code'"]
        Executor["UserProxyAgent('Executor')<br/>code_execution_config"]
        QA["AssistantAgent('Quality_assurance')"]
    end
    
    subgraph "Transition Rules"
        TransDict["allowed_transitions = {<br/>user_proxy: [planner, qa],<br/>planner: [user_proxy, dev, qa],<br/>...<br/>}"]
    end
    
    subgraph "Group Coordination"
        GC["GroupChat(<br/>agents=[...],<br/>allowed_transitions=dict,<br/>speaker_transitions_type='allowed'<br/>)"]
        Manager["GroupChatManager(<br/>groupchat=gc,<br/>llm_config=config<br/>)"]
    end
    
    subgraph "Execution"
        InitChat["user_proxy.initiate_chat(<br/>manager,<br/>message='task'<br/>)"]
        SpeakerSelect["Manager selects next speaker<br/>based on transitions"]
        AgentReply["Selected agent replies"]
        Loop["Continue until max_round<br/>or termination"]
    end
    
    Admin --> GC
    Planner --> GC
    Developer --> GC
    Executor --> GC
    QA --> GC
    TransDict --> GC
    GC --> Manager
    Manager --> InitChat
    InitChat --> SpeakerSelect
    SpeakerSelect --> AgentReply
    AgentReply --> SpeakerSelect
    SpeakerSelect --> Loop
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

### Speaker Transition Control

The `allowed_transitions` dictionary strictly controls which agent can speak after another:

```python
allowed_transitions = {
    user_proxy: [planner, quality_assurance],     # Admin can trigger planner or QA
    planner: [user_proxy, developer, quality_assurance],  # Planner can request input, send to dev, or QA
    developer: [executor, quality_assurance, user_proxy], # Dev sends code to executor
    executor: [developer],                         # Executor only responds to developer
    quality_assurance: [planner, developer, executor, user_proxy]  # QA can redirect anywhere
}
```

This creates a controlled workflow preventing random agent interactions and ensuring logical task progression.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:234-240]()

### When to Use

Use the Multi-Agent Pattern when:
- Task benefits from role specialization (planning, coding, testing, QA)
- Parallel processing or different perspectives needed
- Complex tasks require division of labor
- Code execution must be isolated from planning/reasoning
- Human oversight at specific checkpoints is required

**Example Applications**: Research team ([README.md:128-129]()), database discovery ([README.md:132-133]()), collaborative content generation ([README.md:137-138]())

Sources: [README.md:96-147](), [all_agents_tutorials/research_team_autogen.ipynb:1-400]()

## Memory-Enhanced Pattern

### Architecture

The Memory-Enhanced Pattern augments agent architectures with persistent memory systems, enabling context retention across sessions and learning from interactions. Implemented using **LangMem** with **InMemoryStore** (or database-backed stores).

**Memory-Enhanced Pattern Structure**

```mermaid
graph TB
    Input["Email/Query"] --> Triage["Triage Node<br/>classifies input"]
    Triage --> MemoryRetrieval["store.search()<br/>retrieve relevant context"]
    MemoryRetrieval --> SemanticMem["Semantic Memory<br/>namespace: (app, user, 'collection')<br/>facts and contacts"]
    MemoryRetrieval --> EpisodicMem["Episodic Memory<br/>namespace: (app, user, 'examples')<br/>past interactions"]
    
    SemanticMem --> DecisionNode{{"Classification<br/>Decision"}}
    EpisodicMem --> DecisionNode
    
    DecisionNode -->|"respond"| ResponseAgent["Response Agent<br/>create_react_agent"]
    DecisionNode -->|"ignore/notify"| END["END"]
    
    ResponseAgent --> MemoryTools["Memory Tools<br/>search_memory_tool<br/>manage_memory_tool"]
    MemoryTools --> SemanticMem
    
    ResponseAgent --> ProceduralMem["Procedural Memory<br/>namespace: (app, user, 'prompts')<br/>system_prompt retrieval"]
    ProceduralMem --> PromptOptimizer["Prompt Optimizer<br/>updates prompts based on feedback"]
    
    Feedback["User Feedback"] --> PromptOptimizer
    PromptOptimizer --> ProceduralMem
    
    ResponseAgent --> Output["Response"]
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

### Memory Types

#### Semantic Memory
Stores factual knowledge and context:

```python
from langgraph.store.memory import InMemoryStore

store = InMemoryStore(index={"embed": "openai:text-embedding-3-small"})

# Namespace: (domain, user_id, memory_type)
namespace = ("email_assistant", user_id, "collection")

# Create memory tools
search_memory_tool = create_search_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
manage_memory_tool = create_manage_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:69-86](), [all_agents_tutorials/memory-agent-tutorial.ipynb:229-233]()

#### Episodic Memory
Stores past examples for few-shot learning:

```python
def triage_email(state: State, config: dict, store: InMemoryStore) -> dict:
    email = state["email_input"]
    user_id = config["configurable"]["langgraph_user_id"]
    namespace = ("email_assistant", user_id, "examples")
    
    # Retrieve relevant examples
    examples = store.search(namespace, query=str(email))
    formatted_examples = format_few_shot_examples(examples)
    
    # Use examples in prompt
    prompt = prompt_template.format(examples=formatted_examples, **email)
    result = llm_router.invoke([HumanMessage(content=prompt)])
    return {"triage_result": result.classification}
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:163-189]()

#### Procedural Memory
Stores and improves system prompts:

```python
def create_agent_prompt(state, config, store):
    user_id = config["configurable"]["langgraph_user_id"]
    
    # Get current prompt from procedural memory
    system_prompt = store.get(
        ("email_assistant", user_id, "prompts"),
        "response_prompt"
    ).value
    
    return [{"role": "system", "content": system_prompt}] + state['messages']
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:251-258]()

### Memory Integration Code Mapping

**Memory-Enhanced Pattern: Store Operations**

```mermaid
graph TB
    subgraph "Store Initialization"
        CreateStore["store = InMemoryStore(<br/>index={'embed': 'openai:text-embedding-3-small'}<br/>)"]
    end
    
    subgraph "Namespace Definition"
        NamespaceStructure["tuple: (domain, user_id, memory_type)<br/>e.g., ('email_assistant', '123', 'collection')"]
    end
    
    subgraph "Memory Operations"
        SearchOp["store.search(namespace, query=str)"]
        GetOp["store.get(namespace, key)"]
        PutOp["store.put(namespace, key, value)"]
    end
    
    subgraph "LangMem Tools"
        SearchTool["create_search_memory_tool(<br/>namespace=(...)<br/>)"]
        ManageTool["create_manage_memory_tool(<br/>namespace=(...)<br/>)"]
    end
    
    subgraph "Graph Integration"
        CompileGraph["graph = workflow.compile(store=store)"]
        NodeAccess["def node(state, config, store):<br/>store.search(...)"]
    end
    
    CreateStore --> SearchOp
    CreateStore --> GetOp
    CreateStore --> PutOp
    NamespaceStructure --> SearchOp
    NamespaceStructure --> GetOp
    SearchOp --> SearchTool
    PutOp --> ManageTool
    SearchTool --> CompileGraph
    CompileGraph --> NodeAccess
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:69-303]()

### Memory Namespace Structure

Memory is organized using three-level namespaces:

| Level | Purpose | Example Values |
|-------|---------|----------------|
| 1. Domain | Application identifier | `"email_assistant"`, `"chat_bot"` |
| 2. User ID | User/session identifier | `"{langgraph_user_id}"`, `"user_123"` |
| 3. Memory Type | Type of memory | `"collection"` (semantic), `"examples"` (episodic), `"prompts"` (procedural) |

This structure enables:
- User-specific memory isolation
- Memory type segregation
- Efficient retrieval via embeddings

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:163-189]()

### Memory Tools in Action

Memory tools are registered with LangGraph agents:

```python
@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Write and send an email."""
    return f"Email sent to {to}"

@tool
def check_calendar_availability(day: str) -> str:
    """Check calendar availability."""
    return f"Available times on {day}: 9:00 AM, 2:00 PM"

# Create memory tools
manage_memory_tool = create_manage_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
search_memory_tool = create_search_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)

tools = [write_email, check_calendar_availability, manage_memory_tool, search_memory_tool]

# Agent can now search and manage memory alongside other tools
response_agent = create_react_agent(
    tools=tools,
    prompt=create_agent_prompt,
    store=store,
    model=llm
)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:204-266]()

### When to Use

Use the Memory-Enhanced Pattern when:
- Agent needs to remember facts across sessions
- Personalization based on user history is required
- System should learn from past examples
- Behavioral patterns should improve over time
- Context from previous interactions is valuable

**Example Applications**: Email agent ([README.md:133-134]()), conversational AI with memory ([README.md:123-124]()), customer support with history ([README.md:109-110]())

Sources: [README.md:96-147](), [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

## Pattern Comparison and Selection

### Decision Matrix

**Pattern Selection Guide**

```mermaid
graph TB
    Start{{"Task<br/>Requirements"}}
    
    Start -->|"Single LLM call<br/>Simple tools"| SimpleCheck{{"Need type<br/>safety?"}}
    SimpleCheck -->|"yes"| Simple["Simple Agent Pattern<br/>PydanticAI"]
    SimpleCheck -->|"no"| SimpleLang["Simple with LangChain"]
    
    Start -->|"Multi-step workflow<br/>Conditional logic"| StateCheck{{"Need memory<br/>across sessions?"}}
    StateCheck -->|"no"| StateMachine["State Machine Pattern<br/>LangGraph"]
    StateCheck -->|"yes"| MemoryEnhanced["Memory-Enhanced Pattern<br/>LangGraph + LangMem"]
    
    Start -->|"Role specialization<br/>Parallel processing"| MultiAgent["Multi-Agent Pattern<br/>AutoGen"]
    
    Start -->|"Code execution<br/>required"| CodeCheck{{"Isolated<br/>execution?"}}
    CodeCheck -->|"yes"| MultiAgent
    CodeCheck -->|"no"| StateMachine
```

Sources: [README.md:96-147]()

### Complexity vs. Capability Trade-offs

| Pattern | Setup Complexity | Runtime Overhead | Flexibility | Debugging Difficulty |
|---------|-----------------|------------------|-------------|---------------------|
| Simple Agent | Low | Minimal | Low | Easy |
| State Machine | Medium | Medium | High | Medium |
| Multi-Agent | High | High | Very High | Hard |
| Memory-Enhanced | Medium-High | Medium-High | High | Medium-Hard |

### Framework Dependencies

**Framework Usage by Pattern**

```mermaid
graph LR
    subgraph "Core Dependencies"
        PydanticAI["pydantic-ai"]
        LangChain["langchain<br/>langchain-core"]
        LangGraph["langgraph<br/>langgraph-checkpoint"]
        AutoGen["autogen"]
        LangMem["langmem"]
    end
    
    subgraph "Patterns"
        Simple["Simple Agent"]
        State["State Machine"]
        Multi["Multi-Agent"]
        Memory["Memory-Enhanced"]
    end
    
    PydanticAI --> Simple
    LangGraph --> State
    LangChain --> State
    AutoGen --> Multi
    LangGraph --> Memory
    LangChain --> Memory
    LangMem --> Memory
```

Sources: [requirements.txt:1-89]()

### Migration Paths

Agents often evolve between patterns as requirements change:

1. **Simple → State Machine**: When linear flow becomes insufficient
   - Add `StateGraph` wrapper around simple agent
   - Convert function calls to nodes
   - Add conditional routing

2. **State Machine → Memory-Enhanced**: When personalization needed
   - Integrate `InMemoryStore`
   - Add memory tools to existing agent
   - Implement namespace structure

3. **State Machine → Multi-Agent**: When task requires specialization
   - Extract nodes into separate `AssistantAgent` instances
   - Define `allowed_transitions` based on previous edge logic
   - Wrap in `GroupChat` + `GroupChatManager`

Sources: [README.md:96-147]()

### Pattern Combination

Patterns can be combined within a single application:

- **State Machine + Memory**: Most LangGraph implementations ([all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]())
- **Multi-Agent + State Machine**: AutoGen agents can internally use LangGraph workflows
- **Simple + State Machine**: State machine nodes can invoke simple PydanticAI agents for subtasks

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:249-303]()

## Implementation Checklist

### Simple Agent Pattern
- [ ] Define `Agent` with model and system prompt
- [ ] Implement tools with `@agent.tool` decorator
- [ ] Set up dependency injection with `Deps` dataclass
- [ ] Handle message history storage
- [ ] Implement retry logic with `ModelRetry` if needed

### State Machine Pattern
- [ ] Define state class extending `TypedDict` or `MessagesState`
- [ ] Implement node functions with signature `(state: State) -> dict`
- [ ] Create `StateGraph` and add nodes
- [ ] Define edges and conditional routing
- [ ] Compile graph with `workflow.compile()`
- [ ] Test state transitions

### Multi-Agent Pattern
- [ ] Define specialized agents (`AssistantAgent`, `UserProxyAgent`)
- [ ] Configure `code_execution_config` for executor agents
- [ ] Define `allowed_transitions` dictionary
- [ ] Create `GroupChat` with transition rules
- [ ] Initialize `GroupChatManager`
- [ ] Test speaker transitions

### Memory-Enhanced Pattern
- [ ] Initialize `InMemoryStore` with embedding index
- [ ] Define namespace structure (domain, user_id, memory_type)
- [ ] Create memory tools with `create_search_memory_tool()` and `create_manage_memory_tool()`
- [ ] Integrate memory retrieval in relevant nodes
- [ ] Compile graph with `store` parameter
- [ ] Implement feedback loops for procedural memory updates

Sources: [README.md:96-147](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1-1200](), [all_agents_tutorials/research_team_autogen.ipynb:1-400](), [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

---

