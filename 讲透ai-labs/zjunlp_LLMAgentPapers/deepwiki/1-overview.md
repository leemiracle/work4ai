<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LLMAgentPapers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the LLMAgentPapers repository, a comprehensive collection of research papers focused on Large Language Model (LLM) Agents. The repository serves as a centralized knowledge base for researchers and practitioners interested in the rapidly evolving field of LLM-based agents.

For detailed information about contributing to this repository, please see [Contributing Guide](#1.2).

## Purpose and Scope

The LLMAgentPapers repository aims to:

1. Collect and organize must-read research papers on LLM Agents
2. Categorize papers according to a systematic taxonomy of agent capabilities and systems
3. Provide a reference point for researchers exploring different aspects of agent development
4. Showcase tools, frameworks, and benchmarks for building and evaluating LLM Agents

Sources: [README.md:1-7](), [README.md:23-24]()

## What are LLM Agents?

LLM Agents are systems built around large language models that can perform actions, make decisions, and interact with their environment to accomplish tasks. These agents extend the capabilities of base LLMs through various components that enable reasoning, memory, tool use, and other capabilities.

### LLM Agent Taxonomy

The diagram below illustrates the primary categorization of papers in the repository, organized into five main research areas:

**LLM Agent Research Taxonomy**
```mermaid
flowchart TD
    LLMAgents["LLM Agents Research"] --> Overview["Overview/Surveys"]
    LLMAgents --> SingleAgent["Single Agent"]
    LLMAgents --> MultiAgent["Multiple Agents"]
    LLMAgents --> Apps["Applications"]
    LLMAgents --> Frameworks["Frameworks"]
    
    SingleAgent --> Personality["Personality 🧛🧙"]
    SingleAgent --> Memory["Memory 💭💫"]
    SingleAgent --> Planning["Planning 🧩♟️"]
    SingleAgent --> ToolUse["Tool Use 👩‍🔧🔧"]
    
    MultiAgent --> TaskOriented["Task-Oriented Communication"]
    MultiAgent --> Casual["Casual/Open Conversations 👥💬"]
    
    TaskOriented --> Collaborative["Collaborative Exchanges 👨‍💻👩‍💻"]
    TaskOriented --> Adversarial["Adversarial Interactions 👨🏻‍🦳🗣"]
```

Sources: [README.md:28-47](), [README.md:60-62]()

## Repository Structure and Organization

The LLMAgentPapers repository is organized hierarchically according to the taxonomy above. Each section contains relevant papers with links to their abstracts and publication information.

### Content Organization

| Section | Description | Emoji Identifier |
|---------|-------------|-----------------|
| Overview | Survey papers providing broad context | - |
| Single Agent | Research on individual agent capabilities | 🤖 |
| Personality | Papers on agent personality and role-playing | 🧛🧙 |
| Memory | Research on retention and information recall | 💭💫 |
| Planning | Papers on reasoning, goal-setting, and action planning | 🧩♟️ |
| Tool Use | Methods for interacting with external tools and APIs | 👩‍🔧🔧 |
| Multiple Agents | Systems with interacting agents | 🤖💬🤖 |
| Task-Oriented | Goal-directed agent communication | - |
| Casual/Open | Unstructured agent interactions | 👥💬 |
| Applications | Practical implementations in various domains | 🪐 |
| Frameworks | Infrastructure for building and deploying agents | 🖼️ |
| Resources | Benchmarks, tools, and other resources | 🧰 |

Sources: [README.md:28-52]()

## LLM Agent Architecture and Components

Each LLM agent integrates various components that enable its capabilities. The diagram below shows the four core components that form the architecture of individual LLM agents as categorized in the repository:

**LLM Agent Components and Capabilities**
```mermaid
flowchart LR
    Agent(["LLM Agent"]) --> Personality["Personality\n🧛🧙"]
    Agent --> Memory["Memory\n💭💫"]
    Agent --> Planning["Planning\n🧩♟️"]
    Agent --> ToolUse["Tool Use\n👩‍🔧🔧"]
    
    subgraph "Perception"
        ToolUse --> Tools["External Tools"]
        ToolUse --> APIs["Web APIs"]
    end
    
    subgraph "Cognition"
        Memory --> StorePast["Store Past Context"]
        Memory --> Recall["Recall Information"]
        Planning --> ReasoningPath["Reasoning Path"]
        Planning --> Execution["Action Execution"]
        Planning --> Reflection["Self-Reflection"]
        Personality --> ToM["Theory of Mind"]
        Personality --> MBTI["Personality Types"]
    end
```

Sources: [README.md:36-40](), [README.md:96-143](), [README.md:144-232](), [README.md:236-463](), [README.md:466-569]()

### Personality in LLM Agents

Personality capabilities allow agents to develop distinct characteristics, adopt roles, and model behaviors. Research in this area explores role-playing, theory of mind, and behavioral modeling.

Key papers in this area cover topics such as:
- Theory of Mind emergence in large language models
- Personality assessment frameworks like MBTI for LLMs
- Role-playing capabilities and persona-based interactions

Sources: [README.md:96-143]()

### Memory Systems

Memory mechanisms enable agents to retain and use past information, extending their context understanding beyond immediate interactions. Memory research is crucial for long-term interactions and complex tasks.

The repository includes papers on:
- Short and long-term memory architectures
- Techniques for handling extended contexts
- Memory retrieval and augmentation methods

Sources: [README.md:144-232]()

### Planning and Reasoning

Planning components allow agents to set goals, determine action sequences, and make decisions. This area includes research on reasoning paths, action execution, and self-reflection.

Notable research directions include:
- Chain-of-thought reasoning
- Reflexion and self-criticism approaches
- Tree-based planning methods
- Self-improvement techniques

Sources: [README.md:236-463]()

### Tool Use and Integration

Tool use extends agent capabilities by enabling interaction with external systems, APIs, and resources. This category includes research on how agents can leverage tools to accomplish tasks that would be impossible through language alone.

Key papers focus on:
- Tool learning and discovery
- API integration techniques
- Multimodal tool operation
- Autonomous tool selection

Sources: [README.md:466-569]()

## Multi-Agent Systems

Research on multi-agent systems explores interactions between multiple LLM agents. The diagram below illustrates different research approaches to multi-agent systems:

**Multi-Agent Systems and Interactions**
```mermaid
graph TD
    MultiAgent["Multiple Agent Systems"] --> Collaborative["Collaborative Agents"]
    MultiAgent --> Adversarial["Adversarial Agents"]
    MultiAgent --> Casual["Casual Conversational Agents"]
    
    Collaborative --> CollabTools["Tool-Sharing"]
    Collaborative --> CollabPlanning["Joint Planning"]
    Collaborative --> MetaGPT["Team-Based Roles"]
    Collaborative --> AgentVerse["Multi-Agent Environment"]
    
    Adversarial --> Debate["Debate Format"]
    Adversarial --> Negotiation["Negotiation"]
    Adversarial --> Evaluation["Evaluating Each Other"]
    
    Casual --> Simulation["Social Simulation"]
    Casual --> GenerativeAgents["Emergent Behaviors"]
```

Sources: [README.md:572-740](), [README.md:743-773]()

### Task-Oriented Communication

Task-oriented multi-agent systems focus on goal-directed interactions between agents. These are further divided into:

#### Collaborative Exchanges
Research on collaborative interactions explores how multiple agents can work together to solve problems, share information, and achieve common goals. Examples include CAMEL, MetaGPT, and AutoGen frameworks.

Sources: [README.md:576-709]()

#### Adversarial Interactions
Studies on adversarial interactions examine debate formats, negotiations, and evaluative interactions between agents with potentially conflicting goals. This research helps improve reasoning and factuality through constructive opposition.

Sources: [README.md:711-740]()

### Casual/Open Conversations

Research on casual interactions between agents explores unstructured conversations and social simulations. Notable examples include Generative Agents, which simulate human-like social behaviors and interactions.

Sources: [README.md:743-773]()

## Applications and Development Ecosystem

The diagram below illustrates the broader ecosystem surrounding LLM agent research and development:

**LLM Agent Development Ecosystem**
```mermaid
flowchart TD
    Ecosystem["LLM Agent Ecosystem"] --> Frameworks["Development Frameworks"]
    Ecosystem --> Evaluation["Evaluation Systems"]
    Ecosystem --> Tools["Tool Integration"]
    Ecosystem --> Applications["Applications"]
    
    Frameworks --> AutoGPT["AutoGPT"]
    Frameworks --> LangChain["LangChain"]
    Frameworks --> MetaGPT["MetaGPT"]
    Frameworks --> AgentVerse["AgentVerse"]
    
    Evaluation --> Benchmarks["Benchmarks"]
    Benchmarks --> AgentBench["AgentBench"]
    Benchmarks --> WebArena["WebArena"]
    Benchmarks --> BOLAA["BOLAA"]
    
    Tools --> ToolTypes["Tool Categories"]
    ToolTypes --> WebTools["Web Browsing"]
    ToolTypes --> CodeTools["Code Generation"]
    ToolTypes --> DataTools["Data Analysis"]
    
    Applications --> CustomerService["Customer Service"]
    Applications --> Education["Education"]
    Applications --> MathSolving["Math Problem Solving"]
    Applications --> WebNavigation["Web Navigation"]
```

Sources: [README.md:775-809](), [README.md:811-844](), [README.md:856-975]()

### Applications

The repository documents practical applications of LLM agents across various domains including:
- Education (EduChat)
- Customer service (SuperAgent)
- Web navigation and interaction (WebArena)
- Database management (LLM As DBA)
- Mathematical problem solving (ToRA)

Sources: [README.md:775-809]()

### Frameworks and Development Tools

Frameworks provide infrastructure for building, deploying, and evaluating LLM agents:
- AutoGPT: Autonomous agent system
- LangChain: Composable applications with LLMs
- MetaGPT: Multi-agent framework for collaborative tasks
- AgentVerse: Multi-LLM environment simulation
- AutoGen: Multi-agent conversation framework

Sources: [README.md:811-844](), [README.md:914-962]()

## Resources and Evaluation

The repository includes resources for agent development and evaluation:

### Benchmarks and Evaluation Systems

Benchmarks for assessing LLM agent performance include:
- AgentBench: Comprehensive agent capability evaluation
- WebArena: Web environment for testing navigation
- BOLAA: Benchmarking LLM-augmented autonomous agents
- Mind2Web: Testing generalist web agents
- T-Eval: Evaluating tool utilization capabilities

Sources: [README.md:856-906]()

### Tools for Agent Development

The repository provides lists of tools for building agents, categorized by functionality:
- Agent with tool frameworks (AutoGPT, LangChain, etc.)
- Multi-agent frameworks (CAMEL, AgentVerse, etc.)
- Specialized tools for reasoning, coding, and other capabilities

Sources: [README.md:907-914](), [README.md:914-962]()

## Research Lifecycle

The LLM agent development process follows an iterative cycle of building, enhancing, evaluating, and improving agents:

**LLM Agent Development Lifecycle**
```mermaid
graph LR
    Build["Build Agent"] --> Enhance["Enhance Capabilities"]
    Enhance --> Evaluate["Evaluate Performance"]
    Evaluate --> Improve["Improve Design"]
    Improve --> Build
    
    Build --> Frameworks["Frameworks"]
    Enhance --> Components["Agent Components"]
    Evaluate --> Benchmarks["Benchmarks"]
    Improve --> Methods["Improvement Methods"]
    
    Frameworks --> LangChain["LangChain"]
    Frameworks --> MetaGPT["MetaGPT"]
    Components --> Memory["Memory Systems"]
    Components --> ToolUse["Tool Integration"]
    Benchmarks --> AgentBench["AgentBench"]
    Benchmarks --> WebArena["WebArena"]
    Methods --> Reflexion["Reflexion"]
    Methods --> SelfRefine["Self-Refine"]
```

Sources: [README.md:284-324](), [README.md:358-395]()

This diagram represents the iterative development process for LLM agents as reflected in the research papers in the repository. It shows how frameworks, capabilities, evaluation benchmarks, and improvement techniques relate to each other in the lifecycle of building better agents.

---

