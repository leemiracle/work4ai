<!-- source: DeepWiki mcp.deepwiki.com · repo duoyang666/ai_novel · page 4 AI Group Chat · fetched 2026-11-12 -->

# AI Group Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- group/Default/AiChat.cs
- group/Program2.cs

</details>



## Purpose and Scope

The AI Group Chat system provides a framework for simulating multi-participant AI conversations with diverse expertise and personalities. The system enables users to configure multiple AI agents with different roles, expertise areas, and response characteristics, then dynamically routes user messages to the most appropriate agents based on contextual relevance. This creates an interactive experience where different "expert" AI personas can collaborate to address user queries.

For information about the underlying AI agents implementation, see [AI Agent System](#4.1).

Sources: [README.md:76-85](), [group/Default/AiChat.cs:1-254]()

## System Overview

The AI Group Chat system consists of multiple specialized AI agents, each with a unique role and expertise, managed by a central dispatcher. User messages are evaluated and routed to the most appropriate agents based on content relevance, keywords, and configured agent properties.

```mermaid
flowchart TD
    User("User") --> |"Message"| Dispatcher["AiDispatcher"]
    
    Dispatcher --> |"Quick Filter"| CandidateAgents["Candidate Agents"]
    CandidateAgents --> |"Score & Rank"| SelectedAgents["Top Agents (Max 3)"]
    
    SelectedAgents --> Agent1["AiAgent 1"]
    SelectedAgents --> Agent2["AiAgent 2"]
    SelectedAgents --> Agent3["AiAgent 3"]
    
    Agent1 --> |"API Request"| AIModel1["External AI Model"]
    Agent2 --> |"API Request"| AIModel2["External AI Model"]
    Agent3 --> |"API Request"| AIModel3["External AI Model"]
    
    AIModel1 --> |"Response"| User
    AIModel2 --> |"Response"| User
    AIModel3 --> |"Response"| User
    
    subgraph "Agent Configuration"
        AgentConfig1["AiAgentConfig"]
        AgentConfig2["AiAgentConfig"]
        AgentConfig3["AiAgentConfig"]
    end
    
    AgentConfig1 --> Agent1
    AgentConfig2 --> Agent2
    AgentConfig3 --> Agent3
```

*System Architecture Diagram of AI Group Chat*

Sources: [group/Default/AiChat.cs:32-71](), [group/Program2.cs:11-51]()

## Core Components

### AiAgentConfig

The `AiAgentConfig` class defines the configuration for an individual AI agent, including its identity, capabilities, and response characteristics.

Key properties include:

| Property | Type | Description |
|----------|------|-------------|
| Id | string | Unique identifier for the agent |
| Model | string | AI model to use (e.g., "glm-4-flash") |
| Name | string | Display name for the agent |
| ApiEndpoint | string | API endpoint URL |
| ApiKey | string | API authentication key |
| SystemPrompt | string | Defines the agent's role and behavior |
| Keywords | string[] | Trigger words for message routing |
| ResponseWeight | float | Weight applied to this agent's scores |
| MaxHistory | int | Maximum conversation history to retain |
| CapacityThreshold | float | Minimum relevance threshold |

Sources: [group/Default/AiChat.cs:16-30]()

### AiDispatcher

The `AiDispatcher` class manages the collection of agents and handles the intelligent routing of user messages to the most relevant agents.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dispatcher as "AiDispatcher"
    participant Agent as "AiAgent"
    participant API as "AI Model API"
    
    User->>Dispatcher: ProcessMessageAsync(message)
    Note over Dispatcher: Filters agents by keywords<br>using ShouldRespond()
    
    loop For each candidate agent
        Dispatcher->>Agent: CalculateRelevanceAsync(message)
        Agent->>API: Send evaluation request
        API-->>Agent: Return relevance scores
        Agent-->>Dispatcher: Return weighted score
    end
    
    Note over Dispatcher: Sort by score and<br>select top 3 agents
    
    par Generate responses in parallel
        Dispatcher->>Agent: GenerateResponseAsync(message)
        Agent->>API: Send generation request
        API-->>Agent: Stream response content
        Agent-->>Dispatcher: Return ChatResponse
    end
    
    Dispatcher-->>User: Return list of ChatResponses
```

*Message flow through the AI Group Chat system*

Sources: [group/Default/AiChat.cs:32-71]()

### AiAgent

The `AiAgent` class represents an individual AI persona with specific characteristics and capabilities. Each agent evaluates message relevance and generates responses using its configuration parameters.

The agent evaluation process uses a structured, multi-dimensional approach:

```mermaid
flowchart LR
    Message("User Message") --> Relevance["Relevance Calculation"]
    
    subgraph "Relevance Dimensions"
        KeywordMatch["Keyword Match<br>(0.3 weight)"]
        ExpertiseMatch["Domain Expertise<br>(0.4 weight)"]
        ContextMatch["Context Coherence<br>(0.2 weight)"]
        PriorityBoost["Priority Boost<br>(0.1 weight)"]
    end
    
    History["Conversation History"] --> Relevance
    AgentRole["Agent Role/Prompt"] --> Relevance
    Keywords["Configured Keywords"] --> Relevance
    
    Relevance --> KeywordMatch
    Relevance --> ExpertiseMatch
    Relevance --> ContextMatch
    Relevance --> PriorityBoost
    
    KeywordMatch --> |"Weighted"| FinalScore["Final Relevance Score"]
    ExpertiseMatch --> |"Weighted"| FinalScore
    ContextMatch --> |"Weighted"| FinalScore
    PriorityBoost --> |"Weighted"| FinalScore
    
    ResponseWeight["Agent Response Weight"] --> |"Multiplier"| FinalScore
```

*Agent relevance evaluation process*

Sources: [group/Default/AiChat.cs:73-188]()

#### Response Generation

After agent selection, each chosen agent generates a response:

1. The agent constructs a request with its system prompt and the user's message
2. The request is sent to the configured AI model API
3. The response is streamed back to the caller

Sources: [group/Default/AiChat.cs:198-227]()

## Implementation Details

The AI Group Chat system leverages external AI models through API calls. The system supports various AI platforms as shown in the code example below:

```mermaid
flowchart TD
    GroupChat["AI Group Chat System"] --> AiDispatcher
    
    AiDispatcher --> Agent1["AiAgent:<br>Security Expert"]
    AiDispatcher --> Agent2["AiAgent:<br>Creative Designer"]
    AiDispatcher --> Agent3["AiAgent:<br>Custom Role..."]
    
    Agent1 --> |"OpenAIRequest"| API1["External AI API:<br>GLM-4-flash"]
    Agent2 --> |"OpenAIRequest"| API2["External AI API:<br>GLM-4-flash"]
    Agent3 --> |"OpenAIRequest"| API3["External AI API:<br>(Configurable)"]
    
    subgraph "Code Components"
        AiAgentConfig1["AiAgentConfig for<br>Security Expert"]
        AiAgentConfig2["AiAgentConfig for<br>Creative Designer"]
    end
    
    AiAgentConfig1 --> Agent1
    AiAgentConfig2 --> Agent2
```

*Code components and external services integration*

Sources: [group/Default/AiChat.cs:140-150](), [group/Default/AiChat.cs:205-216](), [group/Program2.cs:11-36]()

## Usage Example

The following example demonstrates how to set up and use the AI Group Chat system:

1. Configure multiple agents with different roles and expertise
2. Create a dispatcher to manage these agents
3. Send user messages to the dispatcher
4. Process and display the responses

The system selects the most appropriate agents based on the message content and each agent's configuration.

```mermaid
flowchart LR
    Setup["Setup Phase:<br>Configure Agents"] --> |"Create"| Dispatcher["AiDispatcher"]
    UserInput["User Input"] --> |"Process"| Dispatcher
    Dispatcher --> |"Return"| Responses["Agent Responses"]
    Responses --> |"Display"| Output["User Interface"]
```

*Basic usage flow*

Sources: [group/Program2.cs:11-51]()

## Configuration Options

When configuring agents, several important parameters can be adjusted:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| Id | Unique identifier | "security" |
| Name | Display name | "Security Expert" |
| SystemPrompt | Defines role and behavior | "You are a cybersecurity expert..." |
| Keywords | Trigger words | ["security", "vulnerability", "encryption"] |
| ResponseWeight | Influence on selection | 1.2 (higher = more likely to be selected) |
| CapacityThreshold | Minimum relevance required | 0.7 (higher = more selective) |
| MaxHistory | Conversation memory length | 5 (messages) |

These settings allow for fine-tuned control over agent behavior and selection criteria.

Sources: [group/Default/AiChat.cs:16-30](), [group/Program2.cs:11-36]()

## Integration with Other Systems

The AI Group Chat system integrates with the larger AI Novel platform:

1. It leverages the common AI platform clients for model access
2. It can be used alongside the Knowledge Base for enhanced responses
3. It complements the Novel Writing System for character development

For creative writing, the AI Group Chat system provides a way to simulate interactions between characters, helping authors develop more authentic dialogue and relationships.

Sources: [README.md:76-85]()

---

