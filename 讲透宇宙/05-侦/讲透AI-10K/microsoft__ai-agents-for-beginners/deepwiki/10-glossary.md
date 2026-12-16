<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [11-agentic-protocols/README.md](11-agentic-protocols/README.md)
- [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb](11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb)
- [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb](11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb)
- [12-context-engineering/README.md](12-context-engineering/README.md)
- [13-agent-memory/README.md](13-agent-memory/README.md)
- [14-microsoft-agent-framework/README.md](14-microsoft-agent-framework/README.md)
- [15-browser-use/15-browser-user.ipynb](15-browser-use/15-browser-user.ipynb)
- [15-browser-use/README.md](15-browser-use/README.md)
- [15-browser-use/llms.txt](15-browser-use/llms.txt)
- [18-securing-ai-agents/README.md](18-securing-ai-agents/README.md)
- [README.md](README.md)
- [global.json](global.json)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb](translations/es/11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb)
- [translations/es/11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb](translations/es/11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



This page provides definitions for key terms, jargon, and abbreviations used throughout the AI Agents for Beginners codebase. Understanding these terms is crucial for onboarding engineers to navigate the project effectively. Each definition includes references to relevant files and classes within the repository to help connect concepts to their implementation.

## Core Concepts

### AI Agent
A system that enables Large Language Models (LLMs) to perform actions by providing them with tools and knowledge to interact with the world, rather than just responding to prompts. An AI Agent typically consists of an environment, sensors, and actuators.
*   **Environment**: The context or space in which the agent operates.
*   **Sensors**: Mechanisms for the agent to perceive the state of its environment.
*   **Actuators**: Mechanisms for the agent to take action within its environment.
Sources: [01-intro-to-ai-agents/README.md:35-57]()

### Agentic Pattern
Reusable strategies for prompting and orchestrating LLMs in a scalable and reliable manner, especially when the agent needs to take action across multiple steps. This course is structured around common agentic patterns.
Sources: [01-intro-to-ai-agents/README.md:102-105]()

### Agentic RAG (Retrieval-Augmented Generation)
An AI paradigm where LLMs autonomously plan their next steps while retrieving information from external sources. It involves iterative calls to the LLM, interspersed with tool or function calls and structured outputs, allowing the system to evaluate results, refine queries, and invoke additional tools until a satisfactory solution is achieved. This "maker-checker" style improves correctness and handles malformed queries.
Sources: [05-agentic-rag/README.md:31-37]()

### Tool Use Design Pattern
A design pattern that focuses on giving LLMs the ability to interact with external tools to achieve specific goals. Tools are blocks of code (functions) that can be executed by an agent to perform actions, such as querying databases, calling APIs, or executing scripts.
Sources: [04-tool-use/README.md:27-29]()

### Planning Design Pattern
A design pattern where an AI agent defines a clear overall goal and breaks down complex tasks into manageable subtasks. It often involves leveraging structured output (e.g., JSON) for reliable processing by downstream agents and an event-driven approach to handle dynamic tasks.
Sources: [07-planning-design/README.md:9-14]()

### Multi-Agent System (MAS)
A system composed of multiple independent AI agents working together (or sometimes competing) to achieve a common goal. This pattern is beneficial for large workloads, complex tasks, and scenarios requiring diverse expertise, offering advantages in specialization, scalability, and fault tolerance.
Sources: [08-multi-agent/README.md:27-39]()

### Metacognition Pattern
The ability of an agent to self-reflect, monitor its own processes, and learn from its experiences to improve performance over time. This includes tracking customer preferences and iteratively refining its behavior.
Sources: [09-metacognition/README.md]()

## Frameworks

### Microsoft Agent Framework (MAF)
A .NET-focused framework for building production-ready AI agents, emphasizing workflow orchestration, agent executors, and a middleware system. It integrates with Azure AI Foundry and GitHub Models.
Sources: [README.md:74](), [01-intro-to-ai-agents/README.md:116]()

### Azure AI Agent Service
Microsoft's managed platform service for AI agents, providing capabilities for agent definition, thread management, and built-in tools like Bing Search and Code Interpreter. It integrates with Azure AI Foundry.
Sources: [README.md:75](), [01-intro-to-ai-agents/README.md:95]()

### Semantic Kernel
An open-source SDK that integrates Large Language Models (LLMs) with conventional programming languages. It provides a `Kernel` object, a plugin system, AI connectors, and memory management to orchestrate AI capabilities.
Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:7]()

### AutoGen
A framework for building multi-agent conversation systems, enabling agents to communicate and collaborate to solve tasks. It supports various agent types and orchestration patterns.
Sources: [02-explore-agentic-frameworks/README.md]() (Implicitly, as a major framework discussed in the lesson)

## Azure Services

### Azure AI Foundry
A platform that provides the infrastructure and services for developing, deploying, and managing AI solutions, including AI agents. It hosts models and enables connections to various Azure AI services.
Sources: [README.md:70](), [00-course-setup/README.md:149]()

### Azure AI Project Agent Provider
A component within the Microsoft Agent Framework that connects to the Azure AI Agent Service (specifically the Responses API) through Microsoft Foundry. It handles authentication and agent creation.
Sources: [02-explore-agentic-frameworks/README.md:67](), [00-course-setup/README.md:90]()

### AzureCliCredential
A credential type used for authenticating with Azure services via the Azure CLI. It allows notebooks and applications to access Azure resources without managing API keys directly.
Sources: [02-explore-agentic-frameworks/README.md:77](), [00-course-setup/README.md:168]()

## Protocols & Communication

### Model Context Protocol (MCP)
A standardized protocol for tool discovery, enabling agents to understand and utilize available tools effectively.
Sources: [requirements.txt:12]()

### Agent-to-Agent (A2A)
A protocol or mechanism facilitating communication and interaction between multiple AI agents within a system.
Sources: [requirements.txt:9]()

## Memory Systems

### ChatHistoryAgentThread
A component, particularly in Semantic Kernel, used to manage the conversational history for an agent. It maintains the context of interactions across multiple turns.
Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47]()

## Security Concepts

### System Message Framework
A structured approach to designing robust system prompts or system messages for AI agents. It involves creating a meta system message to generate specific system prompts for individual agents, ensuring highly specific instructions for task completion and safety.
Sources: [06-building-trustworthy-agents/README.md:28-30]()

### Cryptographic Receipts
A security pattern for creating tamper-evident audit trails of agent actions. This involves using digital signatures (e.g., Ed25519), canonical JSON, and hashing (e.g., SHA-256) to prove attribution, integrity, and ordering of agent activities.
Sources: [18-securing-ai-agents/README.md]()

## Infrastructure & Development

### `requirements.txt`
A file listing all the Python packages and their versions required to run the code samples in the repository. It is used with `pip install -r requirements.txt` to set up the development environment.
Sources: [00-course-setup/README.md:129-130]()

### GitHub Models
A platform or service that provides access to various LLMs, often used as an OpenAI-compatible provider.
Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:60]()

### Dev Containers
Development containers that provide a consistent and isolated development environment, pre-configured with all necessary tools and dependencies.
Sources: [00-course-setup/README.md:73]()

## Diagrams

### AI Agent Core Components
This diagram illustrates the fundamental components of an AI Agent as described in the course.

```mermaid
graph TD
    A[AI Agent] --> B(Environment)
    A --> C(Sensors)
    A --> D(Actuators)
    C -- "Perceives state" --> B
    D -- "Takes action" --> B
```
Sources: [01-intro-to-ai-agents/README.md:41-47]()

### Agentic RAG Core Loop
This diagram visualizes the iterative "maker-checker" style of Agentic RAG, showing how an LLM interacts with tools and refines its understanding.

```mermaid
graph TD
    A[User Goal/Prompt] --> B{LLM Initial Call}
    B -- "Identifies missing info" --> C{Tool Invocation}
    C -- "Retrieves data" --> D[External Data Sources]
    D --> E{LLM Assessment & Refinement}
    E -- "Satisfactory?" --> F{Final Answer}
    E -- "Not satisfactory" --> B
```
Sources: [05-agentic-rag/README.md:43]()

### System Message Framework for Agent Safety
This diagram shows the process of building a system message framework to ensure agent safety and provide specific instructions.

```mermaid
graph TD
    A[Meta System Message] --> B{LLM Generates System Prompt}
    B --> C[Basic Agent Prompt]
    C --> D[Optimized System Message for Agent]
    D -- "Iterate and Improve" --> A
```
Sources: [06-building-trustworthy-agents/README.md:30-36]()

### Bridging Natural Language to Code: Tool Use
This diagram illustrates how natural language requests are translated into code execution through the Tool Use Design Pattern, highlighting key code entities.

```mermaid
sequenceDiagram
    participant User
    participant LLM as "LLM (e.g., gpt-4o)"
    participant Agent as "Agent (e.g., `ChatCompletionAgent`)"
    participant Tool as "Tool (e.g., `book_flight` function)"
    participant ExternalService as "External Service (e.g., Booking API)"

    User->>LLM: "I'd like to go to New York on January 1, 2025"
    LLM->>Agent: "Suggests `book_flight` tool with parameters"
    Agent->>Tool: "Calls `book_flight(date='January 1, 2025', location='New York')`"
    Tool->>ExternalService: "Executes booking logic"
    ExternalService-->>Tool: "Booking confirmation"
    Tool-->>Agent: "Returns 'Travel was booked to New York on January 1, 2025'"
    Agent->>LLM: "Tool output"
    LLM->>User: "Your flight to New York on January 1, 2025, has been successfully booked."
```
Sources: [04-tool-use/README.md:60-61](), [02-explore-agentic-frameworks/README.md:81-84](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:148-153]()

### Bridging Natural Language to Code: Planning Agent
This diagram shows how a natural language request is processed by a planning agent to decompose tasks and assign them to specialized agents, referencing specific classes and enums.

```mermaid
sequenceDiagram
    participant User
    participant PlannerAgent as "Planner Agent (LLM)"
    participant AgentRegistry as "Agent Registry"
    participant FlightBookingAgent as "FlightBooking Agent"
    participant HotelBookingAgent as "HotelBooking Agent"
    participant GroupChatManager as "GroupChatManager"

    User->>PlannerAgent: "Create a travel plan for a family of 2 kids from Singapore to Melbourne"
    PlannerAgent->>PlannerAgent: "Uses `system_prompt` for instructions"
    PlannerAgent->>PlannerAgent: "Generates `TravelPlan` (Pydantic model)"
    PlannerAgent->>AgentRegistry: "Queries available agents and tools"
    AgentRegistry-->>PlannerAgent: "Returns `AgentEnum` (FlightBooking, HotelBooking, etc.)"
    PlannerAgent->>PlannerAgent: "Decomposes task into `TravelSubTask`s"
    PlannerAgent->>GroupChatManager: "Routes subtasks based on `assigned_agent`"
    GroupChatManager->>FlightBookingAgent: "Assigns flight booking subtask"
    GroupChatManager->>HotelBookingAgent: "Assigns hotel booking subtask"
    FlightBookingAgent-->>GroupChatManager: "Flight booking result"
    HotelBookingAgent-->>GroupChatManager: "Hotel booking result"
    GroupChatManager-->>PlannerAgent: "Aggregated results"
    PlannerAgent->>User: "Summarized travel plan"
```
Sources: [07-planning-design/README.md:55-83](), [07-planning-design/README.md:129-147]()