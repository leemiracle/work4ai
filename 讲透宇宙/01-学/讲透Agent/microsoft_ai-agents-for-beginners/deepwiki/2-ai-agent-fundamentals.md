<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 2 AI Agent Fundamentals · fetched 2026-11-13 -->

# AI Agent Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-python-agent-framework.ipynb](04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [05-agentic-rag/code_samples/05-python-agent-framework.ipynb](05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [07-planning-design/code_samples/07-python-agent-framework.ipynb](07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [08-multi-agent/code_samples/08-python-agent-framework.ipynb](08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [09-metacognition/README.md](09-metacognition/README.md)
- [09-metacognition/code_samples/09-python-agent-framework.ipynb](09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [13-agent-memory/13-agent-memory.ipynb](13-agent-memory/13-agent-memory.ipynb)
- [README.md](README.md)
- [translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb](translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb](translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb](translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb](translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb](translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)

</details>



This document provides a technical introduction to AI Agent fundamentals, covering core system components, architectural patterns, agent taxonomies, and the decision criteria for selecting agentic vs. traditional application architectures.

## What are AI Agents?

AI Agents are **systems** that enable **Large Language Models (LLMs)** to **perform actions** by extending their capabilities with **access to tools** and **knowledge** [01-intro-to-ai-agents/README.md:35-39](). Unlike traditional AI applications that generate text in isolation, agents perceive their environment, reason through tasks, and execute functions to achieve specific goals [02-explore-agentic-frameworks/README.md:43-49]().

### Core System Components

Every agentic system is composed of three primary pieces that bridge the gap between reasoning and action:

1.  **Environment**: The space the agent works in (e.g., a travel booking platform, a database, or a local file system) [01-intro-to-ai-agents/README.md:44]().
2.  **Sensors**: How the agent reads the current state of its environment. In code, these are often data retrieval functions like `search_flights()` or `get_hotel_availability()` [01-intro-to-ai-agents/README.md:45]().
3.  **Actuators**: How the agent takes action to modify the environment, such as `book_flight()` or `cancel_reservation()` [01-intro-to-ai-agents/README.md:46]().

**Bridging Natural Language to Code Entity Space**

The following diagram maps high-level agent concepts to specific code constructs used in the **Microsoft Agent Framework** and **Semantic Kernel**.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent: 'Book a flight to NYC'"]
        Persona["Agent Persona: 'Helpful Travel Assistant'"]
    end

    subgraph "Code Entity Space"
        direction TB
        AgentInstance["Agent Instance<br/>(AIAgent / ChatCompletionAgent)"]
        Instructions["Instructions<br/>(System Prompt)"]
        Tools["Tools / Plugins<br/>(@kernel_function / [Description])"]
        State["State Management<br/>(ChatHistory / ChatHistoryAgentThread)"]
        Provider["Provider<br/>(AzureAIProjectAgentProvider)"]
    end

    UserIntent -- "Parsed by" --> AgentInstance
    Persona -- "Defined in" --> Instructions
    AgentInstance -- "Uses" --> Instructions
    AgentInstance -- "Invokes" --> Tools
    AgentInstance -- "Maintains" --> State
    Provider -- "Creates" --> AgentInstance

    style AgentInstance stroke-width:2px
    style Tools stroke-width:2px
```
Sources:  
[01-intro-to-ai-agents/README.md:43-57]()  
[02-explore-agentic-frameworks/README.md:86-92]()  
[02-explore-agentic-frameworks/README.md:67-78]()

---

## Types of AI Agents

Agents are classified by their complexity and decision-making logic. The repository demonstrates these through various implementations:

| **Agent Type** | **Description** | **Codebase Example** |
| :--- | :--- | :--- |
| **Simple Reflex** | Follows hard-coded rules; no memory or planning. | A script forwarding complaint emails based on keywords [01-intro-to-ai-agents/README.md:66](). |
| **Goal-Based** | Breaks down a goal into a sequence of steps. | `TravelPlan` Pydantic model decomposing a trip into subtasks [07-planning-design/README.md:79-83](). |
| **Utility-Based** | Weighs tradeoffs to find the *best* solution (e.g., cost vs. convenience). | Optimization logic in multi-agent flight/hotel selection [01-intro-to-ai-agents/README.md:69](). |
| **Learning** | Improves behavior over time based on feedback loops. | Metacognition agents that adjust future recommendations based on past errors [09-metacognition/README.md:86-90](). |
| **Hierarchical** | A high-level agent delegates subtasks to specialized agents. | A `GroupChatManager` orchestrating `FlightBooking` and `HotelBooking` agents [07-planning-design/README.md:118-120](). |
| **Multi-Agent (MAS)** | Independent agents collaborating or competing. | Collaborative filtering patterns where agents share trip dates to ensure consistency [08-multi-agent/README.md:58-60](). |

Sources:  
[01-intro-to-ai-agents/README.md:60-72]()  
[07-planning-design/README.md:65-83]()  
[08-multi-agent/README.md:47-51]()

---

## Agentic Logic Flow: From Intent to Action

The execution flow of an agent differs from traditional linear programming. It relies on a "Maker-Checker" or "Reasoning Loop" where the LLM decides the next step dynamically.

**Data Flow: Intent to Tool Execution**

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "AIAgent (Microsoft Agent Framework)"
    participant LLM as "LLM (gpt-4o via AzureAIProjectAgentProvider)"
    participant T as "Tool (e.g., book_flight function)"

    U->>A: "I want to go to NYC on Jan 1"
    A->>LLM: Send Input + Tool Schemas (@kernel_function)
    Note over LLM: LLM identifies intent and <br/> selects appropriate tool schema
    LLM-->>A: Return Tool Call (name: "book_flight", args: {"location": "NYC", "date": "Jan 1"})
    A->>T: Execute book_flight(location="NYC", date="Jan 1")
    T-->>A: Return "Travel was booked to NYC on Jan 1"
    A->>LLM: Send Tool Output for Final Synthesis
    LLM-->>A: Return Natural Language Confirmation
    A->>U: "Your flight to NYC has been successfully booked!"
```
Sources:  
[02-explore-agentic-frameworks/README.md:80-96]()  
[04-tool-use/README.md:59-68]()  
[04-tool-use/README.md:87-88]()

---

## When to Use AI Agents vs. Traditional Applications

Choosing an agentic architecture introduces latency and cost, so it should be reserved for specific scenarios:

### Use AI Agents When:
*   **Open-Ended Problems**: The steps to solve a problem cannot be pre-programmed or follow a static flowchart [01-intro-to-ai-agents/README.md:82]().
*   **Multi-Step Reasoning**: Tasks require using tools across several turns where the output of one step informs the input of the next [01-intro-to-ai-agents/README.md:83]().
*   **Dynamic Adaptation**: The system needs to adjust to changing environments or user preferences in real-time [01-intro-to-ai-agents/README.md:84]().
*   **Diverse Expertise**: The task requires combining specialized knowledge from different domains (e.g., navigation, diagnostics, and communication) [08-multi-agent/README.md:37-39]().

### Use Traditional Applications When:
*   **Deterministic Workflows**: The process is a fixed A -> B -> C sequence.
*   **High-Speed Requirements**: Millisecond response times are required (LLM inference is slow).
*   **Strict Consistency**: The exact same input must always produce the exact same output without variation.

Sources:  
[01-intro-to-ai-agents/README.md:76-86]()  
[08-multi-agent/README.md:33-40]()

---

## Fundamental Building Blocks

### 1. Tool Schemas
Detailed JSON definitions including function names, parameters, and descriptions. These enable the LLM to understand what tools are available and how to construct valid requests [04-tool-use/README.md:45-46](). In the Python implementation, this is often handled via Pydantic models or the `@kernel_function` decorator [07-planning-design/README.md:54-63]().

### 2. Planning and Decomposition
Large tasks are split into manageable subtasks. A `Planner Agent` generates a structured plan (often in JSON) which is then routed to specialized agents [07-planning-design/README.md:34-45]().

### 3. State and Memory
Agents maintain context across turns. This includes **Short-term memory** (current conversation history) and **Long-term memory** (user preferences, past interactions, or external databases) [01-intro-to-ai-agents/README.md:56-57]().

### 4. Metacognition (Self-Correction)
The agent evaluates its own performance. If a tool call fails or a query is malformed, the agent can rewrite the query or choose a different retrieval method autonomously [05-agentic-rag/README.md:33-36]().

Sources:  
[04-tool-use/README.md:41-56]()  
[07-planning-design/README.md:112-120]()  
[09-metacognition/README.md:28-36]()

---

