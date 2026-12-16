<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LLMAgentPapers · page 2 LLM Agent Architecture · fetched 2026-11-19 -->

# LLM Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the architecture that forms Large Language Model (LLM) agents. It covers the core components that enable LLMs to function as autonomous or semi-autonomous agents, their relationships, and their roles within agent systems. For information about multi-agent systems, see [Multi-Agent Systems](#3), for specific applications, see [Applications of LLM Agents](#4), and for development frameworks, see [Frameworks and Development Tools](#5).

## Overview of LLM Agent Architecture

An LLM agent is a system that leverages large language models to perceive, reason, plan, and act in various environments. The architecture of an LLM agent typically consists of four core components: personality, memory, planning, and tool use. These components interact with each other and with the external environment to create a functional agent.

```mermaid
flowchart TD
    LLM[["Large Language Model"]]
    subgraph "Agent Architecture"
        Personality["Personality\nProvides character, preferences,\nand social capabilities"]
        Memory["Memory\nStores and recalls information\nfor contextual awareness"]
        Planning["Planning\nFormulates goals and plans\nactions to achieve them"]
        ToolUse["Tool Use\nInteracts with external systems\nand environment"]
    end
    Environment["External Environment"]
    
    LLM <--> Personality
    LLM <--> Memory
    LLM <--> Planning
    LLM <--> ToolUse
    
    Personality <--> Planning
    Memory <--> Planning
    Planning <--> ToolUse
    ToolUse <--> Environment
```

Sources: [README.md:33-570]()

## Core Components

The architecture of an LLM agent consists of four primary components that work together to create a functional agent system:

### 1. Personality Component

The personality component defines the agent's characteristics, behavior patterns, social capabilities, and interaction style. It shapes how the agent presents itself and engages with users or other agents.

```mermaid
flowchart LR
    subgraph "Personality Component"
        ToM["Theory of Mind\nUnderstanding others' beliefs"]
        MBTI["Personality Types\nConsistent character traits"]
        RolePlaying["Role Playing\nAdopting specific personas"]
        Social["Social Intelligence\nInteraction capabilities"]
    end
    
    Personality[("Personality")] --- ToM
    Personality --- MBTI
    Personality --- RolePlaying
    Personality --- Social
    
    ToM --> papers1["Theory of Mind Papers\n(e.g., Kosinski 2023)"]
    MBTI --> papers2["Personality Typing Papers\n(e.g., Pan & Zeng 2023)"]
    RolePlaying --> papers3["Role-Play Papers\n(e.g., Shanahan et al. 2023)"]
    Social --> papers4["Social Intelligence Papers\n(e.g., Xie et al. 2024)"]
```

Sources: [README.md:96-140]()

Key aspects of the personality component include:

- **Theory of Mind**: The ability to understand and model others' mental states, beliefs, and intentions
- **Personality Types**: Implementation of consistent character traits and behavioral patterns (e.g., MBTI-style classifications)
- **Role Playing**: Capabilities for adopting specific personas with consistent behaviors
- **Social Intelligence**: Skills for appropriate social interactions and relationships

Research in this area focuses on making agents behave more naturally in social contexts, demonstrate consistent characteristics, and understand social norms and expectations.

### 2. Memory Component

The memory component enables an agent to store, organize, and retrieve information across interactions. It provides temporal awareness and context that extends beyond the immediate input.

```mermaid
flowchart TD
    subgraph "Memory Component"
        STM["Short-Term Memory\nImmediate context handling"]
        LTM["Long-Term Memory\nPersistent knowledge storage"]
        EM["Episodic Memory\nPast experiences & interactions"]
        RM["Retrieval Mechanisms\nContext-aware information access"]
    end
    
    Memory[("Memory")] --- STM
    Memory --- LTM
    Memory --- EM
    Memory --- RM
    
    STM --> techniques1["Context Window Management\n(e.g., RecurrentGPT)"]
    LTM --> techniques2["External Storage Systems\n(e.g., MemoryBank, ChatDB)"]
    EM --> techniques3["Experience Logging\n(e.g., JARVIS-1)"]
    RM --> techniques4["Search & Relevance\n(e.g., RAG techniques)"]
```

Sources: [README.md:143-231]()

Key aspects of the memory component include:

- **Short-Term Memory**: Management of immediate context and recent interactions
- **Long-Term Memory**: Storage of persistent information over extended periods
- **Episodic Memory**: Recording and recalling specific experiences and interactions
- **Retrieval Mechanisms**: Techniques for efficiently accessing relevant information based on context

Notable approaches include context window management (e.g., RecurrentGPT), external storage systems (e.g., MemoryBank, RET-LLM), and retrieval-augmented generation techniques that allow agents to access and incorporate relevant information from large knowledge bases.

### 3. Planning Component

The planning component enables agents to formulate goals, reason about steps to achieve them, and strategize their actions. It represents the agent's decision-making capabilities.

```mermaid
flowchart TD
    subgraph "Planning Component"
        GoalSetting["Goal Setting\nDefining objectives"]
        Reasoning["Reasoning\nThought processes"]
        ActionPlanning["Action Planning\nSequencing steps"]
        SelfReflection["Self-Reflection\nEvaluating outcomes"]
    end
    
    Planning[("Planning")] --- GoalSetting
    Planning --- Reasoning
    Planning --- ActionPlanning
    Planning --- SelfReflection
    
    GoalSetting --> techniques1["Objective Formation\n(e.g., DEPS)"]
    Reasoning --> techniques2["Chain-of-Thought, Tree-of-Thoughts"]
    ActionPlanning --> techniques3["ReAct, Reflexion"]
    SelfReflection --> techniques4["Self-Critique, Self-Refine"]
```

Sources: [README.md:236-463]()

Key planning approaches include:

- **Goal Setting**: Methods for defining and prioritizing objectives
- **Reasoning Techniques**: Chain-of-Thought, Tree-of-Thoughts, and other structured thinking methods
- **Action Planning**: Frameworks like ReAct (Reasoning+Acting) and Reflexion that combine reasoning with action steps
- **Self-Reflection**: Capabilities to evaluate outcomes, identify errors, and improve future performance

Notable planning frameworks include ReAct (combining reasoning and acting), Tree of Thoughts (exploring multiple reasoning paths), Reflexion (learning from verbal reinforcement), and various self-improvement techniques like Self-Refine and SelfCheck.

### 4. Tool Use Component

The tool use component allows agents to interact with external systems, APIs, and environments to extend their capabilities beyond language generation.

```mermaid
flowchart TD
    subgraph "Tool Use Component"
        ToolDiscovery["Tool Discovery\nIdentifying available tools"]
        ToolSelection["Tool Selection\nChoosing appropriate tools"]
        ToolExecution["Tool Execution\nUsing tools correctly"]
        ToolFeedback["Tool Feedback\nProcessing results"]
    end
    
    ToolUse[("Tool Use")] --- ToolDiscovery
    ToolUse --- ToolSelection
    ToolUse --- ToolExecution
    ToolUse --- ToolFeedback
    
    ToolDiscovery --> tools1["Tool Libraries\n(e.g., ToolLLM, Gorilla)"]
    ToolSelection --> tools2["Tool Reasoning\n(e.g., Toolformer, ART)"]
    ToolExecution --> tools3["API Integration\n(e.g., TaskMatrix.AI)"]
    ToolFeedback --> tools4["Output Processing\n(e.g., CRITIC)"]
    
    ToolUse --- Environments["External Environments\n(e.g., Web, Code, APIs)"]
```

Sources: [README.md:466-570]()

Key aspects of tool use include:

- **Tool Discovery**: Mechanisms for identifying and understanding available tools
- **Tool Selection**: Decision processes for choosing the appropriate tool for a task
- **Tool Execution**: Capabilities for correctly using tools with proper parameters
- **Tool Feedback**: Processing and integrating results from tool operations

Notable tool use frameworks include Toolformer, ToolLLM, GEAR, and various specialized systems for integrating with web browsers, APIs, and other external systems.

## Integration Architecture

The four core components work together in an integrated architecture that enables complex agent behaviors. The following diagram illustrates how these components interact within a complete LLM agent system:

```mermaid
flowchart TB
    subgraph "External World"
        User["User Input"]
        Environment["Environment\n(Web, APIs, etc.)"]
    end
    
    subgraph "LLM Agent Architecture"
        LLM[["Large Language Model"]]
        
        subgraph "Internal Components"
            Personality["Personality Component"]
            Memory["Memory Component"]
            Planning["Planning Component"]
        end
        
        ToolUse["Tool Use Component"]
    end
    
    User --> LLM
    LLM <--> Personality
    LLM <--> Memory
    LLM <--> Planning
    Planning --> ToolUse
    ToolUse <--> Environment
    Environment --> Memory
    Environment --> User
    
    %% Information flow annotations
    User -- "1. Requests/Instructions" --> LLM
    LLM -- "2. Loads context" --> Memory
    LLM -- "3. Adopts persona" --> Personality
    LLM -- "4. Formulates goals & plans" --> Planning
    Planning -- "5. Determines actions" --> ToolUse
    ToolUse -- "6. Executes in environment" --> Environment
    Environment -- "7. Returns results" --> Memory
    Memory -- "8. Updates context with results" --> LLM
    LLM -- "9. Generates response" --> User
```

Sources: [README.md:33-570]()

## Implementation Approaches

Different frameworks and systems implement LLM agent architectures in various ways:

| Architecture Style | Description | Example Implementations | Key Components Emphasized |
|-------------------|-------------|-------------------------|---------------------------|
| Tool-first | Focuses on tool integration and execution | WebGPT, HuggingGPT, Gorilla | Tool Use |
| Planning-first | Emphasizes reasoning and action planning | ReAct, Tree of Thoughts, SwiftSage | Planning |
| Memory-augmented | Prioritizes information storage and retrieval | MemoryBank, JARVIS-1, RecurrentGPT | Memory |
| Character-based | Focuses on consistent personality and role playing | Role-Play with LLMs, ExpertPrompting | Personality |
| Integrated frameworks | Comprehensive frameworks combining multiple components | AutoGPT, LangChain, AgentVerse | All components |

Sources: [README.md:33-570]()

## Research Trends and Evolution

The evolution of LLM agent architecture shows several key trends:

1. **Increased modularity**: Moving from monolithic LLM implementations to modular architectures with distinct components
2. **External augmentation**: Expanding beyond the LLM's internal capabilities to leverage external tools and storage
3. **Self-improvement mechanisms**: Developing techniques for agents to evaluate and improve their own performance
4. **Domain specialization**: Adapting architectures for specific applications and environments
5. **Multi-agent collaboration**: Creating architectures that facilitate communication between multiple agents

These trends indicate a shift toward more sophisticated, modular, and specialized agent architectures that can address increasingly complex tasks.

Sources: [README.md:33-570]()

## Conclusion

The architecture of LLM agents consists of four core components—personality, memory, planning, and tool use—that work together to create systems capable of autonomous or semi-autonomous operation. These components enable agents to maintain consistent personas, remember relevant information, reason about goals and actions, and interact with external systems. The field continues to evolve rapidly, with ongoing research addressing challenges in each component area and developing more integrated and capable architectural approaches.

For more information on specific implementations and applications, see the related wiki pages on [Multi-Agent Systems](#3), [Applications of LLM Agents](#4), and [Frameworks and Development Tools](#5).

---

