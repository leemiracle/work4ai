<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Lagent Multi-Agent System · fetched 2026-11-19 -->

# Lagent Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



This page documents the Lagent framework - a lightweight open-source agent framework for building intelligent systems based on large language models (LLMs). Lagent enables developers to create both single agents with enhanced capabilities through external tools, and multi-agent systems where multiple specialized agents collaborate to accomplish complex tasks.

For information about LMDeploy, see [2.3.3](#2.3.3). For information about RAG implementation, see [2.2.2](#2.2.2).

## 1. Agent Fundamentals

An agent is **an entity capable of autonomously perceiving its environment and taking actions based on those perceptions**, functioning as a system that takes perception sequences as input and produces actions as output. Agents can exist as software (chatbots, recommendation systems) or in physical form (self-driving vehicles, robots).

Key agent characteristics:
- **Autonomy**: Can make decisions without external intervention
- **Interactivity**: Exchanges information with the environment
- **Adaptability**: Adjusts behavior based on environmental changes
- **Goal-orientation**: All behaviors are directed toward achieving specific goals

```mermaid
graph TD
    Agent["Agent"] --> Perception["Environment Perception"]
    Agent --> Reasoning["Reasoning Process"]
    Agent --> Action["Action Execution"]
    
    Perception --> Reasoning
    Reasoning --> Action
    Action --> Perception
    
    classDef default stroke-width:2px;
```

Sources: [docs/L2/Agent/readme.md:4-17]()

## 2. Lagent Architecture

Lagent is designed as a modular framework that integrates large language models with external tools to create intelligent agents. The architecture primarily consists of agent handlers, action executors, and prompt parsers.

```mermaid
graph TD
    subgraph "Lagent Framework"
        LLM["Large Language Model\n(GPTAPI/InternLM2)"]
        Actions["Actions/Tools"]
        Agent["Agent Handler"]
        Parser["PluginParser"]
    end
    
    User["User Input"] --> Agent
    Agent --> LLM
    LLM --> Parser
    Parser --> Actions
    Actions --> Agent
    Agent --> Response["Response to User"]
    
    classDef default stroke-width:2px;
```

Lagent supports multiple agent paradigms including:

1. **ReAct (Reason + Action)**: Alternates between reasoning and action execution
   - **Reason**: Analyzes task context and determines next steps
   - **Action**: Executes concrete tool calls based on reasoning

2. **ReWoo (Reason without Observation)**: Generates complete tool chains upfront
   - More efficient by reducing token consumption and execution time
   - Planning and execution are decoupled

Sources: [docs/L2/Agent/readme.md:60-96]()

## 3. Lagent Components

The framework consists of several core components:

```mermaid
classDiagram
    class BaseAction {
        +name: str
        +description: str
        +run(parameters) ActionReturn
    }
    
    class Agent {
        +llm: BaseAPILLM
        +plugins: List
        +name: str
        +__call__(message) AgentMessage
    }
    
    class GPTAPI {
        +model_type: str
        +api_base: str
        +key: str
        +generate(prompt) str
    }
    
    class PluginParser {
        +template: str
        +prompt: str
        +parse(text) dict
    }
    
    BaseAction <|-- ArxivSearch
    BaseAction <|-- WeatherQuery
    Agent --> GPTAPI
    Agent --> BaseAction
    Agent --> PluginParser
    
    classDef default stroke-width:2px;
```

### 3.1 Actions and Tools

Lagent provides various built-in tools to enhance LLM capabilities:

- **Arxiv Search**: Searches academic papers on Arxiv
- **Bing Maps**: Provides geographical information
- **Google Scholar/Search**: Searches academic papers and web content
- **Python Interpreters**: Executes Python code (Interactive and non-interactive)
- **PPT**: Creates presentation slides
- **Custom tools**: User-defined tools like WeatherQuery

Creating custom tools involves these steps:
1. Inherit from `BaseAction` class
2. Implement the `run` method for tool functionality
3. Optionally decorate with `@tool_api` for parameter validation

Sources: [docs/L2/Agent/readme.md:46-58](), [docs/L2/Agent/readme.md:178-180](), [docs/L2/Agent/readme.md:480-557]()

## 4. Building Single Agents with Lagent

Creating a single agent involves configuring the LLM connection, defining available tools, and implementing the agent handler.

The example implementation demonstrates a weather query agent that integrates with an external weather API:

```mermaid
flowchart TB
    subgraph "Weather Query Agent Implementation"
        WeatherQuery["WeatherQuery Class"] --> BaseAction["BaseAction Base Class"]
        WeatherQueryRun["run(location) Method"] --> WeatherAPI["Weather API Call"]
        WeatherAPI --> ResponseParsing["Parse API Response"]
        ResponseParsing --> FormattedResult["Formatted Weather Data"]
    end
    
    subgraph "Agent Demo Application"
        GPTAPI["GPTAPI Connection"] --> APIAuth["API Authentication"]
        ActionList["Register Actions/Tools"] --> WeatherQuery
        ActionList --> ArxivSearch["ArxivSearch Tool"]
        StreamlitUI["Streamlit User Interface"] --> UserInput["User Query Input"]
        UserInput --> AgentHandler["Agent Call Handler"]
        AgentHandler --> GPTAPI
        GPTAPI --> ActionExecution["Action Execution"]
        ActionExecution --> ResponseGeneration["Response Generation"]
    end
    
    classDef default stroke-width:2px;
```

The implementation consists of:

1. **WeatherQuery class**: Custom action that inherits from BaseAction
2. **GPTAPI integration**: Connects to InternLM2.5 API
3. **Streamlit UI**: Provides user interface for agent interaction
4. **Agent handler**: Manages conversation flow and tool invocation

Sources: [docs/L2/Agent/readme.md:438-613]()

## 5. Multi-Agent Systems with Lagent

Multi-agent systems involve multiple specialized agents collaborating to solve complex tasks. Lagent supports creating these systems by enabling inter-agent communication and coordination.

The blog writing system example demonstrates a multi-agent implementation with writer and critic agents:

```mermaid
sequenceDiagram
    participant User
    participant Writer as "Writer Agent"
    participant Critic as "Critic Agent"
    participant ArxivSearch as "Arxiv Search Tool"
    
    User->>Writer: Request Blog Post
    Writer->>Writer: Generate Initial Content
    Writer->>Critic: Send Content for Review
    Critic->>Critic: Analyze Content
    Critic->>ArxivSearch: Search Relevant Literature
    ArxivSearch->>Critic: Return Literature
    Critic->>Writer: Provide Feedback & References
    Writer->>Writer: Revise Content
    Writer->>User: Deliver Final Blog Post
    
    Note over Writer,Critic: Communication via AgentMessage objects
```

Key components of the multi-agent blog system:

1. **AsyncBlogger class**: Coordinates the multi-agent workflow
2. **Writer agent**: Generates initial content based on user prompt
3. **Critic agent**: Reviews content and suggests improvements with literature references
4. **Communication flow**: Structured as a three-step process (generate, critique, revise)

The system uses hooks to manage inter-agent communication, with the `PrefixedMessageHook` prepending context to messages between agents.

Sources: [docs/L2/Agent/readme.md:622-883]()

## 6. Implementation Examples

### 6.1 Custom Weather Query Tool

The WeatherQuery tool demonstrates how to create custom capabilities by integrating external APIs:

```python
class WeatherQuery(BaseAction):
    def __init__(self):
        super().__init__()
        self.api_key = os.getenv("weather_token")
        
    @tool_api
    def run(self, location: str) -> dict:
        """
        Query real-time weather information.
        
        Args:
            location (str): Location name or coordinates
            
        Returns:
            dict: Weather information dictionary
        """
        # Implementation calls weather API and formats response
```

The tool converts location names to coordinates, fetches weather data, and returns structured information including temperature, wind direction, humidity, etc.

Sources: [docs/L2/Agent/readme.md:480-557]()

### 6.2 Multi-Agent Blog Writing System

The blog writing system demonstrates agent collaboration:

```python
class AsyncBlogger:
    def __init__(self, model_type, api_base, writer_prompt, critic_prompt, critic_prefix='', max_turn=2):
        # Initialize LLM and agents
        self.llm = GPTAPI(
            model_type=model_type,
            api_base=api_base,
            key=YOUR_TOKEN_HERE,
            max_new_tokens=4096,
        )
        self.writer = Agent(self.llm, writer_prompt, name='写作者')
        self.critic = Agent(
            self.llm,
            critic_prompt,
            name='批评者',
            hooks=[PrefixedMessageHook(critic_prefix, ['写作者'])]
        )
```

The workflow consists of:
1. Content generation by writer agent
2. Content review and recommendation by critic agent
3. Content revision by writer agent based on feedback

Sources: [docs/L2/Agent/readme.md:689-785]()

## 7. Deployment Options

Lagent applications can be deployed in various ways:

1. **Local Development**:
   - Run with Streamlit for interactive UI
   - Use port forwarding for remote access

2. **Hugging Face Spaces**:
   - Environment variable management for API keys
   - Multiple page navigation for different agent demos

The deployment process involves:
- Setting up environment variables for API keys
- Creating a Streamlit application entry point
- Managing dependencies through requirements.txt
- Handling user authentication for API access

Sources: [docs/L2/Agent/readme.md:886-1073]()

## 8. Integration with InternLM Ecosystem

Lagent is positioned within the InternLM ecosystem as an advanced application framework in the L2 level. It leverages the InternLM2.5 models through API integration and can be extended with other components of the ecosystem.

```mermaid
graph TD
    subgraph "InternLM Ecosystem"
        LLM["InternLM2.5 Models"]
        Lagent["Lagent Multi-Agent Framework"]
        LlamaIndex["LlamaIndex RAG"]
        LMDeploy["LMDeploy"]
        
        LLM --> Lagent
        LLM --> LlamaIndex
        LLM --> LMDeploy
        
        LlamaIndex -.-> Lagent
        
        subgraph "Lagent Components"
            Agent["Agent Classes"]
            Actions["Action Classes"]
            Parser["Plugin Parser"]
            
            Agent --> Actions
            Agent --> Parser
        end
    end
    
    classDef default stroke-width:2px;
```

Lagent can be combined with other InternLM components:
- Use RAG (Retrieval-Augmented Generation) with LlamaIndex for knowledge enhancement
- Deploy agents with LMDeploy for production environments
- Integrate with InternVL for multimodal capabilities

Sources: [README.md:42-43]()

## 9. Summary

Lagent provides a flexible framework for building both single agents and multi-agent systems powered by large language models. Its modular architecture allows for easy extension through custom tools and specialized agents that can collaborate to solve complex tasks.

Key advantages of the Lagent framework:
- Lightweight and easy to integrate with InternLM models
- Support for various agent paradigms (ReAct, ReWoo)
- Extensible through custom actions and tools
- Built-in support for multi-agent communication
- Simple deployment options via Streamlit and Hugging Face Spaces

For developers looking to build advanced AI applications with agent capabilities, Lagent offers a structured approach to leverage large language models for autonomous and collaborative task execution.

---

