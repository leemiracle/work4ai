<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 6 Multi-Agent Systems · fetched 2026-11-13 -->

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



Multi-agent systems implement collaborative AI architectures where multiple specialized agents work together to solve complex tasks. This page covers the architectural patterns, communication mechanisms, and concrete implementations of multi-agent systems in the repository.

See [Research Team with AutoGen](6.1), [Database Discovery Fleet](6.2), and [Murder Mystery Game](6.3) for detailed implementation examples.

## Core Components

Multi-agent systems consist of:

1. **Specialized Agents**: Each agent has a distinct role (e.g., planner, developer, executor, QA)
2. **Communication Protocol**: Message passing or group chat mechanisms
3. **Coordination System**: Central manager or peer-to-peer coordination
4. **State Management**: Shared context and conversation history
5. **Transition Rules**: Explicit control over which agents can interact

Sources: [README.md:98-130](), [all_agents_tutorials/research_team_autogen.ipynb:1-43]()

## Framework Implementation: AutoGen

### AutoGen Multi-Agent Pattern

AutoGen uses a group chat pattern where agents communicate through a shared conversation managed by `GroupChatManager`. Key classes:

- **`UserProxyAgent`**: Represents human interaction or automated code execution
- **`AssistantAgent`**: LLM-powered agent with specific system messages defining its role
- **`GroupChat`**: Manages conversation flow and message history
- **`GroupChatManager`**: Orchestrates speaker selection and message routing

**AutoGen Multi-Agent Architecture**

```mermaid
graph TB
    subgraph AutoGen["AutoGen Framework"]
        User["User Input"]
        GCM["GroupChatManager<br/>(orchestration)"]
        GC["GroupChat<br/>(messages list,<br/>allowed_transitions)"]
        
        subgraph Agents["Agent Fleet"]
            UP["UserProxyAgent<br/>(Admin or Executor)"]
            AA1["AssistantAgent<br/>(Planner)"]
            AA2["AssistantAgent<br/>(Developer)"]
            AA3["AssistantAgent<br/>(QA)"]
        end
    end
    
    User -->|"initiates task"| GCM
    GCM -->|"manages"| GC
    GC -->|"contains"| UP
    GC -->|"contains"| AA1
    GC -->|"contains"| AA2
    GC -->|"contains"| AA3
    
    GCM -->|"selects next speaker"| UP
    GCM -->|"selects next speaker"| AA1
    GCM -->|"selects next speaker"| AA2
    GCM -->|"selects next speaker"| AA3
    
    UP -.->|"allowed_transitions"| AA1
    AA1 -.->|"allowed_transitions"| AA2
    AA2 -.->|"allowed_transitions"| AA3
    AA3 -.->|"allowed_transitions"| UP
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

## Communication Patterns

### Group Chat Pattern (AutoGen)

The group chat pattern uses a shared conversation where `GroupChatManager` selects speakers based on context and `allowed_transitions`. All agents see all messages in the conversation history.

**Agent Initialization**

```python
# Agents defined in research_team_autogen.ipynb
user_proxy = UserProxyAgent(name="Admin", ...)
developer = AssistantAgent(name="Developer", ...)
planner = AssistantAgent(name="Planner", ...)
executor = UserProxyAgent(name="Executor", ...)
quality_assurance = AssistantAgent(name="Quality_assurance", ...)
```

**Transition Control**

```python
allowed_transitions = {
    user_proxy: [planner, quality_assurance],
    planner: [user_proxy, developer, quality_assurance],
    developer: [executor, quality_assurance, user_proxy],
    executor: [developer],
    quality_assurance: [planner, developer, executor, user_proxy],
}
```

This dictionary constrains communication flow: `executor` can only speak to `developer`, while `quality_assurance` can speak to most agents.

**AutoGen Conversation Flow**

```mermaid
sequenceDiagram
    participant Admin as UserProxyAgent<br/>(Admin)
    participant GCM as GroupChatManager
    participant Planner as AssistantAgent<br/>(Planner)
    participant Developer as AssistantAgent<br/>(Developer)
    participant Executor as UserProxyAgent<br/>(Executor)
    participant QA as AssistantAgent<br/>(QA)

    Admin->>GCM: "Build stock analysis tool"
    GCM->>Planner: Select as speaker
    Planner->>GCM: "5-step plan created"
    GCM->>Admin: Request approval
    Admin->>GCM: "Approved"
    GCM->>Developer: Select as speaker
    Developer->>GCM: "Code written"
    GCM->>Executor: Select as speaker
    Executor->>GCM: "Execution result"
    GCM->>QA: Select as speaker
    QA->>GCM: "Quality check passed"
    GCM->>Admin: Final result
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:142-254](), [all_agents_tutorials/research_team_autogen.ipynb:234-240]()

### Stateful Workflow Pattern (LangGraph)

LangGraph implements multi-agent systems through state graphs where agents are nodes and edges represent information flow. Uses `StateGraph` with typed state objects.

Sources: [README.md:182-192]()

## Agent Configuration

### Agent Roles and System Messages

Each `AssistantAgent` has a `system_message` that defines its behavior and responsibilities.

**Example: Planner Agent**
```python
# From research_team_autogen.ipynb:177-192
planner = AssistantAgent(
    name="Planner",
    system_message="""You are an AI Planner, follow these guidelines:
    1. Your plan should include 5 steps...
    2. Post project review isn't needed.
    3. Revise the plan based on feedback...
    4. The plan should include the various team members...""",
    llm_config=gpt4_config,
    description="Call this Agent if: You need to build a plan..."
)
```

**Example: Developer Agent**
```python
# From research_team_autogen.ipynb:157-175
developer = AssistantAgent(
    name="Developer",
    system_message="""You are an AI developer. You follow an approved plan...
    1. You write python/shell code to solve tasks.
    2. Wrap the code in a code block that specifies the script type.
    3. The user can't modify your code...""",
    llm_config=gpt4_config,
    description="Call this Agent if: You need to write code..."
)
```

### Code Execution Configuration

`UserProxyAgent` with code execution enabled:

```python
# From research_team_autogen.ipynb:195-210
executor = UserProxyAgent(
    name="Executor",
    system_message="Execute the code written by the developer...",
    human_input_mode="NEVER",
    code_execution_config={
        "last_n_messages": 20,
        "work_dir": "dream",
        "use_docker": True,
    }
)
```

The `code_execution_config` enables Docker-based code execution for safety.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:136-218]()

## Implementation Examples

The repository contains three primary multi-agent implementations, each demonstrating different patterns and use cases:

| Implementation | Framework | Pattern | Agents | Use Case |
|---------------|-----------|---------|--------|----------|
| Research Team | AutoGen | Group Chat | 5 (Admin, Planner, Developer, Executor, QA) | Collaborative research and code generation |
| Database Discovery | LangGraph | Supervisor | Multiple explorers + supervisor | Database schema exploration and querying |
| Murder Mystery | LangGraph | Conversational | Game engine + multiple character agents | Interactive storytelling with AI NPCs |

### Research Team with AutoGen

Five specialized agents collaborate through group chat:

**Agent Roles and Interactions**

```mermaid
graph LR
    subgraph Research_Team["research_team_autogen.ipynb"]
        Admin["UserProxyAgent<br/>name: Admin<br/>human_input: ALWAYS"]
        Planner["AssistantAgent<br/>name: Planner<br/>role: Strategy"]
        Developer["AssistantAgent<br/>name: Developer<br/>role: Coding"]
        Executor["UserProxyAgent<br/>name: Executor<br/>code_execution: Docker"]
        QA["AssistantAgent<br/>name: Quality_assurance<br/>role: Verification"]
    end
    
    Admin -->|"approves"| Planner
    Planner -->|"plans for"| Developer
    Developer -->|"sends code"| Executor
    Executor -->|"returns results"| Developer
    QA -->|"reviews"| Planner
    QA -->|"reviews"| Developer
    QA -->|"reviews"| Executor
```

**Key Implementation Details:**
- `GroupChat` with `allowed_or_disallowed_speaker_transitions` parameter
- `GroupChatManager` with `system_message` for orchestration logic
- Docker-based code execution for security
- Human-in-the-loop for plan approval (`human_input_mode="ALWAYS"`)

See [Research Team with AutoGen](6.1) for full details.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:136-254](), [README.md:416-427]()

### Database Discovery Fleet

Uses LangGraph's supervisor pattern to coordinate database exploration agents.

See [Database Discovery Fleet](6.2) for implementation details.

Sources: [README.md:462-469]()

### Murder Mystery Game

Implements autonomous LLM-powered NPCs within a procedurally generated mystery scenario using LangGraph workflows.

See [Murder Mystery Game](6.3) for implementation details.

Sources: [README.md:361-371]()

## Implementation Patterns and Best Practices

When building multi-agent systems, several key patterns emerge:

### Agent Specialization

Agents should have clearly defined roles and responsibilities. This specialization allows each agent to focus on what it does best, whether that's planning, coding, executing, or quality control.

### State Management

Multi-agent systems require robust state management to track the progress of tasks and maintain context across multiple interactions. Both AutoGen and LangGraph provide mechanisms for state management.

### Communication Control

Controlling communication paths between agents is essential for maintaining order and efficiency. This can be achieved through:
- Explicit allowed transitions (as in the AutoGen example)
- Graph-based workflows (as in LangGraph)
- Central coordination nodes

### Table: Communication Patterns Comparison

| Pattern | Advantages | Disadvantages | Example |
|---------|------------|---------------|---------|
| Centralized | Simple to implement, easier to debug | Potential bottleneck, single point of failure | Research Team (GroupChatManager) |
| Peer-to-Peer | More autonomous, potentially more scalable | More complex to coordinate, harder to debug | Multi-Agent Collaboration System |
| Group Chat | Natural communication, easy to monitor | Can become noisy with many agents | Research Team AutoGen |

Sources: [all_agents_tutorials/research_team_autogen.ipynb:233-255](), [README.md:79-130]()

## Error Handling and Recovery

Effective multi-agent systems should include mechanisms for error handling and recovery:

1. **Quality Assurance Agents**: Dedicated agents that validate the output of other agents
2. **Retry Mechanisms**: Capability to attempt tasks again if they fail
3. **Graceful Degradation**: System continues functioning even if some agents fail
4. **Human-in-the-loop**: Option for human intervention when agents cannot resolve issues

Sources: [all_agents_tutorials/research_team_autogen.ipynb:211-217](), [README.md:220-230]()

## Conclusion

Multi-agent systems represent a powerful approach to solving complex problems by leveraging specialized agents working in coordination. The GenAI_Agents repository provides multiple examples of such systems implemented using different frameworks, with various communication patterns and coordination mechanisms.

By breaking down complex tasks into subtasks for specialized agents, these systems can achieve results that would be difficult for single-agent approaches. The examples in the repository demonstrate practical applications across research, database exploration, and interactive storytelling domains.

Sources: [README.md:31-45](), [all_agents_tutorials/research_team_autogen.ipynb:7-42]()

---

