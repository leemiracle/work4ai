<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 4 Core Design Patterns · fetched 2026-11-19 -->

# Core Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/de/03-agentic-design-patterns/README.md](translations/de/03-agentic-design-patterns/README.md)
- [translations/es/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md](translations/es/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md)
- [translations/es/03-agentic-design-patterns/README.md](translations/es/03-agentic-design-patterns/README.md)
- [translations/es/10-ai-agents-production/README.md](translations/es/10-ai-agents-production/README.md)
- [translations/es/11-agentic-protocols/README.md](translations/es/11-agentic-protocols/README.md)
- [translations/es/11-agentic-protocols/code_samples/github-mcp/README.md](translations/es/11-agentic-protocols/code_samples/github-mcp/README.md)
- [translations/fr/03-agentic-design-patterns/README.md](translations/fr/03-agentic-design-patterns/README.md)
- [translations/ja/03-agentic-design-patterns/README.md](translations/ja/03-agentic-design-patterns/README.md)
- [translations/ko/03-agentic-design-patterns/README.md](translations/ko/03-agentic-design-patterns/README.md)

</details>



## Purpose and Scope

This document provides an overview of the five fundamental agentic design patterns that form the core architecture of AI agent systems. These patterns—Tool Use, Agentic RAG, Planning, Multi-Agent, and Metacognition—represent progressively complex capabilities that agents can employ to solve real-world problems. This page explains how these patterns relate to each other, the UX design principles that guide their implementation, and when to apply each pattern.

For detailed implementation guidance on specific patterns, see:
- Tool Use implementation details: [Tool Use Pattern](#4.1)
- Agentic RAG implementation: [Agentic RAG Pattern](#4.2)
- Planning implementation: [Planning Pattern](#4.3)
- Multi-Agent orchestration: [Multi-Agent Patterns](#4.4)
- Metacognition and self-reflection: [Metacognition Pattern](#4.5)

For framework-specific implementation patterns, see [AI Agent Frameworks](#3).
For production deployment considerations, see [Production Deployment](#7).

## UX Design Principles: The Foundation

All agentic design patterns are guided by three core UX design principles that ensure agents are human-centric, transparent, and trustworthy. These principles operate across three dimensions: Space, Time, and Core.

### Agent Space Principles
- **Connecting, not collapsing**: Agents facilitate connections between people, events, and actionable knowledge rather than replacing human interaction [03-agentic-design-patterns/README.md:39-41]().
- **Easily accessible yet occasionally invisible**: Agents operate primarily in the background, surfacing only when relevant. They support multimodal inputs (voice, text, sound) and can transition seamlessly between foreground and background operation [03-agentic-design-patterns/README.md:42-46]().

### Agent Time Principles
- **Past - Reflecting on history**: Agents analyze richer historical data beyond simple event logs, creating connections from past events to inform current situations [03-agentic-design-patterns/README.md:52-54]().
- **Now - Nudging more than notifying**: Agents employ dynamic cues and simplified flows rather than static notifications, delivering information based on contextual environment and user intent [03-agentic-design-patterns/README.md:55-58]().
- **Future - Adapting and evolving**: Agents adapt to various devices, platforms, and user behaviors, evolving through continuous interaction [03-agentic-design-patterns/README.md:59-62]().

### Agent Core Principles
- **Embrace uncertainty but establish trust**: While agent uncertainty is expected, trust and transparency are foundational requirements. Humans maintain control over agent activation and status visibility [03-agentic-design-patterns/README.md:68-71]().

### Implementation Guidelines
Three guidelines translate these principles into practical design:
1. **Transparency**: Inform users that AI is involved and how it functions [03-agentic-design-patterns/README.md:77]().
2. **Control**: Enable user customization and preference specification, including the ability to forget data [03-agentic-design-patterns/README.md:78]().
3. **Consistency**: Deliver consistent, multi-modal experiences across devices using familiar UI/UX elements [03-agentic-design-patterns/README.md:79]().

Sources: [03-agentic-design-patterns/README.md:1-112]()

## Pattern Dependency Hierarchy

The five core design patterns build upon each other in a clear dependency hierarchy.

```mermaid
graph TB
    UX["UX Design Principles<br/>• Transparency<br/>• Control<br/>• Consistency"]
    
    ToolUse["Tool Use Pattern<br/>@kernel_function<br/>FunctionTool<br/>AssistantAgent.tools"]
    RAG["Agentic RAG Pattern<br/>Azure AI Search<br/>Self-correction loops<br/>Tool selection"]
    Planning["Planning Pattern<br/>Pydantic models<br/>TravelPlan<br/>Task decomposition"]
    
    MultiAgent["Multi-Agent Patterns<br/>RoundRobinGroupChat<br/>GroupChatManager<br/>Hand-off protocols"]
    
    Meta["Metacognition Pattern<br/>Self-reflection<br/>experience_data<br/>adjust_based_on_feedback"]
    
    UX --> ToolUse
    UX --> RAG
    UX --> Planning
    
    ToolUse --> MultiAgent
    RAG --> MultiAgent
    Planning --> MultiAgent
    
    MultiAgent --> Meta
```

Sources: [03-agentic-design-patterns/README.md:1-112](), [04-tool-use/README.md:1-57](), [08-multi-agent/README.md:52-64]()

## The Five Core Patterns

### 1. Tool Use Pattern
The Tool Use Pattern enables agents to interact with external tools through function calling [04-tool-use/README.md:29-30]().

**Key Components:**
- `@kernel_function` decorator (Semantic Kernel) [02-explore-agentic-frameworks/README.md:414-416]().
- `FunctionTool` class (Azure AI Agent Service) [04-tool-use/README.md:276-277]().
- `AssistantAgent` with `tools` parameter (AutoGen) [02-explore-agentic-frameworks/README.md:88-92]().

**Function Calling Flow:**
```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent<br/>(AssistantAgent)"
    participant LLM as "LLM<br/>(gpt-4o)"
    participant Tool as "Tool/Function<br/>(book_flight)"
    
    User->>Agent: "Book flight to NY"
    Agent->>LLM: User message + tool schema
    LLM->>Agent: Function Call Request
    Agent->>Tool: Execute book_flight(location='NY')
    Tool->>Agent: "Flight booked"
    Agent->>LLM: Tool Result
    LLM->>Agent: "Your flight to NY is booked."
    Agent->>User: Display response
```
Sources: [04-tool-use/README.md:1-110](), [02-explore-agentic-frameworks/README.md:86-101]()

### 2. Agentic RAG Pattern
Agentic RAG involves iterative calls where the LLM autonomously plans retrieval and refines queries until a solution is achieved [05-agentic-rag/README.md:7-8]().

**Core Loop:**
1. **Initial Call**: Analyze user goal [05-agentic-rag/README.md:64]().
2. **Tool Invocation**: Select retrieval method (e.g., `Azure AI Search`, `SQL`, `Bing`) [05-agentic-rag/README.md:65]().
3. **Assessment & Refinement**: Evaluate results and decide whether to refine or finalize [05-agentic-rag/README.md:66]().

Sources: [05-agentic-rag/README.md:31-66]()

### 3. Planning Pattern
The Planning Pattern decomposes complex tasks into manageable subtasks using structured output like Pydantic models [07-planning-design/README.md:34-50]().

**Example Model:**
```python
class TravelSubTask(BaseModel):
    task_details: str
    assigned_agent: AgentEnum
```
Sources: [07-planning-design/README.md:75-83](), [07-planning-design/README.md:140-147]()

### 4. Multi-Agent Patterns
Coordinates multiple specialized agents. Patterns include:
- **Group Chat**: Democratic collaboration via `GroupChatManager` [08-multi-agent/README.md:62]().
- **Hand-off**: Sequential processing where one agent delegates to another [08-multi-agent/README.md:48]().
- **Collaborative Filtering**: Parallel expertise synthesis [08-multi-agent/README.md:38]().

Sources: [08-multi-agent/README.md:1-64]()

### 5. Metacognition Pattern
Enables agents to reflect on their reasoning and adjust strategies based on `experience_data` [09-metacognition/README.md:20-30]().

**Key Mechanisms:**
- **Self-Reflection**: Assessing performance [09-metacognition/README.md:43]().
- **Adaptability**: Modifying `user_preferences` based on feedback [09-metacognition/README.md:44]().
- **Error Correction**: Detecting and correcting errors autonomously [09-metacognition/README.md:45]().

Sources: [09-metacognition/README.md:1-119]()

## Pattern Selection Guide

| **Use Case** | **Recommended Pattern** | **Key Requirements** |
|--------------|------------------------|----------------------|
| Simple API Call | Tool Use | Single tool, deterministic output [04-tool-use/README.md:35]() |
| Private Data Query | Agentic RAG | Iterative refinement, multiple sources [05-agentic-rag/README.md:35]() |
| Multi-step workflow | Planning | Task decomposition, structured plan [07-planning-design/README.md:36]() |
| Specialized expertise | Multi-Agent | Modular agents, communication protocols [08-multi-agent/README.md:48]() |
| Self-improving system | Metacognition | Feedback loops, memory of past errors [09-metacognition/README.md:88]() |

Sources: [04-tool-use/README.md:35](), [05-agentic-rag/README.md:35](), [07-planning-design/README.md:36](), [08-multi-agent/README.md:48](), [09-metacognition/README.md:88]()

## Trustworthy Design Patterns

### System Message Framework
A 4-step process for robust instructions:
1. **Meta System Message**: Instructions for the LLM to create a prompt [06-building-trustworthy-agents/README.md:37-49]().
2. **Basic Prompt**: Define role and tasks [06-building-trustworthy-agents/README.md:50-58]().
3. **LLM Generation**: Produce the final detailed system message [06-building-trustworthy-agents/README.md:60-114]().
4. **Iterate**: Improve based on evaluation [06-building-trustworthy-agents/README.md:116-118]().

### Threat Mitigation
- **Input Filtering**: Prevent prompt injection [06-building-trustworthy-agents/README.md:130]().
- **Least Privilege**: Limit tool access to necessary systems only [06-building-trustworthy-agents/README.md:134]().
- **Human-in-the-Loop**: Use `input_func=input` for approval gates [06-building-trustworthy-agents/README.md:172]().

Sources: [06-building-trustworthy-agents/README.md:1-206]()

---

