<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LLMAgentPapers · page 3 Multi-Agent Systems · fetched 2026-11-19 -->

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents multi-agent systems in the context of Large Language Model (LLM) agents. It covers the organization, interaction patterns, and communication mechanisms between multiple LLM agents working together or against each other. For details on individual agent capabilities (memory, planning, etc.), see [LLM Agent Architecture](#2), while for specific applications and implementation frameworks, refer to [Applications of LLM Agents](#4) and [Frameworks and Development Tools](#5) respectively.

Multi-agent systems involve the deployment of multiple LLM agents that interact with each other to accomplish tasks, debate topics, or simulate social environments. These systems can produce more sophisticated behaviors and solutions than single agents working in isolation.

Sources: [README.md:40-44](), [README.md:572-772]()

## Taxonomy of Multi-Agent Systems

Multi-agent systems in LLM research are typically categorized based on interaction purposes and communication patterns.

### Multi-Agent System Types

```mermaid
graph TD
    MultiAgent["Multi-Agent Systems"] --> TaskOriented["Task-Oriented Communication"]
    MultiAgent --> Casual["Casual/Open Conversations"]
    
    TaskOriented --> Collaborative["Collaborative Exchanges"]
    TaskOriented --> Adversarial["Adversarial Interactions"]
    
    Collaborative --> ToolSharing["Tool-Sharing"]
    Collaborative --> JointPlanning["Joint Planning"]
    Collaborative --> TeamRoles["Team-Based Roles<br/>(e.g., MetaGPT)"]
    Collaborative --> AgentEnvironments["Multi-Agent Environments<br/>(e.g., AgentVerse)"]
    
    Adversarial --> DebateFormat["Debate Format"]
    Adversarial --> Negotiation["Negotiation Protocols"]
    Adversarial --> EvalSystems["Mutual Evaluation<br/>Systems"]
    
    Casual --> SocialSim["Social Simulations"]
    Casual --> EmergentBehavior["Emergent Behaviors<br/>(e.g., GenerativeAgents)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:40-44](), [README.md:572-577](), [README.md:712-714](), [README.md:745-747]()

## Task-Oriented Communication

Task-oriented communication involves multiple agents interacting to accomplish specific objectives. This form of interaction is further divided into collaborative and adversarial patterns.

### Collaborative Exchanges

In collaborative exchanges, multiple LLM agents work together to solve problems or complete tasks that may be difficult for a single agent to handle alone. This often involves specialization, where different agents take on different roles or contribute different expertise.

#### Key Collaborative Frameworks and Approaches

```mermaid
flowchart TD
    subgraph "Collaborative Agent Systems"
        CAMEL["CAMEL<br/>Role-based AI Society"]
        MetaGPT["MetaGPT<br/>Team Software Development"]
        AutoGen["AutoGen<br/>Multi-Agent Conversation"]
        Corex["Corex<br/>Multi-Model Collaboration"]
        RoCo["RoCo<br/>Multi-Robot Collaboration"]
        RestGPT["RestGPT<br/>API-Connected Agents"]
    end
    
    subgraph "Communication Patterns"
        RoleBased["Role Assignment"]
        Sequential["Sequential Processing"]
        Parallel["Parallel Processing"]
        Feedback["Feedback Loops"]
        Debate["Internal Debate"]
    end
    
    CAMEL --> RoleBased
    MetaGPT --> RoleBased
    MetaGPT --> Sequential
    AutoGen --> Parallel
    AutoGen --> Feedback
    Corex --> Parallel
    RoCo --> Feedback
    RestGPT --> Sequential
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Collaborative multi-agent systems typically feature:

1. **Specialization**: Agents take on specific roles or responsibilities based on their capabilities
2. **Information Sharing**: Agents exchange information to build collective knowledge
3. **Coordinated Planning**: Multiple agents work together to create action plans
4. **Tool Sharing**: Agents provide tools or capabilities to other agents in the system

Notable collaborative frameworks include:

| Framework | Description | Key Features |
|-----------|-------------|--------------|
| CAMEL | Communicative Agents for "Mind" Exploration | Role-based interactions between paired agents |
| MetaGPT | Multi-agent framework for software development | Specialized roles (PM, Developer, Tester, etc.) |
| AutoGen | Conversation-based multi-agent framework | Customizable agent roles with flexible conversation patterns |
| AgentVerse | Environment for multi-agent interactions | Supports various interaction topologies |

Sources: [README.md:577-708](), [README.md:582-641](), [README.md:663-667]()

### Adversarial Interactions

Adversarial interactions involve LLM agents with competing objectives or ones designed to challenge each other. These interactions are particularly useful for improving reasoning, fact-checking, and debate capabilities.

#### Types of Adversarial Interactions

```mermaid
graph TD
    subgraph "Adversarial Multi-Agent Systems"
        Debate["Debate Format"]
        Negotiation["Negotiation Protocols"]
        Evaluation["Mutual Evaluation"]
    end
    
    Debate --> FactualityImp["Factuality<br/>Improvement"]
    Debate --> DiverThinking["Divergent<br/>Thinking"]
    
    Negotiation --> SelfPlay["Self-Play<br/>Learning"]
    Negotiation --> GameTheory["Game-Theoretic<br/>Scenarios"]
    
    Evaluation --> ChatEval["ChatEval<br/>LLM Evaluation"]
    Evaluation --> FallacyDetect["Logical Fallacy<br/>Detection"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key adversarial approaches include:

1. **Debate Formats**: Two or more agents debate a topic, with each agent providing arguments and counter-arguments
2. **Negotiation Protocols**: Agents with different goals must reach an agreement through negotiation
3. **Mutual Evaluation**: Agents evaluate or critique each other's outputs

Notable examples include:

- **Improving Factuality**: Using multi-agent debate to identify and correct factual errors
- **Logical Fallacy Detection**: Adversarial agents detecting reasoning flaws in other agents
- **ChatEval**: Using debate between multiple agents to evaluate LLM outputs

Sources: [README.md:712-739](), [README.md:717-723](), [README.md:724-728]()

## Casual/Open Conversations

Casual and open-ended conversations represent another category of multi-agent systems where the goal is not to complete a specific task but to simulate realistic social interactions and observe emergent behaviors.

### Social Simulation with LLM Agents

```mermaid
graph TD
    subgraph "Casual Multi-Agent Systems"
        GenAgents["Generative Agents"]
        S3["S^3 Social Network<br/>Simulation System"]
        AgentSims["AgentSims<br/>Open-Source Sandbox"]
        CGMI["CGMI<br/>Multi-Agent Framework"]
    end
    
    subgraph "Emergent Phenomena"
        Memory["Memory & Reflection"]
        Personality["Personality Development"]
        SocialNorms["Social Norms"]
        Relationships["Relationship Dynamics"]
        Communities["Community Formation"]
    end
    
    GenAgents --> Memory
    GenAgents --> Personality
    S3 --> SocialNorms
    S3 --> Relationships
    AgentSims --> Communities
    CGMI --> SocialNorms
    CGMI --> Relationships
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key aspects of casual multi-agent systems:

1. **Social Simulation**: Creating environments where agents interact socially
2. **Emergent Behaviors**: Observing complex, unplanned behaviors that emerge from simple interaction rules
3. **Memory and Reflection**: Agents building memories and reflecting on past interactions
4. **Personality Development**: Emergence of distinct agent personalities through repeated interactions

Notable examples include:

- **Generative Agents**: Simulating human-like agents with memory, planning, and reflection capabilities
- **S^3 Social-network Simulation System**: Large-scale social network simulation with LLM agents
- **Training in Simulated Society**: Using simulated social interactions to improve alignment with human values

Sources: [README.md:745-772](), [README.md:746-752](), [README.md:762-767]()

## Multi-Agent System Architecture

The following diagram illustrates a typical architecture for multi-agent systems, showing the key components and their interactions:

```mermaid
graph TD
    subgraph "Multi-Agent System"
        Controller["Agent Controller/Orchestrator"]
        EnvSimulator["Environment Simulator"]
        
        Agent1["Agent 1"]
        Agent2["Agent 2"]
        Agent3["Agent 3"]
        AgentN["Agent N"]
        
        Memory["Shared Memory/Knowledge Base"]
    end
    
    subgraph "Agent Components"
        LLM["Large Language Model"]
        Planning["Planning Component"]
        ToolUse["Tool Access"]
        Memory["Memory System"]
    end
    
    Controller --> Agent1
    Controller --> Agent2
    Controller --> Agent3
    Controller --> AgentN
    
    Agent1 <--> EnvSimulator
    Agent2 <--> EnvSimulator
    Agent3 <--> EnvSimulator
    AgentN <--> EnvSimulator
    
    Agent1 <--> Memory
    Agent2 <--> Memory
    Agent3 <--> Memory
    AgentN <--> Memory
    
    Agent1 -- "Messaging" --> Agent2
    Agent2 -- "Messaging" --> Agent3
    Agent3 -- "Messaging" --> AgentN
    AgentN -- "Messaging" --> Agent1
    
    Agent1 --- LLM
    Agent1 --- Planning
    Agent1 --- ToolUse
    Agent1 --- Memory
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key architectural components include:

1. **Agent Controller/Orchestrator**: Manages the interaction flow between agents, controls turn-taking, and handles agent creation/deletion
2. **Environment Simulator**: Provides a shared context for agents to interact within
3. **Communication Channels**: Enables message passing between agents
4. **Shared Memory**: Optional component for maintaining collective knowledge
5. **Individual Agent Components**: Each agent may have its own planning, memory, and tool use capabilities

Sources: [README.md:582-594](), [README.md:632-641](), [README.md:663-672]()

## Frameworks Supporting Multi-Agent Systems

Several frameworks have been developed specifically to facilitate the creation and management of multi-agent LLM systems:

| Framework | Focus | Key Features |
|-----------|-------|--------------|
| AgentVerse | Multi-agent environments | Customizable environments, flexible agent configuration |
| CAMEL | Role-based interactions | Paired agent interactions, role specifications |
| MetaGPT | Team-based development | Software development workflow with specialized agents |
| AutoGen | Conversational agents | Multi-agent conversation framework, customizable behaviors |
| Agents | General purpose | Modular design, unified data structure |
| GPTeam | Social simulation | Multi-agent simulation with various interaction modes |

Sources: [README.md:910-913](), [README.md:918-963](), [README.md:928-930](), [README.md:933-934]()

## Research Categories in Multi-Agent Systems

Multi-agent LLM research spans several key areas:

```mermaid
mindmap
    root("Multi-Agent Research Areas")
        ("Communication Protocols")
            ("Message Passing")
            ("Structured Data Exchange")
            ("Natural Language Dialog")
        ("Coordination Mechanisms")
            ("Centralized Control")
            ("Decentralized Coordination")
            ("Hierarchical Structures")
        ("Specialization & Roles")
            ("Expert Agents")
            ("Complementary Skills")
            ("Dynamic Role Assignment")
        ("Evaluation Metrics")
            ("Task Completion")
            ("Communication Efficiency")
            ("Emergent Capabilities")
        ("Applications")
            ("Software Development")
            ("Scientific Research")
            ("Education")
            ("Social Simulation")
```

Sources: [README.md:577-708](), [README.md:712-739](), [README.md:745-772](), [README.md:922-923](), [README.md:928-934]()

## Relation to Other LLM Agent Components

Multi-agent systems interact with other key components of LLM agents:

```mermaid
graph TD
    MultiAgent["Multi-Agent Systems"] <--> Memory["Memory Systems"]
    MultiAgent <--> Planning["Planning & Reasoning"]
    MultiAgent <--> ToolUse["Tool Use & Integration"]
    MultiAgent <--> Personality["Personality"]
    
    Memory -- "Sharing context<br/>between agents" --> MultiAgent
    Planning -- "Coordinated<br/>planning" --> MultiAgent
    ToolUse -- "Tool sharing<br/>between agents" --> MultiAgent
    Personality -- "Agent specialization<br/>& role assignment" --> MultiAgent
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key relationships include:

1. **Memory Systems**: Multi-agent systems may utilize shared memory for collective information or integrate individual agent memories
2. **Planning**: Coordinated planning across multiple agents is essential for collaborative task completion
3. **Tool Use**: Shared tool access and specialization in tool use enables more complex capabilities
4. **Personality**: Different personality types enable role specialization and realistic social simulations

Sources: [README.md:94-233](), [README.md:236-454](), [README.md:466-570](), [README.md:577-772]()

## Future Directions

Based on the current research trends, several promising directions for multi-agent LLM systems include:

1. **Improved coordination protocols**: Developing more efficient ways for agents to coordinate their activities
2. **Scalable multi-agent systems**: Creating frameworks that can handle hundreds or thousands of agents
3. **Emergent intelligence**: Studying the emergence of complex behaviors from simple interaction rules
4. **Evaluation frameworks**: Better methods for evaluating multi-agent system performance
5. **Specialized agent roles**: Further development of specialized agents with complementary capabilities

Sources: [README.md:577-772](), [README.md:918-963]()

---

