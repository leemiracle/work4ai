# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/tasksolving_env/rules/executor/tool_using.py](agentverse/environments/tasksolving_env/rules/executor/tool_using.py)
- [agentverse/llms/__init__.py](agentverse/llms/__init__.py)
- [agentverse/llms/base.py](agentverse/llms/base.py)
- [agentverse/llms/openai.py](agentverse/llms/openai.py)
- [agentverse/llms/utils/llm_server_utils.py](agentverse/llms/utils/llm_server_utils.py)
- [agentverse/llms/utils/token_counter.py](agentverse/llms/utils/token_counter.py)
- [agentverse/memory/chat_history.py](agentverse/memory/chat_history.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse_command/main_simulation_gui.py](agentverse_command/main_simulation_gui.py)
- [documentation/index.html](documentation/index.html)
- [documentation/style.css](documentation/style.css)
- [imgs/agentverse](imgs/agentverse)
- [imgs/docs/Python-virtual-env.png](imgs/docs/Python-virtual-env.png)
- [imgs/docs/environmentKeys.png](imgs/docs/environmentKeys.png)
- [imgs/docs/prisoner_env.png](imgs/docs/prisoner_env.png)
- [imgs/docs/simulations.png](imgs/docs/simulations.png)
- [imgs/docs/ts_env.png](imgs/docs/ts_env.png)
- [requirements.txt](requirements.txt)
- [scripts/evaluate_responsegen.py](scripts/evaluate_responsegen.py)

</details>



AgentVerse is a framework designed to facilitate the deployment of multiple large language model (LLM) based agents in various applications. It provides two primary frameworks: **task-solving** and **simulation**. The task-solving framework enables multiple agents to collaborate and solve complex tasks, while the simulation framework allows users to set up custom environments for observing behaviors among multiple agents or for interactive scenarios.

This page provides a high-level overview of the AgentVerse system architecture, key components, and how they interact. For more detailed information about specific components, please refer to their dedicated wiki pages:
- For details on setting up AgentVerse, see [Installation & Setup](#1.1)
- For a quick tutorial, see [Quickstart Guide](#1.2)
- For specific components, see [Core Architecture](#2)
- For task-solving specifics, see [Task-Solving Framework](#3)
- For simulation specifics, see [Simulation Framework](#4)

## System Architecture

The AgentVerse framework is built with modularity and extensibility in mind. Its architecture allows for components to be reused, extended, and swapped as needed for different applications.

### High-Level Architecture

```mermaid
graph TD
    User[User] --> |Uses| CLI[Command Line Tools]
    User --> |Interacts with| GUI[Web GUI]
    
    CLI --> AgentVerse
    GUI --> AgentVerse
    
    subgraph "AgentVerse Core"
        AgentVerse[AgentVerse Framework] --> |Contains| Simulation[Simulation Framework]
        AgentVerse --> |Contains| TaskSolving[Task-Solving Framework]
        
        Simulation --> |Uses| SimAgents[Simulation Agents]
        TaskSolving --> |Uses| TSAgents[Task-Solving Agents]
        
        SimAgents --> |Use| Memory
        TSAgents --> |Use| Memory
        
        SimAgents --> |Use| LLM[Language Models]
        TSAgents --> |Use| LLM
        
        Simulation --> |Uses| SimEnv[Simulation Environments]
        TaskSolving --> |Uses| TaskEnv[Task Environments]
        
        SimEnv --> |Apply| Rules[Environment Rules]
        TaskEnv --> |Apply| Rules
        
        Initialization[Initialization System] --> |Configures| SimAgents
        Initialization --> |Configures| TSAgents
        Initialization --> |Configures| SimEnv
        Initialization --> |Configures| TaskEnv
        Initialization --> |Configures| LLM
        Initialization --> |Configures| Memory
        
        Config[Configuration System] --> Initialization
    end
    
    LLM --> |Connects to| ExternalLLM[External LLM Services]
```

The diagram above illustrates the primary components of the AgentVerse system. Users interact with the framework through either the command-line interface or GUI. The core of the system consists of two main frameworks (simulation and task-solving), each utilizing agents, environments, language models, and memory components. The initialization system configures all components based on user-defined configurations.

Sources: [README.md:47-56](), [README.md:52-60]()

### Registry Pattern Implementation

AgentVerse employs a registry pattern throughout the system to enable dynamic component creation and management.

```mermaid
graph TD
    subgraph "Registry System"
        agent_registry[Agent Registry]
        env_registry[Environment Registry]
        llm_registry[LLM Registry]
        memory_registry[Memory Registry]
        output_parser_registry[Output Parser Registry]
        memory_manipulator_registry[Memory Manipulator Registry]
    end
    
    agent_registry --> |Registers| BaseAgent
    env_registry --> |Registers| BaseEnvironment
    llm_registry --> |Registers| BaseLLM
    memory_registry --> |Registers| BaseMemory
    output_parser_registry --> |Registers| OutputParser
    memory_manipulator_registry --> |Registers| BaseMemoryManipulator
    
    subgraph "Concrete Implementations"
        BaseAgent --> ConversationAgent
        BaseAgent --> ToolAgent
        BaseAgent --> ReflectionAgent
        BaseAgent --> RoleAssignerAgent
        BaseAgent --> CriticAgent
        BaseAgent --> SolverAgent
        
        BaseEnvironment --> BasicEnvironment
        BaseEnvironment --> ReflectionEnvironment
        BaseEnvironment --> PokemonEnvironment
        BaseEnvironment --> PrisonerDilemmaEnvironment
        
        BaseLLM --> OpenAIChat
        BaseLLM --> LocalLLM
        
        BaseMemory --> ChatHistoryMemory
        BaseMemory --> SummaryMemory
        BaseMemory --> SdeTeamMemory
        BaseMemory --> VectorStoreMemory
    end
    
    Initialization[Initialization System] --> |Uses| agent_registry
    Initialization --> |Uses| env_registry
    Initialization --> |Uses| llm_registry
    Initialization --> |Uses| memory_registry
    Initialization --> |Uses| output_parser_registry
    Initialization --> |Uses| memory_manipulator_registry
```

Each component type has a dedicated registry that manages its concrete implementations. Registries act as factories for creating instances of components, allowing dynamic loading and configuration without tightly coupled dependencies.

Sources: [agentverse/agents/__init__.py:1-21](), [agentverse/environments/__init__.py:1-18](), [agentverse/llms/__init__.py:1-41]()

## Agent System

Agents are the core actors in the AgentVerse system. Each agent is powered by an LLM and can interact with environments, use tools, and maintain memory.

### Agent Types and Hierarchy

```mermaid
classDiagram
    BaseAgent <|-- SimulationAgent
    BaseAgent <|-- TaskSolvingAgent
    
    SimulationAgent <|-- ConversationAgent
    SimulationAgent <|-- ToolAgent
    SimulationAgent <|-- ReflectionAgent
    SimulationAgent <|-- PrisonerAgent
    SimulationAgent <|-- PoliceAgent
    
    TaskSolvingAgent <|-- RoleAssignerAgent
    TaskSolvingAgent <|-- CriticAgent
    TaskSolvingAgent <|-- EvaluatorAgent
    TaskSolvingAgent <|-- SolverAgent
    TaskSolvingAgent <|-- ManagerAgent
    TaskSolvingAgent <|-- ExecutorAgent
    
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step()
        +astep()
        +reset()
        +add_message_to_memory()
    }
    
    class SimulationAgent {
        +respond()
    }
    
    class TaskSolvingAgent {
        +solve_task()
    }
```

The agent system is organized in a hierarchical structure starting with the `BaseAgent` class, which defines common attributes and methods. It branches into two main categories:

1. **Simulation Agents**: Designed for interactive environments where agents communicate and perform actions.
2. **Task-Solving Agents**: Specialized for collaborative problem-solving, each with specific roles.

Sources: [agentverse/agents/__init__.py:1-21]()

## Environment System

Environments in AgentVerse provide the context and rules for agent interactions. They control how agents communicate, observe, and act.

### Environment and Rules Structure

```mermaid
graph TD
    BaseEnvironment[BaseEnvironment] --> |has| Agents[Agents]
    BaseEnvironment --> |applies| BaseRule[BaseRule]
    
    BaseRule --> |includes| Describer[Describer]
    BaseRule --> |includes| Order[Order]
    BaseRule --> |includes| Selector[Selector]
    BaseRule --> |includes| Updater[Updater]
    BaseRule --> |includes| Visibility[Visibility]
    
    BaseEnvironment -.-> SimulationEnv[Simulation Environments]
    BaseEnvironment -.-> TaskSolvingEnv[Task-Solving Environments]
    
    SimulationEnv --> BasicEnvironment[BasicEnvironment]
    SimulationEnv --> ReflectionEnvironment[ReflectionEnvironment]
    SimulationEnv --> PokemonEnvironment[PokemonEnvironment]
    SimulationEnv --> PrisonerDilemmaEnvironment[PrisonerDilemmaEnvironment]
    
    TaskSolvingEnv --> TaskBasicEnvironment[TaskBasicEnvironment]
    
    BaseRule -.-> SimulationRule[SimulationRule]
    BaseRule -.-> TasksolvingRule[TasksolvingRule]
    
    TasksolvingRule --> |includes| RoleAssigner[RoleAssigner]
    TasksolvingRule --> |includes| DecisionMaker[DecisionMaker]
    TasksolvingRule --> |includes| Executor[Executor]
    TasksolvingRule --> |includes| Evaluator[Evaluator]
```

Environments abstract the interaction logic into five rule components:

1. **Describer**: Provides a description of the environment for each agent
2. **Order**: Defines the order in which agents take actions
3. **Selector**: Filters responses to select valid messages
4. **Updater**: Updates agent memories with relevant information
5. **Visibility**: Maintains which agents can see each other

This modular approach allows for easy customization of environments to fit different scenarios.

Sources: [agentverse/environments/__init__.py:1-18]()

## Memory System

The memory system enables agents to retain information across interactions and provides mechanisms for summarizing and retrieving past conversations.

### Memory Architecture

```mermaid
classDiagram
    BaseMemory <|-- ChatHistoryMemory
    BaseMemory <|-- SummaryMemory
    BaseMemory <|-- SdeTeamMemory
    BaseMemory <|-- VectorStoreMemory
    
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
    }
    
    class ChatHistoryMemory {
        -messages: List[Message]
        -summary: str
        +add_message(messages: List[Message])
        +to_string(add_sender_prefix: bool) : str
        +to_messages(my_name: str, start_index: int) : List[dict]
        +reset()
        +trim_messages()
        +update_running_summary()
    }
    
    class SummaryMemory {
        -llm: BaseLLM
        -messages: List[Message]
        -buffer: str
        -recursive: bool
        -prompt_template: str
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
        -update_buffer(new_message: str)
    }
    
    BaseAgent --> |has| BaseMemory
    BaseMemory --> |stores| Message
```

The memory system provides various memory implementations:

1. **ChatHistoryMemory**: Stores raw conversation history
2. **SummaryMemory**: Maintains a condensed summary of conversations
3. **SdeTeamMemory**: Specialized memory for software development teams
4. **VectorStoreMemory**: Stores and retrieves information using vector embeddings

Memory components help agents maintain context across turns and provide efficient access to relevant past information.

Sources: [agentverse/memory/chat_history.py:1-240]()

## LLM Integration

AgentVerse integrates with various language models, including OpenAI's GPT models and local models like Llama and Vicuna.

### LLM System Architecture

```mermaid
graph TD
    BaseLLM[BaseLLM] --> |extends| BaseChatModel[BaseChatModel]
    BaseLLM --> |extends| BaseCompletionModel[BaseCompletionModel]
    
    BaseChatModel --> |implements| OpenAIChat[OpenAIChat]
    OpenAIChat --> |configures| ModelArgs[OpenAIChatArgs]
    
    OpenAIChat --> |supports| GPT35[gpt-3.5-turbo]
    OpenAIChat --> |supports| GPT4[gpt-4]
    OpenAIChat --> |supports| AzureOpenAI[Azure OpenAI]
    OpenAIChat --> |supports| VLLM[vLLM]
    OpenAIChat --> |supports| LocalLLM[Local Models]
    
    LLMRegistry[LLM Registry] --> |registers| OpenAIChat
    LLMRegistry --> |registers| OtherModels[Other Models]
    
    LocalLLM --> |includes| Llama[Llama models]
    LocalLLM --> |includes| Vicuna[Vicuna models]
    
    Agent --> |uses| BaseLLM
    Environment --> |uses| BaseLLM
```

The LLM system provides a unified interface for different language models:

1. **OpenAI Models**: Direct integration with GPT-3.5, GPT-4, and Azure OpenAI
2. **Local Models**: Support for locally hosted models via FastChat and vLLM
3. **Model Registry**: Dynamic registration of model implementations

The system handles token counting, prompt construction, and response parsing, abstracting these details from the rest of the framework.

Sources: [agentverse/llms/openai.py:1-516](), [agentverse/llms/__init__.py:1-41](), [agentverse/llms/base.py:1-47](), [agentverse/llms/utils/token_counter.py:1-66]()

## Command-Line and GUI Interfaces

AgentVerse provides both command-line and graphical user interfaces for running simulations and task-solving scenarios.

### CLI Usage

The command-line interface provides several commands:
- `agentverse-simulation`: Run a simulation scenario
- `agentverse-simulation-gui`: Run a simulation with a web interface
- `agentverse-tasksolving`: Run a task-solving scenario
- `agentverse-benchmark`: Run benchmarks on task-solving agents

### GUI Interface

The GUI provides an interactive web interface for simulation scenarios:

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant AgentVerse
    participant Agents
    
    User->>GUI: Launch simulation
    GUI->>AgentVerse: Initialize simulation
    AgentVerse->>Agents: Create and configure agents
    
    loop Simulation
        User->>GUI: Input (optional)
        GUI->>AgentVerse: Process step
        AgentVerse->>Agents: Get next actions
        Agents->>AgentVerse: Return responses
        AgentVerse->>GUI: Update display
        GUI->>User: Show agent interactions
    end
```

The interfaces allow users to run simulations and task-solving scenarios with minimal configuration, providing an accessible entry point to the framework.

Sources: [agentverse_command/main_simulation_gui.py:1-32](), [README.md:291-315](), [README.md:329-350]()

## Framework Extensibility

AgentVerse is designed to be extended with custom agents, environments, memory systems, and LLM integrations. The registry pattern allows for easy registration of new components, while the hierarchical class structure provides clear extension points.

### Custom Component Implementation

To create a custom component:
1. Inherit from the appropriate base class (BaseAgent, BaseEnvironment, etc.)
2. Implement required methods
3. Register the component with the appropriate registry

This approach allows users to tailor the framework to their specific needs while leveraging the existing infrastructure.

Sources: [README.md:219-242](), [README.md:329-350]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_simulation_cases.md](README_simulation_cases.md)
- [README_tasksolving_cases.md](README_tasksolving_cases.md)
- [README_zh.md](README_zh.md)
- [agentverse/environments/tasksolving_env/rules/executor/tool_using.py](agentverse/environments/tasksolving_env/rules/executor/tool_using.py)
- [agentverse/llms/__init__.py](agentverse/llms/__init__.py)
- [agentverse/llms/base.py](agentverse/llms/base.py)
- [agentverse/llms/openai.py](agentverse/llms/openai.py)
- [agentverse/llms/utils/llm_server_utils.py](agentverse/llms/utils/llm_server_utils.py)
- [agentverse/llms/utils/token_counter.py](agentverse/llms/utils/token_counter.py)
- [agentverse/memory/chat_history.py](agentverse/memory/chat_history.py)
- [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml](agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml)
- [agentverse_command/main_simulation_gui.py](agentverse_command/main_simulation_gui.py)
- [dataloader/commongen.py](dataloader/commongen.py)
- [requirements.txt](requirements.txt)
- [requirements_local.txt](requirements_local.txt)
- [scripts/evaluate_responsegen.py](scripts/evaluate_responsegen.py)
- [scripts/run_local_model_server.sh](scripts/run_local_model_server.sh)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring AgentVerse. It covers standard installation methods, environment configuration, and setting up local language models as an alternative to cloud-based APIs.

For information about getting started with your first simulation or task-solving example after installation, see [Quickstart Guide](#1.2).

## Prerequisites

Before installing AgentVerse, ensure your system meets the following requirements:

- Python 3.9 or higher
- Access to a command line interface
- (Optional) An OpenAI API key or Azure OpenAI API key for using cloud-based language models
- (Optional) Sufficient computational resources for running local language models

## Installation Methods

### 1. Via pip (Simplest Method)

```bash
pip install -U agentverse
```

Sources: [setup.py:14-17](), [README.md:261-264]()

### 2. Manual Installation (Recommended for Development)

```bash
git clone https://github.com/OpenBMB/AgentVerse.git --depth 1
cd AgentVerse
pip install -e .
```

When installed manually, the `-e` flag creates an "editable" installation, allowing you to modify the source code without reinstalling.

Sources: [README.md:249-252]()

## Environment Variable Configuration

The AgentVerse framework requires access to language models. By default, it uses OpenAI's API, but it supports several alternatives.

### OpenAI API Setup

```bash
# Export your OpenAI API key
export OPENAI_API_KEY="your_api_key_here"
```

Sources: [README.md:268-271](), [agentverse/llms/openai.py:38]()

### Azure OpenAI Setup

```bash
export AZURE_OPENAI_API_KEY="your_api_key_here"
export AZURE_OPENAI_API_BASE="your_api_base_here"
```

Sources: [README.md:274-278](), [agentverse/llms/openai.py:40-41]()

### vLLM Setup

For vLLM integration:

```bash
export VLLM_API_KEY="your_api_key_here"
export VLLM_API_BASE="http://your_vllm_url_here"
```

Then modify your task configuration file to use vLLM:

```yaml
llm:
  model_type: vllm
  model: llama-2-7b-chat-hf
```

Sources: [README.md:356-367](), [agentverse/llms/openai.py:42-43]()

## Local Language Model Setup

### Local LLM Installation

AgentVerse supports running with local language models through FastChat. To set this up:

1. Install the required dependencies:

```bash
pip install -r requirements_local.txt
```

Sources: [README.md:255-258](), [requirements_local.txt:1-2]()

### Local Model Server Configuration

#### 1. Launch the Local Server

Use the provided script to start the FastChat server:

```bash
bash scripts/run_local_model_server.sh
```

You can customize the model path and name in the script if needed:

```bash
MODEL_PATH="meta-llama/Llama-2-7b-chat-hf"  # Path to model
MODEL_NAME="llama-2-7b-chat-hf"             # Model identifier
```

Sources: [README.md:378-380](), [scripts/run_local_model_server.sh:4-5]()

#### 2. Supported Local Models

AgentVerse currently supports these local models:

- llama-2-7b-chat-hf
- llama-2-13b-chat-hf
- llama-2-70b-chat-hf
- vicuna-7b-v1.5
- vicuna-13b-v1.5

Sources: [agentverse/llms/__init__.py:4-10]()

#### 3. Configure Tasks to Use Local Models

In your task configuration file, specify the local model:

```yaml
llm:
  llm_type: local
  model: llama-2-7b-chat-hf
  temperature: 0
  max_tokens: 512
```

Sources: [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml:98-101]()

## Additional Setup for Tools Integration

If you want to run simulation cases with tools integration:

```bash
git clone git+https://github.com/OpenBMB/BMTools.git
cd BMTools
pip install -r requirements.txt
python setup.py develop
```

Sources: [README.md:309-314]()

## Verifying Installation

### Testing the Simulation Framework

Run a simple classroom simulation:

```bash
agentverse-simulation --task simulation/nlp_classroom_9players
```

Sources: [README.md:296](), [setup.py:51]()

### Testing the GUI Interface

Launch the GUI for a classroom environment:

```bash
agentverse-simulation-gui --task simulation/nlp_classroom_9players
```

You should be able to access the interface at http://127.0.0.1:7860/

Sources: [README.md:302-306](), [setup.py:52](), [agentverse_command/main_simulation_gui.py:1-32]()

### Testing the Task-Solving Framework

Run a simple brainstorming task:

```bash
agentverse-tasksolving --task tasksolving/brainstorming
```

Sources: [README.md:342](), [setup.py:53]()

## Architecture Diagrams

### Installation Process Overview

```mermaid
flowchart TD
    START["Start Installation"] --> PREREQ["Check Prerequisites 
    Python ≥ 3.9"]
    
    PREREQ --> CHOOSE["Choose Installation Method"]
    
    CHOOSE --> PIP["Via pip
    pip install -U agentverse"]
    CHOOSE --> MANUAL["Manual Installation
    1. git clone repository
    2. pip install -e ."]
    
    PIP --> ENV["Configure Environment Variables"]
    MANUAL --> ENV
    
    ENV --> OPENAI["OpenAI API
    export OPENAI_API_KEY=..."]
    ENV --> AZURE["Azure OpenAI
    export AZURE_OPENAI_API_KEY=...
    export AZURE_OPENAI_API_BASE=..."]
    ENV --> VLLM["vLLM Integration
    export VLLM_API_KEY=...
    export VLLM_API_BASE=..."]
    
    OPENAI --> OPT["Optional Components"]
    AZURE --> OPT
    VLLM --> OPT
    
    OPT --> LOCAL["Local Models
    pip install -r requirements_local.txt"]
    OPT --> BMTOOLS["BMTools (for tools)
    Clone & install BMTools"]
    
    LOCAL --> VERIFY["Verify Installation"]
    BMTOOLS --> VERIFY
    
    VERIFY --> DONE["Installation Complete"]
```

Sources: [README.md:241-267](), [setup.py:1-56]()

### LLM Integration Architecture

```mermaid
flowchart LR
    subgraph "AgentVerse Framework"
        AG["BaseAgent"] --> LLM["llm_registry"]
        ENV["BaseEnvironment"] --> LLM
        MEM["BaseMemory"] --> LLM
    end
    
    subgraph "LLM Providers (agentverse/llms)"
        LLM --> OPENAI["OpenAIChat
        @llm_registry.register('gpt-3.5-turbo')"]
        LLM --> AZURE["OpenAIChat (is_azure=True)"]
        LLM --> LOCAL["OpenAIChat
        @llm_registry.register('local')"]
        LLM --> VLLM["OpenAIChat
        @llm_registry.register('vllm')"]
    end
    
    subgraph "Environment Variables"
        ENV_VAR["os.environ.get()"] --> OPENAI_KEY["OPENAI_API_KEY"]
        ENV_VAR --> AZURE_KEY["AZURE_OPENAI_API_KEY"]
        ENV_VAR --> AZURE_BASE["AZURE_OPENAI_API_BASE"]
        ENV_VAR --> VLLM_KEY["VLLM_API_KEY"]
        ENV_VAR --> VLLM_BASE["VLLM_API_BASE"]
    end
    
    OPENAI_KEY --> OPENAI
    AZURE_KEY --> AZURE
    AZURE_BASE --> AZURE
    VLLM_KEY --> VLLM
    VLLM_BASE --> VLLM
    
    subgraph "Local Model Setup"
        LOCAL_SETUP["scripts/run_local_model_server.sh"] --> FC_CONTROL["fastchat.serve.controller
        (Port 20002)"]
        LOCAL_SETUP --> FC_WORKER["fastchat.serve.multi_model_worker
        MODEL_PATH: meta-llama/Llama-2-7b-chat-hf"]
        LOCAL_SETUP --> FC_API["fastchat.serve.openai_api_server
        (Port 5000)"]
    end
    
    LOCAL_SETUP --> LOCAL
```

Sources: [agentverse/llms/openai.py:37-94](), [agentverse/llms/__init__.py:1-42](), [scripts/run_local_model_server.sh:1-14]()

### Local Model Configuration Flow

```mermaid
graph TD
    CONFIG["Task Configuration File
    (config.yaml)"] --> ENV_CONFIG["environment:
      env_type: task-basic
      max_turn: 3"]
    CONFIG --> AGENT_CONFIG["agents:
      - agent_type: solver
        name: Planner"]
    
    AGENT_CONFIG --> LLM_CONFIG["llm:
      llm_type: local
      model: llama-2-7b-chat-hf
      temperature: 0
      max_tokens: 512"]
    
    LLM_CONFIG --> LOCAL_MODEL_SERVER["run_local_model_server.sh"]
    
    LOCAL_MODEL_SERVER --> CONTROLLER["fastchat.serve.controller
    (Port 20002)"]
    LOCAL_MODEL_SERVER --> WORKER["fastchat.serve.multi_model_worker
    MODEL_PATH: meta-llama/Llama-2-7b-chat-hf"]
    LOCAL_MODEL_SERVER --> API_SERVER["fastchat.serve.openai_api_server
    (Port 5000)"]
    
    API_SERVER --> OPENAI_CHAT["agentverse.llms.openai.OpenAIChat
    @llm_registry.register('local')"]
```

Sources: [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml:74-195](), [scripts/run_local_model_server.sh:1-14](), [agentverse/llms/openai.py:147-152]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Module not found errors | • Ensure all dependencies are installed: `pip install -r requirements.txt`<br>• For GUI or tool-related features: `pip install -r requirements_local.txt` |
| API key errors | • Check that your environment variables are correctly set<br>• Verify API key permissions and quota |
| Local model errors | • Ensure you have sufficient RAM/VRAM for the chosen model<br>• Check that the model path is correct in `scripts/run_local_model_server.sh` |
| GUI launch issues | • Ensure port 7860 is not already in use<br>• Install gradio: `pip install gradio` |
| "The returned function name is not in the list of valid functions" | • This typically occurs when using tool-based agents. Check tool configuration and model parameters |

Sources: [agentverse/llms/openai.py:358-363](), [requirements.txt:1-21]()

---

# Page: Quickstart Guide

# Quickstart Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_simulation_cases.md](README_simulation_cases.md)
- [README_tasksolving_cases.md](README_tasksolving_cases.md)
- [README_zh.md](README_zh.md)
- [agentverse/demo.py](agentverse/demo.py)
- [agentverse/environments/tasksolving_env/rules/executor/tool_using.py](agentverse/environments/tasksolving_env/rules/executor/tool_using.py)
- [agentverse/llms/__init__.py](agentverse/llms/__init__.py)
- [agentverse/llms/base.py](agentverse/llms/base.py)
- [agentverse/llms/openai.py](agentverse/llms/openai.py)
- [agentverse/llms/utils/llm_server_utils.py](agentverse/llms/utils/llm_server_utils.py)
- [agentverse/llms/utils/token_counter.py](agentverse/llms/utils/token_counter.py)
- [agentverse/memory/chat_history.py](agentverse/memory/chat_history.py)
- [agentverse_command/main_simulation_gui.py](agentverse_command/main_simulation_gui.py)
- [imgs/db_diag/-1.png](imgs/db_diag/-1.png)
- [imgs/db_diag/speaking.png](imgs/db_diag/speaking.png)
- [imgs/sde/1.png](imgs/sde/1.png)
- [imgs/sde/2.png](imgs/sde/2.png)
- [imgs/sde/speaking.png](imgs/sde/speaking.png)
- [requirements.txt](requirements.txt)
- [requirements_local.txt](requirements_local.txt)
- [scripts/evaluate_responsegen.py](scripts/evaluate_responsegen.py)
- [setup.py](setup.py)

</details>



This guide helps you get started with AgentVerse by walking you through installation, environment setup, and running your first simulation or task-solving example. It covers the essential steps to get AgentVerse running quickly on your system. For more detailed information about specific components, please refer to the corresponding sections like [Core Architecture](#2), [Agent System](#2.2), or [Environment System](#2.3).

## Installation

### System Requirements
- Python 3.9 or higher
- OpenAI API key (for using OpenAI models) or a local LLM setup

### Installation Options

**Option 1: Using pip**
```bash
pip install -U agentverse
```

**Option 2: Manual Installation (Recommended)**
```bash
git clone https://github.com/OpenBMB/AgentVerse.git --depth 1
cd AgentVerse
pip install -e .
```

If you want to use local models (like LLaMA):
```bash
pip install -r requirements_local.txt
```

Sources: [README.md:240-258](), [setup.py:13-46]()

## Environment Configuration

Before running AgentVerse, you need to set up your environment variables for API access:

**For OpenAI API:**
```bash
export OPENAI_API_KEY="your_api_key_here"
```

**For Azure OpenAI:**
```bash
export AZURE_OPENAI_API_KEY="your_api_key_here"
export AZURE_OPENAI_API_BASE="your_api_base_here"
```

Sources: [README.md:267-278]()

## AgentVerse System Overview

```mermaid
graph TD
    User["User"] -->|"Uses"| CLI["agentverse-simulation"]
    User -->|"Uses"| GUI["agentverse-simulation-gui"]
    User -->|"Uses"| TaskCLI["agentverse-tasksolving"]
    
    CLI -->|"Runs"| AV["AgentVerse"]
    GUI -->|"Runs"| AV
    TaskCLI -->|"Runs"| AV
    
    subgraph "AgentVerseCore"
        AV -->|"Contains"| SimFramework["Simulation Framework"]
        AV -->|"Contains"| TaskFramework["Task-Solving Framework"]
        
        SimFramework -->|"Uses"| SimEnv["Simulation Environment"]
        TaskFramework -->|"Uses"| TaskEnv["Task-Solving Environment"]
        
        SimEnv -->|"Manages"| SimAgents["ConversationAgent"]
        TaskEnv -->|"Manages"| TaskAgents["SolverAgent/CriticAgent"]
        
        SimAgents -->|"Use"| LLM["OpenAIChat"]
        TaskAgents -->|"Use"| LLM
        
        SimAgents -->|"Have"| Memory["ChatHistoryMemory"]
        TaskAgents -->|"Have"| Memory
    end
    
    LLM -->|"Connects to"| ExternalLLM["External LLM Services"]
```

Sources: [README.md:47-56](), [agentverse/llms/openai.py:147-205]()

## Running a Simulation

Simulations allow multiple agents to interact within an environment. AgentVerse provides both command-line and GUI interfaces for running simulations.

### CLI Example

Run a classroom simulation with 9 agents (1 professor, 8 students):

```bash
agentverse-simulation --task simulation/nlp_classroom_9players
```

Sources: [README.md:293-296](), [agentverse_command/main_simulation_gui.py:1-32]()

### GUI Example

For a more interactive experience with a web interface:

```bash
agentverse-simulation-gui --task simulation/nlp_classroom_9players
```

After launching, visit `http://127.0.0.1:7860/` in your browser to see the classroom environment.

Sources: [README.md:299-306](), [agentverse_command/main_simulation_gui.py:1-32](), [agentverse/demo.py:27-45]()

### Simulation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "agentverse_command.main_simulation_gui"
    participant AV as "AgentVerse.from_task()"
    participant Env as "BaseEnvironment" 
    participant Agents as "ConversationAgent"
    participant LLM as "OpenAIChat"

    User->>CLI: Run simulation command
    CLI->>AV: Load configuration from task
    AV->>Env: Initialize environment
    Env->>Agents: Initialize agents
    
    loop For each turn
        Env->>Agents: Get next agent to act
        Agents->>LLM: Generate response
        LLM-->>Agents: Return response
        Agents-->>Env: Return action
        Env->>Env: Update environment state
    end
    
    Env-->>AV: Return simulation results
    AV-->>CLI: Display results
    CLI-->>User: Show output
```

Sources: [README.md:293-306](), [agentverse/demo.py:121-287]()

## Running a Task-Solving Example

The task-solving framework enables multiple agents to collaborate on solving complex problems.

### Basic Task Example

To run a simple brainstorming task:

```bash
agentverse-tasksolving --task tasksolving/brainstorming
```

This runs a task-solving scenario where multiple agents collaborate to brainstorm solutions to a problem specified in the configuration file.

Sources: [README.md:339-342]()

### Benchmark Example

For evaluating on standardized benchmarks:

```bash
agentverse-benchmark --task tasksolving/humaneval/gpt-3.5 --dataset_path data/humaneval/test.jsonl --overwrite
```

Sources: [README.md:334-337]()

### Tool-Using Example

To run examples where agents can use external tools (requires additional setup):

```bash
agentverse-tasksolving --task tasksolving/tool_using/24point
```

Sources: [README.md:348-350](), [agentverse/environments/tasksolving_env/rules/executor/tool_using.py:29-376]()

## Using Local Models

### FSChat Integration

FSChat allows you to run local models like LLaMA and Vicuna:

1. Install additional dependencies:
   ```bash
   pip install -r requirements_local.txt
   ```

2. Launch the local model server:
   ```bash
   bash scripts/run_local_model_server.sh
   ```

3. Configure your task to use the local model:
   ```yaml
   llm:
     llm_type: local
     model: llama-2-7b-chat-hf
   ```

Sources: [README.md:369-396](), [requirements_local.txt:1-1](), [agentverse/llms/__init__.py:3-36]()

### vLLM Support

For larger models with more efficient inference:

1. Set up vLLM environment variables:
   ```bash
   export VLLM_API_KEY="your_api_key_here"
   export VLLM_API_BASE="http://your_vllm_url_here"
   ```

2. Configure your task to use vLLM:
   ```yaml
   llm:
     llm_type: vllm
     model: llama-2-7b-chat-hf
   ```

Sources: [README.md:356-367](), [agentverse/llms/openai.py:69-94](), [agentverse/llms/utils/llm_server_utils.py:4-42]()

## Memory and Token Management

AgentVerse includes a memory system for agents to store and retrieve conversation history. The primary implementation is `ChatHistoryMemory`.

```mermaid
classDiagram
    class BaseMemory {
        +add_message(messages)
        +to_string()
        +reset()
    }
    
    class ChatHistoryMemory {
        -messages: List[Message]
        -summary: str
        -has_summary: bool
        -last_trimmed_index: int
        +add_message(messages)
        +to_string(add_sender_prefix)
        +to_messages(my_name, start_index, max_send_token)
        +reset()
        +trim_messages(current_message_chain, model, history)
        +update_running_summary(new_events, model)
    }
    
    BaseMemory <|-- ChatHistoryMemory
```

The `ChatHistoryMemory` class provides:
- Message storage and retrieval
- Summarization of long conversations
- Token counting to avoid exceeding LLM context limits

Sources: [agentverse/memory/chat_history.py:17-239](), [agentverse/llms/utils/token_counter.py:10-65]()

## LLM Integration Architecture

```mermaid
graph TD
    ConfigFile["YAML Config File"] -->|"Specifies"| LLMConfig["LLM Configuration"]
    
    LLMConfig -->|"Registers"| LLMRegistry["llm_registry"]
    
    LLMRegistry -->|"Creates"| LLMInstance["OpenAIChat Instance"]
    
    LLMInstance -->|"Manages"| APIConnections["API Connections"]
    
    APIConnections -->|"OpenAI"| OpenAIAPI["OpenAI API"]
    APIConnections -->|"Azure"| AzureAPI["Azure OpenAI API"]
    APIConnections -->|"Local"| LocalLLM["FSChat LocalLLM"]
    APIConnections -->|"vLLM"| VLLMAPI["vLLM API"]
    
    LLMInstance -->|"Used by"| Agent["BaseAgent.step()"]
    
    subgraph "Token Management"
        LLMInstance -->|"Tracks"| TokenUsage["Token Usage"]
        TokenUsage -->|"Counts"| TokenCounter["count_message_tokens()"]
    end
```

Sources: [agentverse/llms/openai.py:147-481](), [agentverse/llms/__init__.py:1-41]()

## Example Configuration Structure

A typical AgentVerse configuration file looks like this:

```yaml
environment:
  env_type: basic
  max_turns: 10
  rule:
    order:
      type: sequential
    visibility:
      type: all
    selector:
      type: basic
    updater:
      type: basic
    describer:
      type: basic

agents:
  - agent_type: conversation
    name: Professor
    role_description: "You are a professor teaching an NLP class."
    memory: 
      memory_type: chat_history
    llm:
      llm_type: gpt-3.5-turbo
      model: gpt-3.5-turbo
      temperature: 0.7
      max_tokens: 1000
  
  - agent_type: conversation
    name: Student1
    role_description: "You are a student in an NLP class."
    # ... more agent configurations
```

Sources: [README.md:273-396]()

## Next Steps

Now that you've run your first examples with AgentVerse, you can:

1. Explore more simulation examples in `agentverse/tasks/simulation/`
2. Try more complex task-solving scenarios in `agentverse/tasks/tasksolving/`
3. Experiment with different LLM backends (OpenAI, Azure, local models)
4. Create custom environments by defining new configuration files

For more detailed documentation on specific components, refer to:
- [Task-Solving Framework](#3) for collaborative problem-solving
- [Simulation Framework](#4) for multi-agent interaction scenarios
- [LLM Integration](#2.6) for language model configuration
- [Advanced Topics](#6) for tool integration and local models

Sources: [README.md:398-404](), [README.md:209-236]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/initialization.py](agentverse/initialization.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)

</details>



The Core Architecture section outlines the fundamental design and structure of the AgentVerse framework. This document explains how the system is organized, the key components that make it up, and the patterns used throughout the codebase.

For information on how to use the framework, see [Overview](#1) and [Quickstart Guide](#1.2). For detailed information about specific subsystems, refer to the dedicated pages: [Registry System](#2.1), [Agent System](#2.2), [Environment System](#2.3), [Memory System](#2.4), and [LLM Integration](#2.6).

## High-Level Architecture Overview

AgentVerse is built around two main execution paths: Simulation and Task-Solving, both sharing the same foundational components but serving different purposes:

1. **Simulation Framework**: Enables multi-agent interaction scenarios where agents engage in conversations and interactions in simulated environments.

2. **Task-Solving Framework**: Facilitates collaborative problem-solving with multiple agents working together to solve complex tasks.

The diagram below illustrates the key components and their relationships:

```mermaid
graph TD
    subgraph "Core Architecture"
        Registry["Registry System"] --> Init["Initialization System"]
        Init --> Components["Component Creation"]
        Components --> |Creates| Agent["Agents"]
        Components --> |Creates| Env["Environments"]
        Components --> |Creates| Mem["Memory"]
        Components --> |Creates| LLM["Language Models"]
        
        Agent --> |Uses| LLM
        Agent --> |Uses| Mem
        Agent --> |Uses| Parser["Output Parsers"]
        
        Env --> |Contains| Agent
        Env --> |Applies| Rules["Environment Rules"]
        
        subgraph "Execution Paths"
            Simulation["Simulation Framework"]
            TaskSolving["Task-Solving Framework"]
        end
        
        Env --> Simulation
        Env --> TaskSolving
    end
```

Sources: [agentverse/initialization.py:1-122](), [agentverse/simulation.py:1-61](), [agentverse/tasksolving.py:1-92]()

## Registry Pattern

A central architectural pattern in AgentVerse is the Registry pattern, which enables dynamic component management and extensibility. Each component type has a dedicated registry that acts as a factory for building component instances.

```mermaid
classDiagram
    class Registry {
        +name: str
        +register(name: str, cls: Type)
        +build(name: str, **kwargs): Object
    }
    
    Registry -- agent_registry
    Registry -- env_registry
    Registry -- llm_registry
    Registry -- memory_registry
    Registry -- output_parser_registry
    Registry -- memory_manipulator_registry
    
    agent_registry --> BaseAgent
    env_registry --> BaseEnvironment
    llm_registry --> BaseLLM
    memory_registry --> BaseMemory
    output_parser_registry --> OutputParser
    memory_manipulator_registry --> BaseMemoryManipulator
```

Each registry is responsible for maintaining a mapping of component names to their implementations, allowing the system to instantiate components dynamically based on configuration.

Sources: [agentverse/agents/__init__.py:1-22](), [agentverse/environments/__init__.py:1-19]()

## Component Initialization Flow

The initialization system is responsible for dynamically creating and configuring all components based on YAML configuration files. The flow is as follows:

```mermaid
sequenceDiagram
    participant User
    participant YAML as "YAML Config"
    participant Init as "Initialization System"
    participant Registries as "Component Registries"
    participant Instances as "Component Instances"
    
    User->>YAML: Creates configuration
    YAML->>Init: Loaded via prepare_task_config()
    Init->>Registries: Requests component creation
    Registries->>Instances: Instantiates components
    Init->>Instances: Configures components
    Instances->>User: Ready-to-use environment
```

The `initialization.py` module provides functions to load different components:
- `load_llm()`: Creates LLM instances
- `load_memory()`: Creates memory instances
- `load_memory_manipulator()`: Creates memory manipulator instances
- `load_environment()`: Creates environment instances
- `load_agent()`: Creates agent instances

Sources: [agentverse/initialization.py:29-67]()

## Agent Architecture

Agents are the core actors in the system that interact with environments and perform tasks. The agent architecture follows a class hierarchy with a common base class and specialized implementations:

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step(): Message
        +astep(): Message
        +reset(): void
        +add_message_to_memory(messages): void
    }
    
    BaseAgent <|-- "SimulationAgent"
    BaseAgent <|-- "TaskSolvingAgent"
    
    SimulationAgent <|-- "ConversationAgent"
    SimulationAgent <|-- "ToolAgent"
    SimulationAgent <|-- "ReflectionAgent"
    SimulationAgent <|-- "PrisonerAgent"
    SimulationAgent <|-- "PoliceAgent"
    
    TaskSolvingAgent <|-- "RoleAssignerAgent"
    TaskSolvingAgent <|-- "CriticAgent"
    TaskSolvingAgent <|-- "EvaluatorAgent"
    TaskSolvingAgent <|-- "SolverAgent"
    TaskSolvingAgent <|-- "ManagerAgent"
    TaskSolvingAgent <|-- "ExecutorAgent"
```

The `BaseAgent` provides common functionality required by all agents:
- Language model integration (`llm`)
- Memory management (`memory` and `memory_manipulator`)
- Output parsing (`output_parser`)
- Message handling and response generation

Sources: [agentverse/agents/base.py:1-117](), [agentverse/agents/__init__.py:1-22]()

## Environment Architecture

Environments provide the context in which agents operate. They control agent interactions, apply rules, and manage the overall simulation or task-solving process:

```mermaid
classDiagram
    class BaseEnvironment {
        +agents: List[BaseAgent]
        +rule: BaseRule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +rule_params: Dict
        +step(): List[Message]
        +reset(): void
        +report_metrics(): void
        +is_done(): bool
    }
    
    BaseEnvironment <|-- "SimulationEnvironments"
    BaseEnvironment <|-- "TaskSolvingEnvironments"
    
    SimulationEnvironments <|-- "BasicEnvironment(Sim)"
    SimulationEnvironments <|-- "ReflectionEnvironment"
    SimulationEnvironments <|-- "PokemonEnvironment"
    SimulationEnvironments <|-- "PrisonerDilemmaEnvironment"
    SimulationEnvironments <|-- "SdeTeamEnvironment"
    
    TaskSolvingEnvironments <|-- "BasicEnvironment(Task)"
    
    class BaseRule {
    }
    
    BaseRule <|-- "SimulationRule"
    BaseRule <|-- "TasksolvingRule"
    
    BaseEnvironment --> BaseRule
```

Each environment:
- Contains a collection of agents
- Applies rules that govern agent interactions
- Manages the simulation or task-solving process through steps
- Tracks the progress of the simulation or task

The rules system within environments controls:
- How agents are ordered and selected to act
- What information agents can see (visibility)
- How the environment state is updated after agent actions
- How the environment is described to agents

Sources: [agentverse/environments/base.py:1-59](), [agentverse/environments/tasksolving_env/basic.py:1-145](), [agentverse/environments/tasksolving_env/rules/base.py:1-182]()

## Rules System

The rules system is a crucial part of the environment architecture that governs how agents interact and how the environment evolves:

```mermaid
graph TD
    subgraph "Rules System"
        BaseRule["BaseRule"]
        TasksolvingRule["TasksolvingRule"]
        SimulationRule["SimulationRule"]
        
        BaseRule --> SimulationRule
        BaseRule --> TasksolvingRule
        
        TasksolvingRule --> RoleAssigner["RoleAssigner"]
        TasksolvingRule --> DecisionMaker["DecisionMaker"]
        TasksolvingRule --> Executor["Executor"]
        TasksolvingRule --> Evaluator["Evaluator"]
    end
```

For task-solving environments, the rules system comprises four main components:
1. **RoleAssigner**: Assigns roles to agents based on the task
2. **DecisionMaker**: Facilitates the decision-making process among agents
3. **Executor**: Executes the final solution produced by agents
4. **Evaluator**: Evaluates the quality of the solution and execution

For simulation environments, the rules govern:
1. **Describer**: How the environment is described to agents
2. **Order**: The order in which agents act
3. **Selector**: Which agents are selected to act
4. **Updater**: How the environment state is updated
5. **Visibility**: What information agents can see

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-182]()

## Memory System

The memory system allows agents to store and retrieve information, enabling them to maintain context across interactions:

```mermaid
classDiagram
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string(): str
        +reset()
    }
    
    BaseMemory <|-- ChatHistoryMemory
    BaseMemory <|-- SummaryMemory
    BaseMemory <|-- SdeTeamMemory
    BaseMemory <|-- VectorStoreMemory
    
    class ChatHistoryMemory {
        -messages: List[Message]
        -summary: str
        +add_message(messages: List[Message])
        +to_string(add_sender_prefix: bool): str
        +to_messages(my_name: str, start_index: int): List[dict]
        +reset()
        +trim_messages(current_message_chain, model, history)
        +update_running_summary(new_events, model, max_summary_length)
    }
    
    class SummaryMemory {
        -llm: BaseLLM
        -messages: List[Message]
        -buffer: str
        -recursive: bool
        -prompt_template: str
        +add_message(messages: List[Message])
        +to_string(): str
        +reset()
        -update_buffer(new_message: str)
    }
    
    class Message {
        +content: str
        +sender: str
        +receiver: str
    }
    
    BaseAgent --> BaseMemory: has
    BaseMemory --> Message: stores
```

Different memory implementations provide various strategies for storing and retrieving agent interactions:
- **ChatHistoryMemory**: Stores a raw history of messages
- **SummaryMemory**: Maintains a summary of past interactions
- **SdeTeamMemory**: Specialized for software development team simulations
- **VectorStoreMemory**: Enables semantic retrieval using vector embeddings

Sources: [agentverse/agents/base.py:25-26]()

## Execution Flows

AgentVerse supports two main execution flows:

### Simulation Flow

```mermaid
sequenceDiagram
    participant User
    participant Simulation
    participant Environment
    participant Agents
    
    User->>Simulation: create(task_config)
    Simulation->>Environment: initialize
    Environment->>Agents: initialize
    
    loop Until environment is done
        User->>Simulation: run() or next()
        Simulation->>Environment: step()
        Environment->>Agents: step()
        Agents->>Environment: return messages
        Environment->>Simulation: return messages
        Simulation->>User: return messages
    end
```

Sources: [agentverse/simulation.py:14-61]()

### Task-Solving Flow

```mermaid
sequenceDiagram
    participant User
    participant TaskSolving
    participant Environment
    participant Agents
    
    User->>TaskSolving: create(task_config)
    TaskSolving->>Environment: initialize
    Environment->>Agents: initialize
    
    loop Until environment is done or success
        User->>TaskSolving: run()
        TaskSolving->>Environment: step(advice, previous_plan)
        
        Environment->>Agents: role_assign()
        Agents->>Environment: return roles
        
        Environment->>Agents: decision_making()
        Agents->>Environment: return plan
        
        Environment->>Agents: execute()
        Agents->>Environment: return result
        
        Environment->>Agents: evaluate()
        Agents->>Environment: return score and advice
        
        Environment->>TaskSolving: return result, advice, plan, logs, success
        TaskSolving->>User: return plan, result, logs
    end
```

Sources: [agentverse/tasksolving.py:16-92](), [agentverse/environments/tasksolving_env/basic.py:45-109]()

## Configuration System

The configuration system uses YAML files to define agent properties, environment settings, and other parameters:

```mermaid
graph TD
    Config["YAML Configuration"] --> |Loaded by| PrepareConfig["prepare_task_config()"]
    PrepareConfig --> AgentConfig["Agent Configurations"]
    PrepareConfig --> EnvConfig["Environment Configuration"]
    
    AgentConfig --> |Creates| Agents["Agent Instances"]
    AgentConfig --> |Configures| LLM["LLM Instances"]
    AgentConfig --> |Configures| Memory["Memory Instances"]
    AgentConfig --> |Configures| OutputParser["Output Parser Instances"]
    
    EnvConfig --> |Creates| Environment["Environment Instance"]
    
    Agents --> Environment
```

The `prepare_task_config()` function in `initialization.py` is responsible for loading and processing the configuration files. It:
1. Loads the YAML configuration
2. Processes agent configurations (memory, LLM, tools, output parser)
3. Configures the environment
4. Returns the complete task configuration

Sources: [agentverse/initialization.py:70-121]()

## Summary

The AgentVerse Core Architecture provides a flexible framework for deploying multiple LLM-based agents in various applications. Its key components:

1. **Registry System**: Enables dynamic component management and extensibility
2. **Agent System**: Provides a hierarchy of agents for different purposes
3. **Environment System**: Controls agent interactions and applies rules
4. **Memory System**: Enables agents to maintain context across interactions
5. **Rules System**: Governs how agents interact and how the environment evolves
6. **Configuration System**: Allows easy configuration of all components

This architecture supports two main execution paths:
- **Simulation Framework**: For multi-agent interaction scenarios
- **Task-Solving Framework**: For collaborative problem-solving

For more details on specific components, refer to the dedicated pages: [Registry System](#2.1), [Agent System](#2.2), [Environment System](#2.3), [Memory System](#2.4), and [LLM Integration](#2.6).

---

# Page: Registry System

# Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/initialization.py](agentverse/initialization.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)

</details>



The Registry System in AgentVerse provides a centralized mechanism for dynamic component management and instantiation. It follows the factory pattern design principle, enabling extensibility by allowing new components to be registered and created without modifying existing code. This page documents the registry architecture, available registries, and how they're used throughout the framework.

For information about specific components managed by registries, see [Agent System](#2.2), [Environment System](#2.3), and [Memory System](#2.4).

## Registry Architecture

The Registry System is built around a core `Registry` class that maintains a mapping between component types (identified by strings) and their corresponding classes. This pattern allows the framework to instantiate components dynamically at runtime based on configuration.

```mermaid
classDiagram
    class Registry {
        -name: str
        -registry_dict: Dict[str, Type]
        +register(name: str) -> Callable
        +build(name: str, **kwargs) -> Object
        +get(name: str) -> Type
        +contains(name: str) -> bool
    }

    Registry -- "registers" Component
    
    class Component {
        +__init__(**kwargs)
    }
    
    Component <|-- Agent
    Component <|-- Environment 
    Component <|-- LLM
    Component <|-- Memory
    Component <|-- OutputParser
    Component <|-- MemoryManipulator
    
    Agent <|-- ConversationAgent
    Agent <|-- ToolAgent
    Environment <|-- BasicEnvironment
    Environment <|-- ReflectionEnvironment
    LLM <|-- OpenAIChat
    LLM <|-- LocalLLM
```

Sources: [agentverse/agents/__init__.py:1-22](), [agentverse/environments/__init__.py:1-19]()

The Registry pattern works through these key operations:

1. **Registration**: Components are registered with a specific registry, associating a string name with a class
2. **Building**: The registry's `build` method creates instances of components by name, passing additional parameters

## Available Registries

AgentVerse employs multiple registries to manage different types of components:

| Registry | Variable Name | Purpose | Located In |
|----------|--------------|---------|------------|
| Agent Registry | `agent_registry` | Manages agent implementations | `agentverse/agents/__init__.py` |
| Environment Registry | `env_registry` | Manages environment implementations | `agentverse/environments/__init__.py` |
| LLM Registry | `llm_registry` | Manages language model integrations | `agentverse/llms` |
| Memory Registry | `memory_registry` | Manages memory implementations | `agentverse/memory` |
| Output Parser Registry | `output_parser_registry` | Manages output parsing implementations | `agentverse/output_parser` |
| Memory Manipulator Registry | `memory_manipulator_registry` | Manages memory manipulator implementations | `agentverse/memory_manipulator` |

Sources: [agentverse/initialization.py:16-24](), [agentverse/agents/__init__.py:1-5](), [agentverse/environments/__init__.py:1-6]()

## Registry Usage Flow

The Registry System is central to AgentVerse's initialization process, where it dynamically creates components based on configuration files.

```mermaid
flowchart TD
    subgraph "Component Initialization Flow"
        config["Configuration File\n(YAML)"] --> initialization["Initialization Process"]
        initialization --> load_functions["Component Loading Functions"]
        
        subgraph "Loading Functions"
            load_functions --> load_llm["load_llm()"]
            load_functions --> load_memory["load_memory()"]
            load_functions --> load_memory_manipulator["load_memory_manipulator()"]
            load_functions --> load_environment["load_environment()"]
            load_functions --> load_agent["load_agent()"]
        end
        
        subgraph "Registries"
            load_llm --> llm_registry["llm_registry.build()"]
            load_memory --> memory_registry["memory_registry.build()"]
            load_memory_manipulator --> memory_manipulator_registry["memory_manipulator_registry.build()"]
            load_environment --> env_registry["env_registry.build()"]
            load_agent --> agent_registry["agent_registry.build()"]
        end
        
        subgraph "Component Instances"
            llm_registry --> llm_instance["LLM Instance"]
            memory_registry --> memory_instance["Memory Instance"]
            memory_manipulator_registry --> manipulator_instance["Memory Manipulator Instance"]
            env_registry --> environment_instance["Environment Instance"]
            agent_registry --> agent_instance["Agent Instance"]
        end
    end
```

Sources: [agentverse/initialization.py:29-67]()

## Registry in Code

The initialization process uses registry `build` methods to instantiate components based on their type string and additional configuration parameters:

```python
# Example from initialization.py
def load_llm(llm_config: Dict):
    llm_type = llm_config.pop("llm_type", "text-davinci-003")
    return llm_registry.build(llm_type, **llm_config)

def load_agent(agent_config: Dict) -> BaseAgent:
    agent_type = agent_config.pop("agent_type", "conversation")
    agent = agent_registry.build(agent_type, **agent_config)
    return agent
```

Sources: [agentverse/initialization.py:29-33](), [agentverse/initialization.py:64-67]()

Each loading function follows a similar pattern:
1. Extract the component type from the configuration (with a default value)
2. Remove the type from the configuration dictionary
3. Call the appropriate registry's `build` method with the type and remaining configuration

## Registry and Component Registration

Components are registered with their respective registries using a decorator pattern. For example, agents are registered with the `agent_registry`:

```mermaid
graph TD
    subgraph "AgentVerse Component Registration"
        Registry["Registry Class"] --> |"is instantiated as"| agent_registry["agent_registry"]
        
        agent_registry --> |"registers"| BaseAgent["BaseAgent"]
        
        BaseAgent --> |"parent of"| SimulationAgent["SimulationAgent"]
        BaseAgent --> |"parent of"| TasksolvingAgent["TasksolvingAgent"]
        
        SimulationAgent --> |"parent of"| ConversationAgent["ConversationAgent"]
        SimulationAgent --> |"parent of"| ToolAgent["ToolAgent"]
        SimulationAgent --> |"parent of"| ReflectionAgent["ReflectionAgent"]
        
        TasksolvingAgent --> |"parent of"| RoleAssignerAgent["RoleAssignerAgent"]
        TasksolvingAgent --> |"parent of"| CriticAgent["CriticAgent"]
        TasksolvingAgent --> |"parent of"| SolverAgent["SolverAgent"]
        
        agent_registry --> |"used in"| load_agent["load_agent() function"]
        load_agent --> |"creates"| AgentInstance["Agent Instance"]
    end
```

Sources: [agentverse/agents/__init__.py:1-22]()

## Registry System in Task Preparation

The Registry System is particularly important during task preparation, where it orchestrates the creation of all components needed for a task:

```mermaid
flowchart TD
    subgraph "Task Configuration Process"
        config_file["Task config.yaml"] --> prepare_task_config["prepare_task_config()"]
        
        prepare_task_config --> |"for each agent"| agent_config["Agent Configuration"]
        
        agent_config --> load_memory["load_memory()"]
        agent_config --> load_llm["load_llm()"]
        agent_config --> load_memory_manipulator["load_memory_manipulator()"]
        agent_config --> load_tools["load_tools()"]
        agent_config --> build_output_parser["output_parser_registry.build()"]
        
        load_memory --> memory_registry["memory_registry.build()"]
        load_llm --> llm_registry["llm_registry.build()"]
        load_memory_manipulator --> memory_manipulator_registry["memory_manipulator_registry.build()"]
        build_output_parser --> output_parser_registry["output_parser_registry.build()"]
        
        prepare_task_config --> task_config["Complete Task Configuration"]
    end
```

Sources: [agentverse/initialization.py:70-121]()

## Extending AgentVerse with New Components

The Registry System makes AgentVerse highly extensible. To add a new component:

1. Create a new class that inherits from the appropriate base class
2. Register the class with the appropriate registry
3. Use it in configuration by specifying its registered name

For example, a new agent would inherit from `BaseAgent` and be registered with `agent_registry`.

Sources: [agentverse/agents/__init__.py:1-22]()

## Summary

The Registry System is a fundamental architectural pattern in AgentVerse that enables:

- **Dynamic component creation**: Components are instantiated at runtime based on configuration
- **Extensibility**: New components can be added without modifying existing code
- **Decoupling**: Component users don't need to know the concrete implementations
- **Configuration-driven architecture**: System behavior can be modified through configuration files

This pattern is used consistently across all major component types in AgentVerse, creating a uniform approach to component management and instantiation.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/memory/base.py](agentverse/memory/base.py)
- [agentverse/memory/summary.py](agentverse/memory/summary.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)

</details>



This page documents the Agent System within AgentVerse, which provides the foundational architecture for creating, configuring, and using LLM-based agents. The Agent System defines how agents function, their structure, and how they interact with other components. For information about how agents operate within environments, see [Environment System](#2.3), and for agent memory management, see [Memory System](#2.4).

## Overview of Agent Architecture

The Agent System in AgentVerse follows a hierarchical architecture with a base class that defines common functionality and specialized subclasses for different purposes. All agents leverage language models (LLMs) to generate responses based on prompts, maintain memory of interactions, and process inputs and outputs according to their specific roles.

```mermaid
classDiagram
    class "BaseAgent" {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step(env_description: str): Message
        +astep(env_description: str): Message
        +reset(): None
        +add_message_to_memory(messages): None
    }

    "BaseAgent" <|-- "SimulationAgent"
    "BaseAgent" <|-- "TaskSolvingAgent"
    
    "SimulationAgent" <|-- "ConversationAgent"
    "SimulationAgent" <|-- "ToolAgent"
    "SimulationAgent" <|-- "ReflectionAgent"
    "SimulationAgent" <|-- "PrisonerAgent"
    "SimulationAgent" <|-- "PoliceAgent"
    
    "TaskSolvingAgent" <|-- "RoleAssignerAgent"
    "TaskSolvingAgent" <|-- "CriticAgent"
    "TaskSolvingAgent" <|-- "EvaluatorAgent"
    "TaskSolvingAgent" <|-- "SolverAgent"
    "TaskSolvingAgent" <|-- "ManagerAgent"
    "TaskSolvingAgent" <|-- "ExecutorAgent"
```

Sources: [agentverse/agents/base.py:17-52](), [agentverse/agents/__init__.py:7-21]()

## Base Agent Structure

All agents in AgentVerse inherit from the `BaseAgent` class, which provides core functionality and defines the interface that all agents must implement.

### Key Properties of BaseAgent

| Property | Type | Description |
|----------|------|-------------|
| `name` | str | Identifier for the agent |
| `llm` | BaseLLM | Language model used by the agent |
| `output_parser` | OutputParser | Parser for converting LLM outputs to structured formats |
| `prepend_prompt_template` | str | Template text to add before the main prompt |
| `append_prompt_template` | str | Template text to add after the main prompt |
| `prompt_template` | str | Main prompt template defining agent behavior |
| `role_description` | str | Description of the agent's role |
| `memory` | BaseMemory | System for storing agent interaction history |
| `memory_manipulator` | BaseMemoryManipulator | Controls how memory is modified |
| `max_retry` | int | Maximum retry attempts for failures |
| `receiver` | Set[str] | Set of agent names this agent can send messages to |

Sources: [agentverse/agents/base.py:17-31]()

### Abstract Methods

The `BaseAgent` defines several abstract methods that all agent implementations must provide:

```
step(env_description: str) -> Message
```
Gets one step response from the agent based on the current state and environment description.

```
astep(env_description: str) -> Message
```
Asynchronous version of step for parallel processing.

```
reset() -> None
```
Resets the agent to its initial state.

```
add_message_to_memory(messages: List[Message]) -> None
```
Adds new messages to the agent's memory.

Sources: [agentverse/agents/base.py:33-51]()

### Utility Methods

`BaseAgent` also provides utility methods that handle common tasks:

- `get_spend()`: Returns the cost spent on LLM calls
- `get_spend_formatted()`: Returns formatted cost for display
- `get_all_prompts()`: Assembles complete prompts with templates
- `get_receiver()`, `set_receiver()`, `add_receiver()`, `remove_receiver()`: Manage message recipients

Sources: [agentverse/agents/base.py:53-116]()

## Agent Types

AgentVerse defines two primary categories of agents, each serving different purposes:

### 1. Simulation Agents

Simulation agents are designed for interactive scenarios where multiple agents communicate with each other in simulated environments. These agents focus on maintaining conversations and interactions.

Types of Simulation Agents:
- `ConversationAgent`: Basic agent for conversational interactions
- `ToolAgent`: Agent capable of using tools to perform actions
- `ReflectionAgent`: Agent with ability to reflect on its own reasoning
- `PrisonerAgent` and `PoliceAgent`: Specialized agents for prisoner's dilemma simulations

Sources: [agentverse/agents/__init__.py:8-14](), [agentverse/simulation.py:14-61]()

### 2. Task-Solving Agents

Task-solving agents collaborate to solve specific problems through structured processes. These agents follow a task-solving framework with defined roles.

Types of Task-Solving Agents:
- `RoleAssignerAgent`: Assigns roles to other agents
- `CriticAgent`: Evaluates and criticizes solutions
- `EvaluatorAgent`: Assesses the quality of solutions
- `SolverAgent`: Generates solutions to problems
- `ManagerAgent`: Coordinates the task-solving process
- `ExecutorAgent`: Executes solutions or actions

Sources: [agentverse/agents/__init__.py:16-21](), [agentverse/utils.py:30-51](), [agentverse/tasksolving.py:16-92]()

## Agent Components and Integration

Agents integrate with several other components of the AgentVerse system. The diagram below illustrates the key components and their relationships:

```mermaid
graph TD
    subgraph "Agent"
        AgentCore["BaseAgent"]
        Prompt["Prompt Templates"]
        RoleDesc["Role Description"]
    end
    
    subgraph "External Systems"
        LLM["Language Model"] 
        MemSys["Memory System"]
        OutParser["Output Parser"]
        MemManip["Memory Manipulator"]
    end
    
    AgentCore --> |uses| LLM
    AgentCore --> |stores data in| MemSys
    AgentCore --> |processes output with| OutParser
    AgentCore --> |manipulates memory with| MemManip
    Prompt --> |shapes| AgentCore
    RoleDesc --> |defines| AgentCore
    
    subgraph "Environment"
        Rules["Environment Rules"]
        EnvDesc["Environment Description"]
    end
    
    EnvDesc --> |input to| AgentCore
    AgentCore --> |follows| Rules
    
    Message[/"Message Exchange"/] --> |input to| AgentCore
    AgentCore --> |produces| Message
```

Sources: [agentverse/agents/base.py:17-31](), [agentverse/environments/base.py:16-37]()

## Agent Registration and Initialization

AgentVerse uses a registry pattern to manage agent implementations. This approach allows for dynamic instantiation and extension of agent types.

```mermaid
flowchart TD
    subgraph "Registry System"
        Registry["agent_registry"]
    end
    
    subgraph "Agent Classes"
        BaseAgent["BaseAgent"]
        SimAgent["SimulationAgent"]
        TaskAgent["TaskSolvingAgent"]
        ConvAgent["ConversationAgent"]
        ToolAgent["ToolAgent"]
        ReflectionAgent["ReflectionAgent"]
    end
    
    Registry --> |registers| BaseAgent
    BaseAgent --> SimAgent
    BaseAgent --> TaskAgent
    SimAgent --> ConvAgent
    SimAgent --> ToolAgent
    SimAgent --> ReflectionAgent
    
    Config["Agent Configuration"] --> |used to build| Registry
    Registry --> |creates| Instance["Agent Instance"]
    
    LLMConfig["LLM Configuration"] --> Instance
    MemoryConfig["Memory Configuration"] --> Instance
    PromptConfig["Prompt Configuration"] --> Instance
```

Agents are registered in the `agent_registry` and instantiated based on configuration files or parameters.

Sources: [agentverse/agents/__init__.py:1-22](), [agentverse/registry.py]()

## Agent Workflow in Different Contexts

The way agents operate differs between simulation and task-solving contexts:

### Simulation Workflow

```mermaid
sequenceDiagram
    participant SimEnv as "Simulation Environment"
    participant Agent1 as "Agent 1"
    participant Agent2 as "Agent 2"
    participant LLM as "Language Model"
    
    SimEnv->>Agent1: Provide environment description
    Agent1->>Agent1: Retrieve memory
    Agent1->>LLM: Generate response using prompt templates
    LLM->>Agent1: Return generated content
    Agent1->>Agent1: Parse output
    Agent1->>SimEnv: Send message
    SimEnv->>Agent2: Forward message
    Agent2->>Agent2: Add message to memory
    
    SimEnv->>Agent2: Provide environment description
    Agent2->>Agent2: Retrieve memory
    Agent2->>LLM: Generate response using prompt templates
    LLM->>Agent2: Return generated content
    Agent2->>Agent2: Parse output
    Agent2->>SimEnv: Send message
    SimEnv->>Agent1: Forward message
    Agent1->>Agent1: Add message to memory
```

Sources: [agentverse/simulation.py:14-61]()

### Task-Solving Workflow

```mermaid
sequenceDiagram
    participant TaskEnv as "Task Environment"
    participant RoleAssigner as "RoleAssignerAgent"
    participant Solver as "SolverAgent" 
    participant Critic as "CriticAgent"
    participant Executor as "ExecutorAgent"
    participant Evaluator as "EvaluatorAgent"
    
    TaskEnv->>RoleAssigner: Assign roles for the task
    RoleAssigner->>Solver: Assign solving role
    RoleAssigner->>Critic: Assign critic role
    
    TaskEnv->>Solver: Present task description
    Solver->>Solver: Generate solution plan
    Solver->>TaskEnv: Submit solution
    
    TaskEnv->>Critic: Review solution
    Critic->>Critic: Analyze solution
    Critic->>TaskEnv: Provide feedback
    
    TaskEnv->>Solver: Revise based on feedback
    Solver->>TaskEnv: Submit final solution
    
    TaskEnv->>Executor: Execute solution
    Executor->>TaskEnv: Return execution results
    
    TaskEnv->>Evaluator: Evaluate results
    Evaluator->>TaskEnv: Provide evaluation and advice
```

Sources: [agentverse/tasksolving.py:16-92](), [agentverse/environments/tasksolving_env/rules/base.py:28-181]()

## Creating Custom Agents

To create a custom agent, you need to:

1. Extend either `SimulationAgent` or `TaskSolvingAgent` base class
2. Implement the required abstract methods
3. Register your agent with the `agent_registry`

Basic structure for a custom agent:

```python
from agentverse.agents import BaseAgent, agent_registry

@agent_registry.register("my_custom_agent")
class MyCustomAgent(BaseAgent):
    def step(self, env_description: str = "") -> Message:
        # Implementation
        
    def astep(self, env_description: str = "") -> Message:
        # Async implementation
        
    def reset(self) -> None:
        # Reset logic
        
    def add_message_to_memory(self, messages: List[Message]) -> None:
        # Memory handling
```

Custom agents can then be instantiated through the registry system and configuration files.

Sources: [agentverse/agents/__init__.py:1-22](), [agentverse/agents/base.py:17-117]()

## Agent Usage in Simulation and Task-Solving

The `Simulation` and `TaskSolving` classes represent the two primary ways agents are utilized in AgentVerse:

### Simulation Usage

```python
simulation = Simulation.from_task("custom_simulation", tasks_dir="path/to/tasks")
simulation.run()  # Run the full simulation
```

The simulation loads agent configurations from a task directory and orchestrates their interactions.

Sources: [agentverse/simulation.py:14-61]()

### Task-Solving Usage

```python
task_solver = TaskSolving.from_task("problem_solving", tasks_dir="path/to/tasks")
solution, result, logs = task_solver.run()  # Run the task-solving process
```

The task solver loads specialized agents and manages their collaboration to solve a specified problem.

Sources: [agentverse/tasksolving.py:16-92](), [agentverse/environments/tasksolving_env/basic.py:18-145]()

## Conclusion

The Agent System forms the core of AgentVerse's functionality, providing a flexible framework for creating intelligent agents that can engage in complex simulations or collaborative problem-solving. By extending the base agent classes and configuring them appropriately, users can create a wide variety of agent behaviors tailored to specific use cases.

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/__init__.py](agentverse/__init__.py)
- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/agents/tasksolving_agent/__init__.py](agentverse/agents/tasksolving_agent/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/simulation_env/basic.py](agentverse/environments/simulation_env/basic.py)
- [agentverse/environments/simulation_env/prisoner_dilemma.py](agentverse/environments/simulation_env/prisoner_dilemma.py)
- [agentverse/environments/simulation_env/reflection.py](agentverse/environments/simulation_env/reflection.py)
- [agentverse/environments/simulation_env/rules/__init__.py](agentverse/environments/simulation_env/rules/__init__.py)
- [agentverse/environments/simulation_env/rules/base.py](agentverse/environments/simulation_env/rules/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/message.py](agentverse/message.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)

</details>



The Environment System is a core component of AgentVerse that orchestrates interactions between agents, defines the rules for these interactions, and manages the overall simulation or task-solving workflow. This system bridges agent behaviors with the broader application context and determines how information flows between agents. For information about the agents themselves, see the [Agent System](2.2), and for information about how agents store knowledge, see the [Memory System](2.4).

## Environment Architecture Overview

The Environment System in AgentVerse follows a modular design that separates environment behavior from agent implementation. Environments are broadly categorized into two types: Simulation Environments (for multi-agent interaction scenarios) and Task-Solving Environments (for collaborative problem-solving).

```mermaid
classDiagram
    BaseEnvironment <|-- "Simulation Environments"
    BaseEnvironment <|-- "Task-Solving Environments"
    
    "Simulation Environments" <|-- BasicEnvironment
    "Simulation Environments" <|-- ReflectionEnvironment
    "Simulation Environments" <|-- PokemonEnvironment
    "Simulation Environments" <|-- PrisonerDilemmaEnvironment
    "Simulation Environments" <|-- SdeTeamEnvironment
    
    "Task-Solving Environments" <|-- TaskBasicEnvironment
    
    BaseEnvironment o-- "1" BaseRule : "contains"
    BaseEnvironment o-- "*" BaseAgent : "manages"
    BaseEnvironment o-- "*" Message : "processes"
    
    class BaseEnvironment {
      +agents: List[BaseAgent]
      +rule: BaseRule
      +max_turns: int
      +cnt_turn: int
      +last_messages: List[Message]
      +rule_params: Dict
      +step() List[Message]
      +reset()
      +is_done() bool
      +report_metrics()
    }
    
    class BaseRule {
    }
    
    class "Simulation Environments" {
      +rule: SimulationRule
    }
    
    class "Task-Solving Environments" {
      +rule: TasksolvingRule
      +task_description: str
    }
```

Sources: [agentverse/environments/base.py:20-59](), [agentverse/environments/__init__.py:8-19]()

### BaseEnvironment

The `BaseEnvironment` class is the foundation of all environments in AgentVerse. It defines the core functionality that all environments must implement:

- `step()`: Executes one interaction cycle in the environment
- `reset()`: Resets the environment to its initial state 
- `is_done()`: Determines if the environment has reached its termination condition
- `report_metrics()`: Reports performance metrics (e.g., costs incurred)

Key attributes of the `BaseEnvironment` class:

| Attribute | Type | Description |
|-----------|------|-------------|
| `agents` | List[BaseAgent] | The agents participating in the environment |
| `rule` | BaseRule | The rule governing agent interactions |
| `max_turns` | int | Maximum number of interaction cycles |
| `cnt_turn` | int | Current turn/cycle counter |
| `last_messages` | List[Message] | Messages from the previous step |
| `rule_params` | Dict | Additional parameters for rules |

Sources: [agentverse/environments/base.py:20-59]()

### Environment Registry

AgentVerse uses a registry pattern to manage environments, allowing for dynamic component creation and configuration. The environment registry is initialized in `agentverse/environments/__init__.py`:

```python
env_registry = Registry(name="EnvironmentRegistry")
```

This registry enables the loading of environments by name in configuration files, making the system extensible and modular.

Sources: [agentverse/environments/__init__.py:5]()

## Simulation Environments

Simulation environments focus on simulating interactions between multiple agents in various scenarios like conversations, games, and multi-agent systems.

### The SimulationRule System

Simulation environments use `SimulationRule` which divides environment behavior into five modular components:

```mermaid
graph TD
    subgraph "SimulationRule Components"
        Order[/"Order"\] --> |"Determines speaking<br>sequence"| NextAgent["get_next_agent_idx()"]
        Visibility[/"Visibility"\] --> |"Controls information<br>access"| VisibleAgents["update_visible_agents()"]
        Selector[/"Selector"\] --> |"Filters generated<br>messages"| MessageSelection["select_message()"]
        Updater[/"Updater"\] --> |"Updates agent<br>memories"| MemoryUpdate["update_memory()"]
        Describer[/"Describer"\] --> |"Generates environment<br>descriptions"| EnvDesc["get_env_description()"]
    end
    
    NextAgent --> Step
    VisibleAgents --> Step
    MessageSelection --> Step
    MemoryUpdate --> Step
    EnvDesc --> Step
    
    subgraph "Environment Step Flow"
        Step["Environment.step()"] --> |"1. Get next agents"| GetAgents["agent_ids = rule.get_next_agent_idx()"]
        GetAgents --> |"2. Get environment<br>descriptions"| GetDesc["env_descriptions = rule.get_env_description()"]
        GetDesc --> |"3. Generate agent<br>messages"| GenMessages["messages = agents[i].astep()"]
        GenMessages --> |"4. Select valid<br>messages"| SelectMessages["selected_messages = rule.select_message()"]
        SelectMessages --> |"5. Update agent<br>memories"| UpdateMem["rule.update_memory()"]
        UpdateMem --> |"6. Update agent<br>visibility"| UpdateVis["rule.update_visible_agents()"]
        UpdateVis --> |"7. Increment turn<br>counter"| IncrTurn["cnt_turn += 1"]
    end
```

Sources: [agentverse/environments/simulation_env/rules/base.py:32-98](), [agentverse/environments/simulation_env/basic.py:57-84]()

Each component in the SimulationRule handles a specific aspect of environment behavior:

1. **Order**: Determines which agents are active in each step and their speaking order
2. **Visibility**: Controls which agents can perceive each other
3. **Selector**: Filters messages based on environment rules (e.g., removing invalid messages)
4. **Updater**: Updates agent memories with new information
5. **Describer**: Generates environment descriptions for agents based on their state and knowledge

This modular architecture allows for flexible customization of environment behavior without modifying the core environment logic.

Sources: [agentverse/environments/simulation_env/rules/base.py:32-98]()

### Built-in Simulation Environments

AgentVerse includes several pre-built simulation environments:

| Environment | Description | File |
|-------------|-------------|------|
| BasicEnvironment | A foundational environment for agent conversations | [agentverse/environments/simulation_env/basic.py]() |
| ReflectionEnvironment | Supports the Observation-Planning-Reflection agent architecture with timestamps | [agentverse/environments/simulation_env/reflection.py]() |
| PokemonEnvironment | Simulates a Pokemon game with characters and interactions | (not in provided code) |
| PrisonerDilemmaEnvironment | Implements the classic Prisoner's Dilemma game | [agentverse/environments/simulation_env/prisoner_dilemma.py]() |
| SdeTeamEnvironment | Simulates a software development team with different roles | (not in provided code) |

Sources: [agentverse/environments/__init__.py:10-17]()

### Simulation Flow

The standard flow of a simulation environment step is:

1. Determine which agents will act next using the Order component
2. Generate environment descriptions for each agent using the Describer component
3. Have selected agents generate messages based on their perception of the environment
4. Select valid messages from all generated messages using the Selector component
5. Update agent memories with selected messages using the Updater component
6. Update agent visibility relationships using the Visibility component
7. Increment the turn counter

Sources: [agentverse/environments/simulation_env/basic.py:57-84]()

## Task-Solving Environments

Task-Solving environments focus on collaborative problem-solving with multiple agents working together to accomplish specific tasks.

### The TasksolvingRule System

Task-Solving environments utilize `TasksolvingRule` which divides the problem-solving workflow into four main components:

```mermaid
graph TD
    subgraph "TasksolvingRule Components"
        RoleAssigner[/"RoleAssigner"\] --> |"Assigns roles<br>to agents"| RoleAssignment["role_assign()"]
        DecisionMaker[/"DecisionMaker"\] --> |"Coordinates<br>decision-making"| Plan["decision_making()"]
        Executor[/"Executor"\] --> |"Executes the plan"| Execution["execute()"]
        Evaluator[/"Evaluator"\] --> |"Evaluates results"| Evaluation["evaluate()"]
    end
    
    RoleAssignment --> Step
    Plan --> Step
    Execution --> Step
    Evaluation --> Step
    
    subgraph "Task-Solving Step Flow"
        Step["Environment.step()"] --> |"1. Assign roles"| AssignRoles["agents = rule.role_assign()"]
        AssignRoles --> |"2. Generate solution<br>plan"| GenPlan["plan = rule.decision_making()"]
        GenPlan --> |"3. Execute the<br>solution"| ExecPlan["result = rule.execute()"]
        ExecPlan --> |"4. Evaluate the<br>result"| EvalResult["score, advice = rule.evaluate()"]
        EvalResult --> |"5. Check<br>success"| CheckSuccess["success = (score >= threshold)"]
        CheckSuccess --> |"6. Increment<br>turn counter"| IncrTurn["cnt_turn += 1"]
    end
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-181](), [agentverse/environments/tasksolving_env/basic.py:45-109]()

The key components in TasksolvingRule are:

1. **RoleAssigner**: Assigns specialized roles to agents based on the task requirements
2. **DecisionMaker**: Coordinates the collaborative decision-making process to develop a solution
3. **Executor**: Implements the generated solution plan
4. **Evaluator**: Assesses the execution results and provides feedback for improvement

This structured approach enables complex problem-solving with clear separation of responsibilities.

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-181]()

### Task-Solving Flow

The standard flow of a task-solving environment step is:

1. Assign roles to agents based on the task requirements
2. Develop a solution plan through collaborative decision-making
3. Execute the solution plan
4. Evaluate the execution results and provide feedback
5. Determine if the solution is acceptable or requires revision
6. If the solution is unacceptable and the maximum iteration count has not been reached, return to step 2

The task-solving environment continues this cycle until either a satisfactory solution is found or the maximum number of iterations is reached.

Sources: [agentverse/environments/tasksolving_env/basic.py:45-109]()

## Environment Lifecycle

The lifecycle of an environment in AgentVerse follows a consistent pattern regardless of the environment type:

```mermaid
graph LR
    Init["Initialization"] --> Reset["Reset"]
    Reset --> Loop["Iteration Loop"]
    
    subgraph "Iteration Loop"
        Step["step()"] --> IsDone{"is_done()?"}
        IsDone --> |"No"| Step
        IsDone --> |"Yes"| End["Termination"]
    end
    
    End --> ReportMetrics["report_metrics()"]
```

Sources: [agentverse/simulation.py:41-46](), [agentverse/tasksolving.py:59-72]()

1. **Initialization**: The environment and its agents are created and configured based on the task requirements.
2. **Reset**: The environment and agents are reset to their initial state.
3. **Iteration Loop**: The environment repeatedly calls the `step()` method, which:
   - Determines which agents should act
   - Collects agent responses
   - Updates environment state
   - Processes outcomes
4. **Termination**: The loop continues until `is_done()` returns true (either maximum turns reached or success criteria met).
5. **Reporting**: After termination, the environment reports performance metrics.

This standardized lifecycle enables consistent behavior across different environment types while allowing for specialized implementations.

Sources: [agentverse/environments/base.py:56-58](), [agentverse/environments/tasksolving_env/basic.py:134-136]()

## Creating Custom Environments

To create a custom environment in AgentVerse, you need to:

1. **Extend BaseEnvironment**: Create a new class that inherits from `BaseEnvironment`
2. **Implement Core Methods**: Implement `step()`, `reset()`, and `is_done()` methods
3. **Define Rules**: Create appropriate rule components for your environment
4. **Register**: Register your environment with the environment registry

### Example Structure for a Custom Environment

```python
from agentverse.environments import BaseEnvironment, env_registry
from agentverse.message import Message

@env_registry.register("my-custom-env")
class MyCustomEnvironment(BaseEnvironment):
    """
    Description of your custom environment.
    """
    
    def __init__(self, rule, **kwargs):
        # Configure your custom environment here
        super().__init__(rule=rule, **kwargs)
    
    async def step(self) -> List[Message]:
        # Implement your environment step logic
        # ...
        return messages
    
    def reset(self) -> None:
        # Reset your environment state
        self.cnt_turn = 0
        self.rule.reset()
        for agent in self.agents:
            agent.reset()
    
    def is_done(self) -> bool:
        # Define your termination condition
        return self.cnt_turn >= self.max_turns or self.success
```

### Creating Custom Rules

For more sophisticated environments, you may need to create custom rule components:

1. **For Simulation Environments**: Create custom Order, Visibility, Selector, Updater, or Describer components
2. **For Task-Solving Environments**: Create custom RoleAssigner, DecisionMaker, Executor, or Evaluator components

Each component should be registered with the appropriate registry to enable configuration-based loading.

Sources: [agentverse/environments/simulation_env/basic.py:41-55](), [agentverse/environments/tasksolving_env/basic.py:29-43]()

## Using Environments in Applications

The Environment System integrates with the broader AgentVerse framework through the `Simulation` and `TaskSolving` classes, which provide high-level APIs for running simulations and solving tasks:

```mermaid
graph TD
    User[/"User"\] --> |"1. Configure"| Config["Configuration File"]
    Config --> |"2. Load"| Init["Initialization"]
    Init --> |"3. Create"| Sim["Simulation/TaskSolving"]
    Sim --> |"4. Run"| Run["run()"]
    
    subgraph "Internal Flow"
        Run --> |"loads"| Env["Environment"]
        Env --> |"manages"| Agents["Agents"]
        Env --> |"applies"| Rules["Rules"]
        Agents --> |"use"| LLMs["Language Models"]
        Agents --> |"use"| Memory["Memory"]
    end
```

Sources: [agentverse/simulation.py:14-61](), [agentverse/tasksolving.py:16-91]()

To use an environment in your application:

1. **Define Configuration**: Create a configuration file specifying the environment, agents, and rules
2. **Load Components**: Use the initialization functions to load the configuration
3. **Create Framework**: Instantiate a `Simulation` or `TaskSolving` object
4. **Run**: Call the `run()` method to execute the environment

Example:
```python
from agentverse import Simulation

# Load from a task configuration
simulation = Simulation.from_task("my_task", "path/to/tasks_dir")

# Run the simulation
simulation.run()
```

This approach enables a clean separation between configuration and execution, making it easy to define and run different scenarios without changing code.

Sources: [agentverse/simulation.py:19-39](), [agentverse/tasksolving.py:25-57]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/memory/__init__.py](agentverse/memory/__init__.py)
- [agentverse/memory/base.py](agentverse/memory/base.py)
- [agentverse/memory/sde_team.py](agentverse/memory/sde_team.py)
- [agentverse/memory/summary.py](agentverse/memory/summary.py)

</details>



The Memory System is a core component of the AgentVerse framework that provides agents with the ability to store, retrieve, and process information about their past interactions. This system enables agents to maintain context across interactions, refer to previous conversations, and leverage accumulated knowledge to make more coherent and contextually relevant decisions.

For information about how memory is actively manipulated and managed during agent operations, see [Memory Manipulator System](#2.5).

## Memory Architecture Overview

The Memory System in AgentVerse follows an extensible, class-based architecture with a registry pattern for dynamic instantiation of memory components.

```mermaid
classDiagram
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
        +to_messages() : List[dict]
    }
    
    BaseMemory <|-- ChatHistoryMemory
    BaseMemory <|-- SummaryMemory
    BaseMemory <|-- SdeTeamMemory
    BaseMemory <|-- VectorStoreMemory
    
    class Message {
        +content: str
        +sender: str
        +receiver: str
    }
    
    BaseMemory --> Message : uses
    
    class "memory_registry" {
        +register(name: str)
        +get(name: str)
    }
    
    "memory_registry" --> BaseMemory : registers
```
*Memory System Architecture Overview*

Sources: [agentverse/memory/base.py:1-24](), [agentverse/memory/__init__.py:1-10]()

## Base Memory Interface

All memory implementations in AgentVerse inherit from the `BaseMemory` abstract class, which defines the fundamental interface for memory components:

```mermaid
classDiagram
    class BaseMemory {
        +add_message(messages: List[Message]) : void
        +to_string() : str
        +reset() : void
        +to_messages() : List[dict]
    }
    
    note for BaseMemory "Abstract base class that all memory types inherit from"
```
*BaseMemory Interface*

The `BaseMemory` class defines four key methods:

- **add_message()**: Adds new messages to the memory
- **to_string()**: Converts the memory content to a string representation for use in prompts
- **reset()**: Clears the memory (typically used when resetting an agent)
- **to_messages()**: Optional method to convert memory to a list of message dictionaries

Sources: [agentverse/memory/base.py:1-24]()

## Memory Registry

AgentVerse uses a registry pattern to allow dynamic instantiation of different memory types:

```python
memory_registry = Registry(name="MemoryRegistry")
```

Memory implementations are registered with this registry using the `@memory_registry.register(name)` decorator, making them available for instantiation through configuration files.

Sources: [agentverse/memory/__init__.py:1-10]()

## Memory Types

AgentVerse provides several memory implementations to suit different agent needs and use cases:

### ChatHistoryMemory

`ChatHistoryMemory` maintains a chronological record of messages exchanged by an agent. It is the most basic form of memory that stores the raw conversation history, which is useful for agents that need to reference previous interactions in detail.

### SummaryMemory

`SummaryMemory` uses an LLM to create and maintain summarized versions of conversations, addressing the context length limitations of language models.

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant SM as "SummaryMemory"
    participant LLM as "Language Model"
    
    A->>SM: add_message(new_messages)
    SM->>SM: Extract content from messages
    SM->>SM: Fill prompt template
    SM->>LLM: Generate summary
    LLM-->>SM: Return summarized content
    SM->>SM: Update buffer with summary
    A->>SM: to_string()
    SM-->>A: Return memory as string
```
*SummaryMemory Operation Flow*

Key features of SummaryMemory:
- Uses an LLM to generate summaries of conversations
- Supports recursive summarization (incorporating previous summaries)
- Uses customizable prompt templates
- Efficiently manages token usage by condensing information

Sources: [agentverse/memory/summary.py:1-88]()

### SdeTeamMemory

`SdeTeamMemory` is a specialized memory implementation for the Software Development Environment Team simulation. It formats and stores information differently based on the sender role.

```mermaid
flowchart TD
    A["Agent sends message"] --> B["SdeTeamMemory.add_message()"]
    B --> C{"Check sender role"}
    C -->|"code_writer"| D["Store as new buffer content"]
    C -->|"code_tester"| E["Append with separator"]
    C -->|"code_reviewer"| F["Append with separator"]
```
*SdeTeamMemory Message Processing*

This memory type is tailored for software development scenarios where different team members (code writer, tester, and reviewer) contribute different types of information that need to be preserved in a structured way.

Sources: [agentverse/memory/sde_team.py:1-39]()

### VectorStoreMemory

`VectorStoreMemory` provides semantic search capabilities by storing message embeddings in a vector database. This allows agents to retrieve relevant past interactions based on semantic similarity rather than just temporal proximity.

## Memory Usage in Agents

Within the AgentVerse framework, memory is a core component of agent architecture, as shown below:

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step()
        +astep()
        +reset()
        +add_message_to_memory()
    }
    
    BaseAgent --> BaseMemory : contains
    BaseAgent --> "BaseMemoryManipulator" : uses
    BaseMemory <-- "BaseMemoryManipulator" : manipulates
```
*Memory Usage in Agent Architecture*

Agents use memory in several key ways:
1. Storing their own observations and responses
2. Accessing past interactions when making decisions
3. Providing context to the LLM for generating responses
4. Maintaining persistent state across conversation turns

## Memory Configuration

When configuring an agent in AgentVerse, you can specify the memory type and its parameters in the agent configuration:

```yaml
name: example_agent
llm:
  provider: openai
  model: gpt-4
memory:
  type: summary
  recursive: true
  prompt_template: "Summarize the following conversation:\nPrevious summary: ${summary}\nNew content: ${new_lines}"
```

The memory configuration allows flexible specification of:
- Memory type (through the `type` field)
- Type-specific parameters (like `recursive` and `prompt_template` for SummaryMemory)

## Extending the Memory System

AgentVerse allows for the creation of custom memory implementations by:
1. Inheriting from the `BaseMemory` abstract class
2. Implementing the required methods
3. Registering the new memory class with the memory registry

Example pattern for creating a custom memory:

```python
from agentverse.memory import memory_registry, BaseMemory

@memory_registry.register("my_custom_memory")
class MyCustomMemory(BaseMemory):
    # Custom properties here
    
    def add_message(self, messages: List[Message]) -> None:
        # Implementation
        
    def to_string(self) -> str:
        # Implementation
        
    def reset(self) -> None:
        # Implementation
```

## Integration with LLMs

The Memory System integrates with language models in two primary ways:

1. Providing context to agent prompts via the `to_string()` method
2. In the case of SummaryMemory, using LLMs to generate memory summaries

This integration ensures that agents can maintain coherent conversations while managing token limitations of underlying language models.

```mermaid
flowchart TD
    A["Agent receives input"] --> B["Agent prepares response"]
    B --> C["Agent fetches memory.to_string()"]
    C --> D["Memory content included in prompt"]
    D --> E["LLM generates response"]
    E --> F["New message added to memory"]
    F --> A
```
*Memory and LLM Interaction Flow*

Sources: [agentverse/memory/summary.py:15-27]()

## Memory System in Different Agent Types

Different agent types in AgentVerse make use of memory in specialized ways:

- **Simulation Agents** (like conversation agents) typically use ChatHistoryMemory to maintain dialogue context
- **Task-Solving Agents** may use specialized memory implementations to track progress on specific tasks
- **Tool-using Agents** need to remember previous tool calls and results

By providing a flexible and extensible memory architecture, AgentVerse enables agents to maintain appropriate context for their specific roles and tasks.

---

# Page: Memory Manipulator System

# Memory Manipulator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/memory_manipulator/__init__.py](agentverse/memory_manipulator/__init__.py)
- [agentverse/memory_manipulator/basic.py](agentverse/memory_manipulator/basic.py)
- [agentverse/memory_manipulator/plan.py](agentverse/memory_manipulator/plan.py)
- [agentverse/tasks/simulation/alice_home/config.yaml](agentverse/tasks/simulation/alice_home/config.yaml)
- [agentverse/tasks/simulation/db_diag/config.yaml](agentverse/tasks/simulation/db_diag/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_3players/config.yaml](agentverse/tasks/simulation/nlp_classroom_3players/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_9players/config.yaml](agentverse/tasks/simulation/nlp_classroom_9players/config.yaml)
- [agentverse/tasks/simulation/pokemon/config.yaml](agentverse/tasks/simulation/pokemon/config.yaml)
- [agentverse/tasks/simulation/prisoner_dilemma/config.yaml](agentverse/tasks/simulation/prisoner_dilemma/config.yaml)
- [agentverse/tasks/simulation/sde_team/sde_team_2players/partial_config.yaml](agentverse/tasks/simulation/sde_team/sde_team_2players/partial_config.yaml)

</details>



The Memory Manipulator System is responsible for modifying and manipulating agent memories in the AgentVerse framework. While the [Memory System](#2.4) handles the storage and retrieval of information, the Memory Manipulator System provides mechanisms to modify this information based on specific agent needs.

This document covers the architecture, components, and usage of the Memory Manipulator System, including the different types of manipulators available and how they can be configured.

## System Architecture

The Memory Manipulator System follows the registry pattern used throughout AgentVerse. Memory manipulators are registered with a central registry, allowing them to be instantiated dynamically based on configuration settings.

### Memory Manipulator in the AgentVerse Ecosystem

```mermaid
graph TD
    BaseAgent["BaseAgent"] --> |"has"| BaseMemoryManipulator["BaseMemoryManipulator"]
    BaseAgent --> |"has"| BaseMemory["BaseMemory"]
    BaseMemoryManipulator --> |"manipulates"| BaseMemory
    BaseMemoryManipulator --> |"uses"| BaseLLM["BaseLLM"]
    
    BaseMemoryManipulator --> BasicMemoryManipulator["BasicMemoryManipulator"]
    BaseMemoryManipulator --> ReflectionManipulator["Reflection"]
    BaseMemoryManipulator --> PlanManipulator["Plan"]
    
    MemoryManipulatorRegistry["memory_manipulator_registry"] --> |"registers"| BasicMemoryManipulator
    MemoryManipulatorRegistry --> |"registers"| ReflectionManipulator
    MemoryManipulatorRegistry --> |"registers"| PlanManipulator
    
    Config["Agent Configuration"] --> |"specifies"| MemoryManipulatorRegistry
```

Sources: [agentverse/memory_manipulator/__init__.py:1-10](), [agentverse/memory_manipulator/basic.py:1-18](), [agentverse/memory_manipulator/plan.py:1-80]()

## Core Components

### Memory Manipulator Registry

The memory manipulator registry is a central component that keeps track of all available memory manipulators and allows them to be instantiated by name.

```mermaid
classDiagram
    class Registry {
        +name: str
        +register(name: str)
        +get(name: str)
    }
    
    class memory_manipulator_registry {
        +name: "Memory_Manipulator_Registry"
    }
    
    Registry <|-- memory_manipulator_registry
    
    class BaseMemoryManipulator {
        <<abstract>>
        +manipulate_memory() str
        +reset() None
    }
    
    memory_manipulator_registry --> BaseMemoryManipulator : registers
```

Sources: [agentverse/memory_manipulator/__init__.py:1-10]()

### Base Memory Manipulator

The `BaseMemoryManipulator` is an abstract base class that defines the interface for all memory manipulators. It has two main methods:

- `manipulate_memory()`: Modifies the agent's memory based on specific logic
- `reset()`: Resets the memory manipulator's internal state

When an agent needs to modify its memory (e.g., to plan future actions or reflect on past experiences), it calls the `manipulate_memory()` method of its memory manipulator.

Sources: [agentverse/memory_manipulator/__init__.py:5](), [agentverse/memory_manipulator/basic.py:1-18]()

## Built-in Memory Manipulators

AgentVerse includes several built-in memory manipulators that serve different purposes:

### Basic Memory Manipulator

The `BasicMemoryManipulator` is a minimal implementation that does nothing. It serves as a default when no specific manipulation is needed.

```python
@memory_manipulator_registry.register("basic")
class BasicMemoryManipulator(BaseMemoryManipulator):
    def manipulate_memory(self) -> None:
        pass

    def reset(self) -> None:
        pass
```

This manipulator is useful when agents don't need any special memory manipulation logic.

Sources: [agentverse/memory_manipulator/basic.py:10-18]()

### Plan Memory Manipulator

The `Plan` memory manipulator generates plans for agents based on their current state and memory. It's particularly useful for reflection agents that need to plan their actions in advance.

```mermaid
sequenceDiagram
    participant Agent as ReflectionAgent
    participant Manipulator as Plan
    participant LLM as Agent's LLM
    participant Memory as Agent's Memory
    
    Agent->>Manipulator: manipulate_memory()
    Manipulator->>Manipulator: _fill_prompt_template()
    Manipulator->>LLM: generate_response(prompt)
    LLM-->>Manipulator: result
    
    alt result != "No"
        Manipulator->>Manipulator: plan.append(result)
        Manipulator->>Memory: add_message([plan_message])
    end
    
    Manipulator-->>Agent: result (plan or empty string)
```

The Plan manipulator uses a specialized prompt template:

```
Now you are act for as an agent named ${agent_name} in a virtual world.
You might need to performing reaction to the observation.
Based on the following information:
(1) The agent's description: ${role_description}
(2) Current time is ${current_time}
(3) Your history memory is ${chat_history}

Now is ${current_time}. If all plans are expired, you have to plan for
the next time periods.
Do you need to generate new plans?
If yes, tell me the new plan, including the time period.
If no, just tell me No.
```

When the agent calls `manipulate_memory()`, the Plan manipulator:
1. Fills the prompt template with the agent's information
2. Uses the agent's LLM to generate a response
3. If the response is not "No", adds it to the plan list
4. Stores the plan in the agent's memory as a message

Sources: [agentverse/memory_manipulator/plan.py:1-80]()

### Reflection Memory Manipulator

The `Reflection` memory manipulator is mentioned in the imports but its implementation details are not shown in the provided files. Based on its usage in the configuration files, it allows agents to reflect on past experiences.

Sources: [agentverse/memory_manipulator/__init__.py:7]()

## Configuration and Usage

Memory manipulators are configured in the agent's configuration section within the simulation configuration files. Here's an example from the Alice Home simulation:

```yaml
agents:
  - agent_type: reflection
    name: Alice
    role_description: |-
      Alice is traits: friendly, outgoing, hospitable.
      # ... more description ...
    memory: 
      memory_type: vectorstore
    memory_manipulator:
      memory_manipulator_type: plan
    # ... other configuration ...
  
  - agent_type: reflection
    name: Bob
    role_description: |-
      Bob is hard-working, friendly, knowledgeable.
      # ... more description ...
    memory: 
      memory_type: vectorstore
    memory_manipulator:
      memory_manipulator_type: reflection
    # ... other configuration ...
```

In this example:
- Alice uses the "plan" memory manipulator to generate plans
- Bob uses the "reflection" memory manipulator to reflect on experiences

Sources: [agentverse/tasks/simulation/alice_home/config.yaml:49-80](), [agentverse/tasks/simulation/alice_home/config.yaml:115-119]()

## Integration with Agent Lifecycle

Memory manipulators are integrated into the agent's lifecycle and are typically used during the agent's step or decision-making process. 

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent
    participant Memory
    participant MemManip as MemoryManipulator
    participant LLM
    
    Env->>Agent: step()
    Agent->>Memory: retrieve current context
    Agent->>MemManip: manipulate_memory()
    MemManip->>Memory: get current memory
    Memory-->>MemManip: memory contents
    MemManip->>LLM: generate modified memory/plans
    LLM-->>MemManip: generated content
    MemManip->>Memory: update with new content
    MemManip-->>Agent: manipulation result
    Agent->>LLM: generate response based on context
    LLM-->>Agent: response
    Agent-->>Env: action/response
```

This sequence shows how memory manipulation fits into the agent's decision cycle:

1. Environment calls the agent's `step()` method
2. Agent retrieves context from memory
3. Agent calls the memory manipulator to update/modify memory
4. Memory manipulator generates new content and updates memory
5. Agent makes decisions based on the updated memory
6. Agent returns actions/responses to the environment

Sources: [agentverse/memory_manipulator/plan.py:30-58]()

## Use Cases and Examples

Memory manipulators can be used for various purposes in different simulation scenarios:

### Planning and Scheduling

In the Alice Home simulation, the Plan memory manipulator helps Alice create a schedule for her day, determining when to perform different activities. This is stored in her memory and influences her decision-making throughout the day.

### Reflection and Learning

In the same simulation, Bob uses the Reflection memory manipulator, which likely helps him reflect on past interactions and learn from them.

### Default Behavior

Most other simulations (like NLP Classroom, Prisoner Dilemma, SDE Team) use the basic memory manipulator, which doesn't modify memory, allowing the agents to use their memory as-is.

Sources: [agentverse/tasks/simulation/alice_home/config.yaml:77-81](), [agentverse/tasks/simulation/alice_home/config.yaml:115-119](), [agentverse/tasks/simulation/nlp_classroom_3players/config.yaml:31-70]()

## Conclusion

The Memory Manipulator System provides a flexible way to control how agent memories are modified throughout a simulation. By choosing or implementing different memory manipulators, users can create agents with diverse cognitive abilities like planning, reflection, and learning. This system integrates closely with the [Memory System](#2.4) and the [Agent System](#2.2) to enable rich, dynamic agent behaviors.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [agentverse/environments/tasksolving_env/rules/executor/tool_using.py](agentverse/environments/tasksolving_env/rules/executor/tool_using.py)
- [agentverse/llms/__init__.py](agentverse/llms/__init__.py)
- [agentverse/llms/base.py](agentverse/llms/base.py)
- [agentverse/llms/openai.py](agentverse/llms/openai.py)
- [agentverse/llms/utils/llm_server_utils.py](agentverse/llms/utils/llm_server_utils.py)
- [agentverse/llms/utils/token_counter.py](agentverse/llms/utils/token_counter.py)
- [agentverse/memory/chat_history.py](agentverse/memory/chat_history.py)
- [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml](agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml)
- [agentverse_command/main_simulation_gui.py](agentverse_command/main_simulation_gui.py)
- [dataloader/commongen.py](dataloader/commongen.py)
- [requirements.txt](requirements.txt)
- [scripts/evaluate_responsegen.py](scripts/evaluate_responsegen.py)
- [scripts/run_local_model_server.sh](scripts/run_local_model_server.sh)

</details>



This document explains how AgentVerse integrates with Language Models (LLMs) and provides guidance on configuring different LLM providers within the framework. The page covers the LLM integration architecture, supported providers, configuration options, and best practices for using LLMs in your multi-agent applications.

For information about how to use LLMs with specific tools, see [Tool Integration](#6.4).

## LLM Architecture

AgentVerse implements a flexible architecture that allows agents to communicate with various LLM providers through a consistent interface. The framework uses a registry pattern to manage different LLM implementations, enabling users to easily switch between providers without changing their agent code.

```mermaid
classDiagram
    BaseLLM <|-- BaseChatModel
    BaseLLM <|-- BaseCompletionModel
    BaseChatModel <|-- OpenAIChat
    
    class BaseLLM {
        +args: BaseModelArgs
        +max_retry: int
        +client_args: Dict
        +is_azure: bool
        +get_spend(): float
        +generate_response(): LLMResult
        +agenerate_response(): LLMResult
    }
    
    class LLMResult {
        +content: str
        +function_name: str
        +function_arguments: Any
        +send_tokens: int
        +recv_tokens: int
        +total_tokens: int
    }
    
    class OpenAIChat {
        +args: OpenAIChatArgs
        +client_args: Dict
        +is_azure: bool
        +total_prompt_tokens: int
        +total_completion_tokens: int
        +generate_response()
        +agenerate_response()
        +construct_messages()
        +collect_metrics()
        +get_spend()
    }
```

The `BaseLLM` class provides the common interface that all LLM implementations must follow, including methods for generating responses both synchronously (`generate_response`) and asynchronously (`agenerate_response`). The `LLMResult` class encapsulates the response from an LLM, including the content, function calls, and token usage.

Sources: [agentverse/llms/base.py:1-46](), [agentverse/llms/openai.py:146-152]()

## LLM Registry System

AgentVerse uses a registry pattern to manage LLM implementations, allowing users to dynamically register and use different LLM providers.

```mermaid
graph TD
    subgraph "Agent Configuration"
        AgentConfig["Agent Config YAML"] --> |Specifies| LLMType["llm_type: local/openai/vllm"]
        AgentConfig --> |Specifies| ModelName["model: llama-2-7b-chat-hf/gpt-3.5-turbo/etc."]
    end
    
    subgraph "LLM Registry System"
        LLMType --> |Looked up in| Registry["llm_registry"]
        Registry --> |Returns| LLMClass["LLM Implementation Class"]
    end
    
    subgraph "LLM Implementation"
        LLMClass --> |Instantiated with| ModelParams["Model Parameters"]
        ModelName --> |Passed to| ModelParams
        LLMClass --> |Creates| LLMInstance["LLM Instance"]
    end
    
    subgraph "Agent Execution"
        Agent["Agent"] --> |Uses| LLMInstance
        LLMInstance --> |Calls| Provider["LLM Provider API"]
        Provider --> |Returns| Response["LLM Response"]
        Response --> |Parsed into| LLMResult["LLMResult"]
        LLMResult --> |Used by| Agent
    end
```

The LLM Registry maps model types to their implementation classes using decorators. For example, the `@llm_registry.register` decorator is used to register the `OpenAIChat` class for model types like `gpt-3.5-turbo`, `gpt-4`, `vllm`, and `local`.

Sources: [agentverse/llms/__init__.py:1-42](), [agentverse/llms/openai.py:147-152]()

## Supported LLM Providers

AgentVerse currently supports the following LLM providers:

| Provider     | Model Types                                                     | Configuration Type    |
|--------------|----------------------------------------------------------------|----------------------|
| OpenAI       | `gpt-3.5-turbo`, `gpt-4`, etc.                                 | `openai`             |
| Azure OpenAI | Same as OpenAI models                                          | `openai` with Azure credentials |
| Local LLMs   | `llama-2-7b-chat-hf`, `llama-2-13b-chat-hf`, `vicuna-7b-v1.5`, etc. | `local`         |
| vLLM         | Various models supported by vLLM server                        | `vllm`               |

### OpenAI

To use OpenAI models, you need to set your API key as an environment variable:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

In your agent configuration, specify the LLM type as one of the OpenAI model names:

```yaml
llm:
  llm_type: gpt-3.5-turbo
  model: gpt-3.5-turbo
  temperature: 0.7
  max_tokens: 1024
```

### Azure OpenAI

For Azure OpenAI, set the following environment variables:

```bash
export AZURE_OPENAI_API_KEY="your_api_key_here"
export AZURE_OPENAI_API_BASE="your_api_base_here"
```

The configuration in your YAML file remains the same as for regular OpenAI models. AgentVerse will automatically use Azure OpenAI if the Azure environment variables are set and the OpenAI key is not set.

Sources: [agentverse/llms/openai.py:35-68](), [README.md:268-278]()

### Local LLMs

AgentVerse supports running local LLMs through FastChat. Supported models include:

- `llama-2-7b-chat-hf`
- `llama-2-13b-chat-hf`
- `llama-2-70b-chat-hf`
- `vicuna-7b-v1.5`
- `vicuna-13b-v1.5`

To use local LLMs, follow these steps:

1. Install the additional dependencies:
```bash
pip install -r requirements_local.txt
```

2. Start the local model server:
```bash
bash scripts/run_local_model_server.sh
```

3. Configure your agent to use the local model:
```yaml
llm:
  llm_type: local
  model: llama-2-7b-chat-hf
  temperature: 0
  max_tokens: 1024
```

Sources: [README.md:370-396](), [agentverse/llms/__init__.py:4-37](), [scripts/run_local_model_server.sh:1-15]()

### vLLM Support

vLLM provides efficient inference for LLMs. To use vLLM with AgentVerse:

1. Set up a vLLM server following the [vLLM documentation](https://docs.vllm.ai/en/latest/getting_started/quickstart.html)

2. Set the environment variables:
```bash
export VLLM_API_KEY="your_api_key_here"
export VLLM_API_BASE="http://your_vllm_url_here"
```

3. Update your agent configuration:
```yaml
llm:
  llm_type: vllm
  model: llama-2-7b-chat-hf
  temperature: 0.7
  max_tokens: 1024
```

Sources: [README.md:356-368](), [agentverse/llms/openai.py:69-94]()

## Integration Flow

The following sequence diagram illustrates how an agent interacts with an LLM:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Memory as "Agent Memory"
    participant LLM as "LLM (BaseLLM)"
    participant Provider as "LLM Provider API"
    
    Agent->>Memory: Get chat history
    Memory-->>Agent: Return messages
    Agent->>Agent: Fill prompt template
    Agent->>LLM: generate_response() or agenerate_response()
    
    LLM->>LLM: construct_messages()
    LLM->>Provider: API call with messages
    Provider-->>LLM: Raw response
    LLM->>LLM: Parse response & count tokens
    LLM-->>Agent: Return LLMResult
    
    Agent->>Memory: Add new message to memory
```

When an agent needs to generate a response, it retrieves the chat history from its memory, fills in the prompt template, and calls the LLM's `generate_response` or `agenerate_response` method. The LLM constructs the messages for the provider, makes the API call, and parses the response into an `LLMResult` object, which is then used by the agent.

Sources: [agentverse/llms/openai.py:214-434]()

## Token Management

AgentVerse includes utilities for managing token usage to prevent exceeding model limits and optimize costs.

```mermaid
graph TD
    Agent["Agent"] -->|Uses| LLM["LLM"]
    LLM -->|Counts| Tokens["Token Counter"]
    
    subgraph "Token Management"
        Tokens -->|Tracks| SentTokens["Sent Tokens"]
        Tokens -->|Tracks| ReceivedTokens["Received Tokens"]
        SentTokens -->|Check against| TokenLimit["Token Limit"]
    end
    
    subgraph "Memory Management"
        Memory["Agent Memory"] -->|Stores| Messages["Chat Messages"]
        Messages -->|Count tokens with| TokenCounter["Token Counter Utility"]
        TokenLimit -->|If exceeded| TrimMessages["Trim Messages"]
        TrimMessages -->|Summarize using| LLM
        TrimMessages -->|Update| Memory
    end
```

The token counter utilities in AgentVerse help track token usage for both strings and messages, with support for different model encodings:

- `count_string_tokens`: Counts tokens in a string
- `count_message_tokens`: Counts tokens in a message or list of messages

These utilities are used to ensure that prompts don't exceed the model's token limit and to manage memory by trimming old messages when necessary.

Sources: [agentverse/llms/utils/token_counter.py:1-65](), [agentverse/memory/chat_history.py:1-239]()

## Configuring LLMs for Agents

Here's an example configuration for an agent using a local LLM (from the CommonGen task):

```yaml
solver_agent:
  agent_type: solver
  name: Planner
  max_retry: 1000
  max_history: 4
  prepend_prompt_template: *solver_prepend_prompt
  append_prompt_template: *solver_append_prompt
  memory:
    memory_type: chat_history
  llm:
    llm_type: local
    model: llama-2-7b-chat-hf
    temperature: 0
    max_tokens: 1024
  output_parser:
    type: commongen
```

To configure an agent to use an LLM, you need to specify:
1. `llm_type`: The type of LLM to use (e.g., `local`, OpenAI model name, `vllm`)
2. `model`: The specific model to use
3. Parameters like `temperature`, `max_tokens`, etc.

Sources: [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml:106-128]()

## Best Practices

### Model Selection

Choose the appropriate model based on your use case:

- For development and testing: Use `gpt-3.5-turbo` or local models like `llama-2-7b-chat-hf`
- For production or complex tasks: Consider `gpt-4` or larger models
- For cost-sensitive applications: Use local models or efficient hosted options

### Token Efficiency

To maximize token efficiency:

1. Use concise prompts and instructions
2. Implement memory summarization for long conversations
3. Use the token counter utilities to stay within limits
4. Consider the token limits for different models:
   - `gpt-3.5-turbo`: 4,096 tokens
   - `gpt-4`: 8,192 tokens
   - `llama-2-7b-chat-hf`: 4,096 tokens

Sources: [agentverse/llms/openai.py:188-204]()

### Cost Management

Different models have different pricing structures. AgentVerse includes a `get_spend` method that calculates the cost of using a model based on the token usage.

For OpenAI models, the cost per 1,000 tokens (as of the latest update) is:

| Model | Input Cost | Output Cost |
|-------|------------|-------------|
| gpt-3.5-turbo | $0.0015 | $0.002 |
| gpt-4 | $0.03 | $0.06 |
| Local models | $0.00 | $0.00 |

Sources: [agentverse/llms/openai.py:452-490]()

## Extending LLM Support

To add support for a new LLM:

1. Create a new class that inherits from `BaseChatModel` or `BaseCompletionModel`
2. Implement the required methods: `generate_response`, `agenerate_response`, and `get_spend`
3. Register the class with the LLM registry using the `@llm_registry.register` decorator

To add a new local model, update the `LOCAL_LLMS` and `LOCAL_LLMS_MAPPING` variables in `agentverse/llms/__init__.py`.

Sources: [agentverse/llms/openai.py:146-152](), [agentverse/llms/__init__.py:4-37]()

---

# Page: Task-Solving Framework

# Task-Solving Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)
- [agentverse_command/__init__.py](agentverse_command/__init__.py)
- [agentverse_command/main_simulation_cli.py](agentverse_command/main_simulation_cli.py)
- [agentverse_command/main_tasksolving_cli.py](agentverse_command/main_tasksolving_cli.py)
- [data/mgsm/test_sample.jsonl](data/mgsm/test_sample.jsonl)

</details>



The Task-Solving Framework is a core component of AgentVerse designed to enable collaborative problem-solving using multiple language model-based agents. This framework facilitates complex problem decomposition, solution generation, evaluation, and execution through specialized agent roles working together in a structured workflow. For information about agent simulations without specific task-solving goals, see the [Simulation Framework](#4).

## Overview

The Task-Solving Framework provides a structured approach for solving complex tasks by leveraging a team of specialized agents. Unlike the Simulation Framework which focuses on agent interactions in various scenarios, the Task-Solving Framework is specifically designed for solving concrete problems, generating solutions, and executing them.

```mermaid
graph TD
    subgraph "Task-Solving Framework"
        TaskSolving["TaskSolving Class"] --> |uses| Environment["BasicEnvironment"]
        Environment --> |implements| TasksolvingRule["TasksolvingRule"]
        
        TasksolvingRule --> |contains| RoleAssigner["Role Assigner"]
        TasksolvingRule --> |contains| DecisionMaker["Decision Maker"]
        TasksolvingRule --> |contains| Executor["Executor"]
        TasksolvingRule --> |contains| Evaluator["Evaluator"]
        
        TaskSolving --> |creates| Agents["Agent Types"]
        
        Agents --> |includes| RoleAssignerAgent["Role Assigner Agent"]
        Agents --> |includes| SolverAgent["Solver Agent"] 
        Agents --> |includes| CriticAgent["Critic Agent(s)"]
        Agents --> |includes| ExecutorAgent["Executor Agent"]
        Agents --> |includes| EvaluatorAgent["Evaluator Agent"]
        Agents --> |includes| ManagerAgent["Manager Agent"]
    end
```

Sources: [agentverse/tasksolving.py:16-92](), [agentverse/environments/tasksolving_env/basic.py:18-145](), [agentverse/environments/tasksolving_env/rules/base.py:28-182](), [agentverse/utils.py:30-51]()

## Task-Solving Workflow

The Task-Solving Framework implements a specific workflow for solving tasks:

```mermaid
flowchart TD
    Start["Task Initialization"] --> RoleAssignment["Expert Recruitment (Role Assignment)"]
    RoleAssignment --> DecisionMaking["Decision Making"]
    DecisionMaking --> Execution["Execution"]
    Execution --> Evaluation["Evaluation"]
    Evaluation -->|Score < Threshold| RoleAssignment
    Evaluation -->|Score ≥ Threshold| End["Task Completed"]
    
    subgraph "Workflow Components"
        RoleAssignment <--> |handles| RoleAssigner["role_assigner()"]
        DecisionMaking <--> |handles| DecisionMaker["decision_making()"]
        Execution <--> |handles| Executor["execute()"]
        Evaluation <--> |handles| Evaluator["evaluate()"]
    end
```

Sources: [agentverse/environments/tasksolving_env/basic.py:45-109](), [agentverse/environments/tasksolving_env/rules/base.py:71-175]()

## Components

### TaskSolving Class

The `TaskSolving` class is the main entry point for the framework. It manages the task-solving process and provides methods to run the entire workflow.

Key methods:
- `from_task`: Creates a TaskSolving instance from a task configuration
- `run`: Executes the task-solving process until completion
- `singleagent_thinking`: Processes a solution with critic advice
- `reset`: Resets the environment
- `save_result`: Saves the final result to a file

Sources: [agentverse/tasksolving.py:16-92]()

### Basic Environment

The `BasicEnvironment` class manages the task-solving environment, orchestrating the interaction between agents and executing the workflow steps.

Key features:
- Manages the task description
- Tracks task progress through turns
- Coordinates the rule components for each step of the workflow
- Handles success/failure detection

Sources: [agentverse/environments/tasksolving_env/basic.py:18-145]()

### Agent Types

The Task-Solving Framework uses specialized agent types, each with a specific role in the problem-solving process:

| Agent Type | Enum Value | Role Description |
|------------|------------|-----------------|
| Role Assigner | ROLE_ASSIGNMENT | Assigns appropriate roles to other agents based on the task requirements |
| Solver | SOLVER | Develops solutions to the given problem |
| Critic | CRITIC | Evaluates and critiques the solutions proposed by the Solver |
| Executor | EXECUTION | Implements or simulates the execution of the proposed solution |
| Evaluator | EVALUATION | Assesses the quality and effectiveness of the executed solution |
| Manager | MANAGER | Oversees the collaboration between agents (for dynamic decision making) |

Sources: [agentverse/utils.py:30-51]()

### Task-Solving Rule

The `TasksolvingRule` class implements the logic for each step of the task-solving workflow:

1. **Role Assignment**: Assigning roles to agents
2. **Decision Making**: Generating solutions through collaboration
3. **Execution**: Implementing the solution
4. **Evaluation**: Assessing the quality of the solution

```mermaid
classDiagram
    class TasksolvingRule {
        +role_assigner: BaseRoleAssigner
        +decision_maker: BaseDecisionMaker
        +executor: BaseExecutor
        +evaluator: BaseEvaluator
        +role_assign_only_once: bool
        +add_execution_result_to_critic: bool
        +add_execution_result_to_solver: bool
        +role_assign()
        +decision_making()
        +execute()
        +evaluate()
        +reset()
    }
    
    TasksolvingRule --> BaseRoleAssigner
    TasksolvingRule --> BaseDecisionMaker
    TasksolvingRule --> BaseExecutor
    TasksolvingRule --> BaseEvaluator
    
    class BaseRoleAssigner {
        +astep()
        +reset()
    }
    
    class BaseDecisionMaker {
        +astep()
        +reset()
    }
    
    class BaseExecutor {
        +astep()
        +reset()
    }
    
    class BaseEvaluator {
        +astep()
        +reset()
    }
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-182]()

## Workflow Stages in Detail

### 1. Expert Recruitment (Role Assignment)

The first stage assigns roles to the agents based on the task requirements. The `role_assign` method:
- Takes the task description, agents, current turn count, and optional advice
- Uses the Role Assigner agent to determine appropriate roles
- Returns a list of specialized agents prepared for the task

```python
# Simplified role assignment process
agents = await self.rule.role_assign(
    self.task_description, self.agents, self.cnt_turn, advice
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:71-91](), [agentverse/environments/tasksolving_env/basic.py:54-59]()

### 2. Decision Making

The second stage generates a solution plan through collaboration between the Solver and Critic agents. The `decision_making` method:
- Takes the task description, agents, previous plan, and advice
- Facilitates collaboration between Solver and Critic agents
- Can use either a static or dynamic decision-making process
- Returns a list of solution messages

```python
# Simplified decision making process
plan = await self.rule.decision_making(
    self.task_description, self.agents, previous_plan, advice
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:93-118](), [agentverse/environments/tasksolving_env/basic.py:63-69]()

### 3. Execution

The third stage executes the solution plan. The `execute` method:
- Takes the task description, agents, and final solution
- Uses the Executor agent to implement or simulate the solution
- Optionally adds execution results to the Critic and/or Solver agent memories
- Returns execution results

```python
# Simplified execution process
result = await self.rule.execute(
    self.task_description, self.agents, plan
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:120-138](), [agentverse/environments/tasksolving_env/basic.py:72-79]()

### 4. Evaluation

The final stage evaluates the quality of the solution. The `evaluate` method:
- Takes the task description, agents, solution, and execution results
- Uses the Evaluator agent to assess the solution
- Returns a score and advice for improvement
- Determines whether the solution is acceptable or needs revision

```python
# Simplified evaluation process
score, advice = await self.rule.evaluate(
    self.task_description, self.agents, plan, result
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:140-175](), [agentverse/environments/tasksolving_env/basic.py:82-107]()

## Using the Task-Solving Framework

The Task-Solving Framework can be used via the command-line interface:

```bash
python -m agentverse_command.main_tasksolving_cli --task tasksolving/your_task
```

You can also use it programmatically:

```python
from agentverse.tasksolving import TaskSolving

# Create a TaskSolving instance from a task configuration
agentverse_pipeline = TaskSolving.from_task("tasksolving/your_task", "path/to/tasks_dir")

# Run the task-solving process
plan, result, logs = agentverse_pipeline.run()
```

Sources: [agentverse_command/main_tasksolving_cli.py:1-36](), [agentverse/tasksolving.py:16-92]()

## Integration with the Broader AgentVerse System

The Task-Solving Framework is one of the two main paths in the AgentVerse system (alongside the Simulation Framework). It leverages the same core components like Agents, Memory, and Language Models.

```mermaid
graph TD
    subgraph "AgentVerse Core"
        AgentVerse["AgentVerse Framework"] --> |contains| Simulation["Simulation Framework"]
        AgentVerse --> |contains| TaskSolving["Task-Solving Framework"]
        
        TaskSolving --> |uses| Registry["Registry System"]
        TaskSolving --> |uses| Agents["Agent System"]
        TaskSolving --> |uses| Memory["Memory System"]
        TaskSolving --> |uses| LLM["LLM Integration"]
        
        Registry --> |registers| Agents
        Registry --> |registers| TaskEnvironment["Task Environment"]
        Registry --> |registers| Memory
        Registry --> |registers| LLM
    end
```

Sources: [agentverse/base.py:17-117](), [agentverse/environments/base.py:20-58](), [agentverse/tasksolving.py:16-92]()

## Conclusion

The Task-Solving Framework provides a powerful, structured approach to collaborative problem-solving using multiple specialized agents. By dividing the problem-solving process into distinct stages—role assignment, decision making, execution, and evaluation—it enables complex tasks to be solved effectively through agent collaboration.

For details on the specific components of the Task-Solving Framework, including agent architecture, environment configuration, and implementation details, refer to the [Task-Solving Architecture](#3.1) page.

---

# Page: Task-Solving Architecture

# Task-Solving Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Task-Solving Architecture within AgentVerse. The Task-Solving framework is one of the two main paths in AgentVerse (alongside the Simulation framework, covered in [Simulation Architecture](#4.1)), and is specifically designed for collaborative problem-solving using multiple specialized agent roles. This documentation details the components, workflow, and interaction patterns that enable multiple LLM-based agents to collectively solve complex tasks through a structured approach.

## High-Level Architecture

The Task-Solving Architecture follows a modular design that separates the core execution logic from the specific implementations of task-solving strategies. It employs a stage-based workflow where different types of specialized agents collaborate to solve a given task.

### Task-Solving System Overview

```mermaid
graph TD
    subgraph "Task-Solving Framework"
        TaskSolving["TaskSolving"] --> |instantiates| BasicEnvironment["BasicEnvironment"]
        BasicEnvironment --> |uses| TasksolvingRule["TasksolvingRule"]
        
        TasksolvingRule --> |contains| RoleAssigner["RoleAssigner"]
        TasksolvingRule --> |contains| DecisionMaker["DecisionMaker"]
        TasksolvingRule --> |contains| Executor["Executor"]
        TasksolvingRule --> |contains| Evaluator["Evaluator"]
        
        BasicEnvironment --> |contains| Agents["Specialized Agents"]
        
        Agents --> RoleAssignerAgent["RoleAssignerAgent"]
        Agents --> SolverAgent["SolverAgent"]
        Agents --> CriticAgent["CriticAgent"]
        Agents --> ExecutorAgent["ExecutorAgent"]
        Agents --> EvaluatorAgent["EvaluatorAgent"]
        Agents --> ManagerAgent["ManagerAgent"]
    end
```

Sources: [agentverse/tasksolving.py:16-72](), [agentverse/environments/tasksolving_env/basic.py:18-145](), [agentverse/environments/tasksolving_env/rules/base.py:28-182](), [agentverse/agents/__init__.py:16-21]()

### Agent Types and Their Relationships

The Task-Solving framework employs multiple specialized agents, each with a specific role in the problem-solving process:

```mermaid
classDiagram
    BaseAgent <|-- TaskSolvingAgent
    
    TaskSolvingAgent <|-- RoleAssignerAgent
    TaskSolvingAgent <|-- SolverAgent
    TaskSolvingAgent <|-- CriticAgent
    TaskSolvingAgent <|-- ExecutorAgent
    TaskSolvingAgent <|-- EvaluatorAgent
    TaskSolvingAgent <|-- ManagerAgent
    
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step()
        +astep()
        +reset()
    }
    
    class TaskSolvingAgent {
        +solve_task()
    }
    
    class RoleAssignerAgent {
        +assign_roles()
    }
    
    class SolverAgent {
        +generate_solution()
    }
    
    class CriticAgent {
        +critique_solution()
    }
    
    class ExecutorAgent {
        +execute_solution()
    }
    
    class EvaluatorAgent {
        +evaluate_results()
    }
    
    class ManagerAgent {
        +coordinate_agents()
    }
```

Sources: [agentverse/agents/__init__.py:16-21](), [agentverse/agents/base.py:17-116](), [agentverse/utils.py:30-51]()

## Task-Solving Workflow

The Task-Solving framework follows a four-stage workflow, where each stage is handled by specialized components and agents:

```mermaid
graph TD
    Start["Task Submission"] --> RoleAssign["1. Role Assignment"]
    RoleAssign --> DecisionMaking["2. Decision Making"]
    DecisionMaking --> Execution["3. Execution"]
    Execution --> Evaluation["4. Evaluation"]
    
    Evaluation -->|Score below threshold| RoleAssign
    Evaluation -->|Score meets threshold| End["Task Solved"]
    
    subgraph "Agents Involved"
        RoleAssign --- RoleAssignerA["RoleAssignerAgent"]
        DecisionMaking --- SolverA["SolverAgent"]
        DecisionMaking --- CriticA["CriticAgent(s)"]
        DecisionMaking --- ManagerA["ManagerAgent (for dynamic)"]
        Execution --- ExecutorA["ExecutorAgent"]
        Evaluation --- EvaluatorA["EvaluatorAgent"]
    end
```

Sources: [agentverse/environments/tasksolving_env/basic.py:45-109](), [agentverse/environments/tasksolving_env/rules/base.py:71-175]()

## Component Details

### TaskSolving Class

The `TaskSolving` class serves as the main entry point for task-solving operations:

- **Initialization**: Takes an environment and task as input
- **from_task**: Factory method to build from a task name and configuration
- **run**: Executes the entire task-solving process until completion
- **singleagent_thinking**: Allows for single-agent solving with critic feedback

```mermaid
sequenceDiagram
    participant User
    participant TaskSolving
    participant Environment
    participant Agents
    
    User->>TaskSolving: from_task(task_name, tasks_dir)
    TaskSolving->>TaskSolving: prepare_task_config()
    TaskSolving->>Environment: load_environment()
    TaskSolving->>Agents: load_agent()
    
    User->>TaskSolving: run()
    TaskSolving->>Environment: reset()
    loop Until Environment.is_done()
        TaskSolving->>Environment: step(advice, previous_plan)
        Environment->>TaskSolving: result, advice, previous_plan, logs, success
    end
    TaskSolving->>Environment: report_metrics()
    TaskSolving->>User: previous_plan, result, logs
```

Sources: [agentverse/tasksolving.py:16-92]()

### BasicEnvironment

The `BasicEnvironment` class manages the task-solving workflow:

- Contains a collection of agents indexed by their types
- Uses `TasksolvingRule` to implement the logic for each stage
- Manages the task-solving loop and success criteria
- Tracks metrics such as agent spending

Table: BasicEnvironment Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `agents` | Dict[Enum, Union[BaseAgent, List[BaseAgent]]] | Agents indexed by their type enum |
| `rule` | TasksolvingRule | Rules governing the task-solving workflow |
| `task_description` | str | Description of the task to be solved |
| `cnt_turn` | int | Current turn count |
| `max_turn` | int | Maximum number of turns allowed |
| `success` | bool | Whether the task has been successfully solved |

Sources: [agentverse/environments/tasksolving_env/basic.py:18-145]()

### TasksolvingRule

The `TasksolvingRule` class implements the core logic for each stage of the task-solving process:

```mermaid
graph LR
    subgraph "TasksolvingRule"
        RoleAssigner["role_assigner: BaseRoleAssigner"]
        DecisionMaker["decision_maker: BaseDecisionMaker"]
        Executor["executor: BaseExecutor"]
        Evaluator["evaluator: BaseEvaluator"]
    end

    RoleAssigner -->|"role_assign()"| AssignedAgents["Assigned Agents"]
    DecisionMaker -->|"decision_making()"| Plan["Solution Plan"]
    Executor -->|"execute()"| Results["Execution Results"]
    Evaluator -->|"evaluate()"| Evaluation["Score, Advice"]
    
    TasksolvingRule --- RoleAssigner
    TasksolvingRule --- DecisionMaker
    TasksolvingRule --- Executor
    TasksolvingRule --- Evaluator
```

Each component of the `TasksolvingRule` is built from configuration and registered with a corresponding registry:

- `role_assigner_registry`
- `decision_maker_registry`
- `executor_registry`
- `evaluator_registry`

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-182]()

### Agent Types

The `AGENT_TYPES` enum defines the types of agents used in the task-solving framework:

Table: Agent Types and their Roles

| Enum Value | Agent Type | Primary Role |
|------------|------------|--------------|
| ROLE_ASSIGNMENT (0) | RoleAssignerAgent | Assigns specialized roles to solver and critic agents |
| SOLVER (1) | SolverAgent | Generates solutions to the task |
| CRITIC (2) | CriticAgent | Critiques and refines solutions |
| EXECUTION (3) | ExecutorAgent | Executes the final solution |
| EVALUATION (4) | EvaluatorAgent | Evaluates execution results |
| MANAGER (5) | ManagerAgent | Coordinates agents in dynamic decision-making |

Sources: [agentverse/utils.py:30-51](), [agentverse/agents/__init__.py:16-21]()

## Workflow Details

### 1. Role Assignment

During this stage, the `RoleAssignerAgent` assigns specialized roles to the solver and critic agents based on the task description. This ensures that each agent has a specific area of expertise relevant to the task.

Implementation:
- `role_assign()` method in `TasksolvingRule`
- Can be configured to assign roles only once or at each iteration

### 2. Decision Making

This stage involves the `SolverAgent` generating a solution plan and the `CriticAgent(s)` providing feedback to refine it. The decision-making process can be:

- **Vertical**: Sequential solution refinement 
- **Dynamic**: Managed by a `ManagerAgent` that coordinates the interaction

Implementation:
- `decision_making()` method in `TasksolvingRule`
- Returns a list of `SolverMessage` objects representing the plan

### 3. Execution

The `ExecutorAgent` takes the final solution plan and executes it, producing concrete results.

Implementation:
- `execute()` method in `TasksolvingRule`
- Returns a list of `ExecutorMessage` objects representing the results
- Results can optionally be added to the memory of critic and solver agents

### 4. Evaluation

The `EvaluatorAgent` assesses the quality of the solution and execution results, providing:

- A score (either boolean or numeric)
- Advice for improving the solution in the next iteration

Implementation:
- `evaluate()` method in `TasksolvingRule`
- Success is determined by score thresholds (typically 8.0 or above)

Sources: [agentverse/environments/tasksolving_env/basic.py:45-109](), [agentverse/environments/tasksolving_env/rules/base.py:71-175]()

## Customization

The Task-Solving framework is designed to be customizable at multiple levels:

1. **Agent Customization**: Create new agent types by extending the `TaskSolvingAgent` class
2. **Rule Component Customization**: Implement custom role assigners, decision makers, executors, or evaluators
3. **Configuration-Based Setup**: Specify different components and their parameters through configuration files

To extend or customize the task-solving framework, follow these steps:

1. Create a new implementation of the desired component
2. Register it with the appropriate registry
3. Reference it in your task configuration file

For implementation examples, see [Custom Task Implementation](#3.3).

## Integration with AgentVerse Core

The Task-Solving Architecture integrates with the core AgentVerse framework through:

1. Registry system for component registration and instantiation
2. Base agent architecture extended for task-specific functionality
3. Memory system for maintaining relevant information
4. LLM integration for generating responses

```mermaid
graph TD
    subgraph "Core Framework"
        Registry["Registry System"]
        LLM["LLM Integration"]
        Memory["Memory System"]
        BaseAgent["Base Agent Architecture"]
    end
    
    subgraph "Task-Solving Framework"
        TaskSolving["TaskSolving"]
        TasksolvingRule["TasksolvingRule"]
        TSAgents["Task-Solving Agents"]
    end
    
    Registry --> TaskSolving
    LLM --> TSAgents
    Memory --> TSAgents
    BaseAgent --> TSAgents
    TaskSolving --> TasksolvingRule
    TasksolvingRule --> TSAgents
```

Sources: [agentverse/agents/__init__.py:1-21](), [agentverse/environments/__init__.py:1-18](), [agentverse/tasks/__init__.py:1-5]()

---

# Page: Using the Task Solver

# Using the Task Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [MANIFEST.in](MANIFEST.in)
- [README_simulation_cases.md](README_simulation_cases.md)
- [README_tasksolving_cases.md](README_tasksolving_cases.md)
- [agentverse_command/__init__.py](agentverse_command/__init__.py)
- [agentverse_command/main_simulation_cli.py](agentverse_command/main_simulation_cli.py)
- [agentverse_command/main_tasksolving_cli.py](agentverse_command/main_tasksolving_cli.py)
- [data/mgsm/test_sample.jsonl](data/mgsm/test_sample.jsonl)
- [dataloader/humaneval.py](dataloader/humaneval.py)
- [requirements_local.txt](requirements_local.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide for configuring and running task-solving scenarios using AgentVerse's Task-Solving Framework. It explains how to use the task solver through the command-line interface, configure task parameters, and run different task-solving scenarios. For information about the underlying architecture of the task-solving system, see [Task-Solving Architecture](#3.1). For details on implementing custom tasks, see [Custom Task Implementation](#3.3).

## Getting Started with Task Solver

AgentVerse's task-solving framework enables multiple agents to collaborate on solving complex problems. The framework handles agent communication, task decomposition, and solution synthesis.

### Command-Line Interface

The primary way to use the task solver is through the command-line interface provided by AgentVerse. The CLI tool is installed when you install AgentVerse and is available as `agentverse-tasksolving`.

```bash
agentverse-tasksolving --task tasksolving/brainstorming
```

Additional options:
- `--task`: Specifies which task to run (default: "tasksolving/brainstorming")
- `--tasks_dir`: Custom directory for task configurations (default: agentverse/tasks)
- `--debug`: Enables debug logging

Sources: [agentverse_command/main_tasksolving_cli.py:1-35](). [setup.py:47-55]()

## Task-Solving Workflow

The task-solving process in AgentVerse follows a structured workflow where different specialized agents collaborate to solve a problem.

### Task-Solving Pipeline

```mermaid
graph TD
    subgraph "Task-Solving Pipeline"
        Task["Task Input"] --> TaskSolving["TaskSolving Class"]
        TaskSolving --> Initialization["Initialize Agents & Environment"]
        Initialization --> Pipeline["Execute Solution Pipeline"]
        Pipeline --> Output["Solution Output"]
    end

    subgraph "Agent Roles"
        RoleAssigner["RoleAssignerAgent"] --> |"Assigns roles"| SolverAgent["SolverAgent"]
        SolverAgent --> |"Generates solutions"| CriticAgent["CriticAgent"]
        CriticAgent --> |"Provides feedback"| EvaluatorAgent["EvaluatorAgent"]
        EvaluatorAgent --> |"Evaluates quality"| ManagerAgent["ManagerAgent"]
        ManagerAgent --> |"Coordinates effort"| ExecutorAgent["ExecutorAgent"]
        ExecutorAgent --> |"Executes final solution"| Solution["Final Solution"]
    end

    TaskSolving -.-> RoleAssigner
    Output -.-> Solution
```

The task-solving process begins when you initialize the `TaskSolving` class with a specific task. The system loads the appropriate configuration, initializes the agents and environment, and then executes the solution pipeline. Each agent plays a specialized role in the problem-solving process.

Sources: [agentverse_command/main_tasksolving_cli.py:29-31]()

### Agent Collaboration Model

```mermaid
classDiagram
    class TaskSolvingAgent {
        +name: str
        +llm: BaseLLM
        +memory: BaseMemory
        +solve_task()
    }
    
    class RoleAssignerAgent {
        +assign_roles()
    }
    
    class SolverAgent {
        +generate_solution()
    }
    
    class CriticAgent {
        +provide_feedback()
    }
    
    class EvaluatorAgent {
        +evaluate_solution()
    }
    
    class ManagerAgent {
        +coordinate_agents()
    }
    
    class ExecutorAgent {
        +execute_solution()
    }
    
    TaskSolvingAgent <|-- RoleAssignerAgent
    TaskSolvingAgent <|-- SolverAgent
    TaskSolvingAgent <|-- CriticAgent
    TaskSolvingAgent <|-- EvaluatorAgent
    TaskSolvingAgent <|-- ManagerAgent
    TaskSolvingAgent <|-- ExecutorAgent
```

Each specialized agent inherits from the base `TaskSolvingAgent` class and implements specific functionality needed for its role in the task-solving process.

Sources: High-Level System Architecture diagrams

## Running Task-Solving Scenarios

AgentVerse comes with several built-in task-solving scenarios that you can run directly.

### Default Tasks

| Task | Description | Command |
|------|-------------|---------|
| Brainstorming | Generate ideas for a given topic | `agentverse-tasksolving --task tasksolving/brainstorming` |
| MGSM | Solve grade-school math problems | `agentverse-tasksolving --task tasksolving/mgsm/gpt-3.5` |
| HumanEval | Solve coding problems | `agentverse-tasksolving --task tasksolving/humaneval/gpt-3.5` |

Sources: [agentverse_command/main_tasksolving_cli.py:13-17](), [dataloader/humaneval.py:1-21](), [data/mgsm/test_sample.jsonl:1]()

### Example: Running a Task-Solving Benchmark

AgentVerse also provides a benchmark tool for evaluating task-solving performance across various tasks and datasets:

```bash
agentverse-benchmark --task tasksolving/mgsm/gpt-3.5 --dataset_path data/mgsm/test_sample.jsonl --output_path results
```

This command runs the MGSM task-solving scenario on the provided dataset and saves the results to the specified output path.

Sources: [.github/workflows/test.yml:40-42](), [setup.py:47-55]()

## Configuration Parameters

When running task-solving scenarios, you can configure various parameters to customize the behavior.

### Task Configuration Structure

```mermaid
graph TD
    subgraph "Task Configuration"
        Config["Config YAML"] --> Agents["Agents Configuration"]
        Config --> Environment["Environment Configuration"]
        Config --> Task["Task Parameters"]
        
        Agents --> AgentTypes["Agent Types"]
        Agents --> LLM["Language Model Settings"]
        Agents --> Memory["Memory Configuration"]
        
        Environment --> Rules["Environment Rules"]
        Environment --> TaskFormat["Task Input/Output Format"]
        
        Task --> Dataset["Dataset Configuration"]
        Task --> Evaluation["Evaluation Metrics"]
    end
```

Task configurations are stored as YAML files in the `agentverse/tasks` directory. Each task has its own subdirectory with configuration files that define the agents, environment, and task parameters.

Sources: [MANIFEST.in:1-3]()

### Using Local Language Models

For users who want to run the task solver with local language models instead of API-based ones, AgentVerse provides support through the `local` installation extra:

```bash
pip install agentverse[local]
```

This installs additional dependencies for running local language models:

```
fschat[model_worker,webui]==0.2.30
```

When configuring your task, you can specify a local language model instead of an API-based one in the configuration file.

Sources: [requirements_local.txt:1-2](), [setup.py:43-46]()

## Example Use Cases

The task-solving framework is designed to handle various problem-solving scenarios. Here are some examples of what you can use it for:

1. **Math Problem Solving**: Solving complex mathematics problems by breaking them down into smaller steps.
2. **Code Generation**: Generating code based on natural language specifications.
3. **Brainstorming**: Collaboratively generating ideas on a topic.
4. **Analysis and Reasoning**: Breaking down complex reasoning tasks into manageable components.

Each of these use cases leverages the collaborative capabilities of multiple specialized agents to produce better results than a single agent approach.

Sources: [data/mgsm/test_sample.jsonl:1](), [dataloader/humaneval.py:1-21]()

## Troubleshooting and Debugging

When troubleshooting issues with the task solver, the `--debug` flag can be very helpful:

```bash
agentverse-tasksolving --task tasksolving/brainstorming --debug
```

This enables verbose logging that shows detailed information about each step of the task-solving process, including agent interactions, decision-making processes, and any errors that occur.

Sources: [agentverse_command/main_tasksolving_cli.py:18-26]()

---

By following this guide, you should now be able to use AgentVerse's task-solving framework to run various problem-solving scenarios. The framework's modular design allows for extensive customization to fit different use cases and requirements.

---

# Page: Custom Task Implementation

# Custom Task Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/initialization.py](agentverse/initialization.py)
- [dataloader/humaneval.py](dataloader/humaneval.py)

</details>



This document provides a comprehensive guide for implementing custom tasks within the AgentVerse Task-Solving Framework. You'll learn how to create, configure, and integrate new tasks for multi-agent problem-solving scenarios. For information about using existing tasks, see [Using the Task Solver](#3.2).

## Task System Overview

The Task-Solving Framework in AgentVerse allows users to define complex problem-solving tasks that are addressed collaboratively by multiple agents. Each task consists of a configuration, task-specific data, and optional custom components.

```mermaid
graph TD
    subgraph "Task Implementation"
        Config["Task Configuration
        (config.yaml)"] --> TaskSetup["Task Setup"]
        DataLoader["Task Data Loader"] --> TaskSetup
        CustomComponents["Custom Components
        (Output Parsers, etc.)"] --> TaskSetup
    end
    
    TaskSetup --> TaskSolver["Task Solver"]
    
    subgraph "TaskSolver Components"
        TaskSolver --> Agents["Task-Solving Agents"]
        TaskSolver --> Environment["Task Environment"]
        
        Agents --> RoleAssigner["Role Assigner Agent"]
        Agents --> Critic["Critic Agent"]
        Agents --> Solver["Solver Agent"]
        Agents --> Evaluator["Evaluator Agent"]
    end
    
    Environment --> Rules["Environment Rules"]
```

Sources: [agentverse/initialization.py:70-121]()

## Task Directory Structure

When implementing a custom task, you should follow a standardized directory structure within the AgentVerse framework:

```mermaid
graph TD
    TasksDir["tasks/"] --> MyTask["my_task/"]
    MyTask --> ConfigFile["config.yaml"]
    MyTask --> DataFile["data.json (optional)"]
    MyTask --> CustomScripts["custom_scripts/ (optional)"]
    
    subgraph "Custom Components (if needed)"
        CustomScripts --> CustomDataloader["dataloader.py"]
        CustomScripts --> CustomOutputParser["output_parser.py"]
    end
```

Sources: [agentverse/initialization.py:70-76]()

The directory structure must maintain this hierarchy for the AgentVerse initialization system to correctly locate and load your task configuration. The task root directory (`my_task/` in this example) should contain at minimum a `config.yaml` file.

## Creating a Task Configuration

The task configuration is the foundation of any custom task implementation. It defines the agents, environment, and task-specific parameters.

### Basic Configuration Structure

```yaml
name: "My Custom Task"
description: "Description of what the task does"
environment:
  env_type: "tasksolving"
  # Environment-specific parameters
agents:
  - agent_type: "role_assigner"
    # Agent-specific parameters
  - agent_type: "solver"
    # Agent-specific parameters
  # Additional agents as needed
```

The configuration is processed by the `prepare_task_config()` function in the initialization system, which automatically loads and configures all components specified in the YAML file.

Sources: [agentverse/initialization.py:94-121]()

### Configuring Agents

Each agent in the task configuration requires specific parameters:

```yaml
agents:
  - agent_type: "role_assigner"  # or any other agent type
    name: "Role Assigner"
    llm:
      llm_type: "gpt-4"  # or other LLM type
      model: "gpt-4"
      temperature: 0.7
      max_tokens: 1000
    memory:
      memory_type: "chat_history"
    memory_manipulator:
      memory_manipulator_type: "basic"
    output_parser:
      type: "role_assigner"  # Task-specific output parser
    # Other agent parameters
```

The initialization system will:
1. Load the appropriate memory implementation
2. Set up the LLM with specified parameters
3. Configure the memory manipulator
4. Load any required tools
5. Build the appropriate output parser

Sources: [agentverse/initialization.py:96-119]()

## Implementing Task-Specific Components

For more complex tasks, you may need to implement custom components that handle specialized functionality.

### Custom Data Loaders

Tasks often require loading task-specific data. You can create a custom data loader by extending the `DataLoader` base class:

```mermaid
classDiagram
    DataLoader <|-- CustomTaskLoader
    
    class DataLoader {
        +path: str
        +examples: List
        +load()
        +__init__(path)
    }
    
    class CustomTaskLoader {
        +load()
        +__init__(path)
    }
```

Example implementation based on HumanEval:

```python
from .dataloader import DataLoader
from . import dataloader_registry

@dataloader_registry.register("tasksolving/my_task")
class MyTaskLoader(DataLoader):
    def __init__(self, path: str):
        super().__init__(path)
    
    def load(self):
        # Custom loading logic
        # Populate self.examples
```

Sources: [dataloader/humaneval.py:1-21]()

### Custom Output Parsers

For tasks with specialized output formats, you can implement a custom output parser:

```mermaid
flowchart TD
    subgraph "Output Parser System"
        BaseParser["BaseOutputParser"] --> CustomParser["TaskSpecificOutputParser"]
        CustomParser --> Registration["Register with output_parser_registry"]
        Registration --> Usage["Used in Agent Config"]
    end
```

The output parser should be registered with the output parser registry and specified in the agent configuration:

```yaml
agents:
  - # other agent config
    output_parser:
      type: "my_custom_parser"
      # parser-specific parameters
```

Sources: [agentverse/initialization.py:110-119]()

## Registering Your Task

For AgentVerse to recognize and load your custom task, you need to ensure your task directory is properly located in the `tasks/` directory. The task will be automatically discovered when referenced by name.

```mermaid
sequenceDiagram
    participant User
    participant Initialization as AgentVerse Initialization
    participant TaskDir as Tasks Directory
    participant Components as Component Registries

    User->>Initialization: Request task "my_task"
    Initialization->>TaskDir: Look for my_task directory
    TaskDir-->>Initialization: Return task path
    Initialization->>TaskDir: Load config.yaml
    TaskDir-->>Initialization: Return configuration
    Initialization->>Components: Initialize agents, environment, etc.
    Components-->>Initialization: Return initialized components
    Initialization-->>User: Ready to run task
```

Sources: [agentverse/initialization.py:70-95]()

## Step-by-Step Example: Creating a Custom Task

Let's walk through the process of creating a simple custom evaluation task:

1. **Create the task directory structure**:
   ```
   tasks/
     my_evaluation_task/
       config.yaml
       data.json
   ```

2. **Create the configuration file** (`config.yaml`):
   ```yaml
   name: "My Evaluation Task"
   description: "A task to evaluate text quality"
   
   environment:
     env_type: "tasksolving"
   
   agents:
     - agent_type: "role_assigner"
       name: "Role Assigner"
       llm:
         llm_type: "gpt-4"
         model: "gpt-4"
         temperature: 0.2
       memory:
         memory_type: "chat_history"
       output_parser:
         type: "role_assigner"
     
     - agent_type: "critic"
       name: "Critic Agent"
       llm:
         llm_type: "gpt-4"
         model: "gpt-4"
         temperature: 0.7
       memory:
         memory_type: "chat_history"
       
     - agent_type: "solver"
       name: "Evaluator"
       llm:
         llm_type: "gpt-4"
         model: "gpt-4"
         temperature: 0.7
       memory:
         memory_type: "chat_history"
   ```

3. **Prepare your task data** (`data.json`):
   ```json
   [
     {
       "input": "Text to be evaluated",
       "criteria": "Evaluation criteria"
     }
   ]
   ```

4. **Run the task** using the task solver API:
   ```python
   from agentverse.tasks import TaskSolver
   
   solver = TaskSolver("my_evaluation_task")
   results = solver.solve()
   ```

Sources: [agentverse/initialization.py:70-121](), [dataloader/humaneval.py:1-21]()

## Advanced Task Customization

### Customizing the Task Environment

For more complex tasks, you may need to customize the task environment:

```yaml
environment:
  env_type: "tasksolving"
  rule:
    role_assigner:
      # Role assignment rules
    critic:
      # Critic behavior rules
    decision_maker:
      # Decision making rules
    executor:
      # Execution rules
```

### Integrating External Tools

Tasks can leverage external tools by configuring them in the agent configuration:

```yaml
agents:
  - # other agent config
    tools:
      - tool_name: "calculator"
        tool_url: "path/to/calculator/api"
      - tool_name: "web_search"
        tool_url: "path/to/search/api"
```

The `load_tools()` function will handle importing and configuring these tools for agent use.

Sources: [agentverse/initialization.py:49-56]()

### Multi-Stage Tasks

Complex tasks can be broken down into multiple stages by creating subdirectories:

```mermaid
graph TD
    MainTask["main_task/"] --> Stage1["stage1/"]
    MainTask --> Stage2["stage2/"]
    
    Stage1 --> Config1["config.yaml"]
    Stage2 --> Config2["config.yaml"]
```

Each stage can be configured with different agents, environments, and rules, allowing for multi-step problem-solving.

Sources: [agentverse/initialization.py:77-89]()

## Troubleshooting Custom Tasks

Common issues when implementing custom tasks include:

1. **Task not found**: Ensure your task directory is correctly placed in the `tasks/` directory and the name matches exactly.

2. **Configuration errors**: Validate your YAML syntax and ensure all required fields are present.

3. **Component registration**: If using custom components (data loaders, output parsers), ensure they are properly registered with their respective registries.

4. **Path resolution**: Make sure all file paths in your configuration are correctly specified relative to the task directory.

When an error occurs, the initialization system will provide specific error messages to help diagnose the issue.

Sources: [agentverse/initialization.py:75-93]()

---

# Page: Simulation Framework

# Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/__init__.py](agentverse/__init__.py)
- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/tasksolving_agent/__init__.py](agentverse/agents/tasksolving_agent/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/simulation_env/basic.py](agentverse/environments/simulation_env/basic.py)
- [agentverse/environments/simulation_env/prisoner_dilemma.py](agentverse/environments/simulation_env/prisoner_dilemma.py)
- [agentverse/environments/simulation_env/reflection.py](agentverse/environments/simulation_env/reflection.py)
- [agentverse/environments/simulation_env/rules/__init__.py](agentverse/environments/simulation_env/rules/__init__.py)
- [agentverse/environments/simulation_env/rules/base.py](agentverse/environments/simulation_env/rules/base.py)
- [agentverse/message.py](agentverse/message.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)

</details>



The Simulation Framework is a core component of AgentVerse that enables multi-agent interaction simulations. This framework allows users to create and run simulation scenarios where multiple AI agents can converse, interact, and collaborate in controlled environments with defined rules. Unlike the [Task-Solving Framework](#3), which focuses on problem-solving with specialized roles, the Simulation Framework emphasizes realistic agent interactions in various scenarios.

## Overview

The Simulation Framework provides infrastructure for:
- Setting up simulation environments with customizable rules
- Managing multiple agents with different capabilities
- Controlling turn-taking, visibility, and message passing
- Tracking simulation state and progression

```mermaid
graph TD
    subgraph "Simulation Framework"
        Simulation["Simulation Class"] --> |orchestrates| Environment["Simulation Environment"]
        Environment --> |contains| SimAgents["Simulation Agents"]
        Environment --> |applies| SimRules["Simulation Rules"]
        
        SimRules --> |includes| Order["Order Component"]
        SimRules --> |includes| Visibility["Visibility Component"]
        SimRules --> |includes| Selector["Selector Component"]
        SimRules --> |includes| Updater["Updater Component"]
        SimRules --> |includes| Describer["Describer Component"]
        
        SimAgents --> |generate| Messages["Messages"]
        Environment --> |processes| Messages
    end
```

Sources:
- [agentverse/__init__.py:16-17]()
- [agentverse/environments/simulation_env/basic.py:20-102]()
- [agentverse/environments/simulation_env/rules/base.py:31-99]()

## Architecture

The Simulation Framework centers around the `Simulation` class that manages the entire simulation process. This class works with environment classes, agent classes, and rule components to create a structured interaction system.

### Class Structure

```mermaid
classDiagram
    class Simulation {
        +run()
    }
    
    class BaseEnvironment {
        +agents: List[BaseAgent]
        +rule: Rule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +rule_params: Dict
        +step()
        +reset()
        +is_done()
    }
    
    class SimulationRule {
        +order: BaseOrder
        +visibility: BaseVisibility
        +selector: BaseSelector
        +updater: BaseUpdater
        +describer: BaseDescriber
        +get_next_agent_idx()
        +update_visible_agents()
        +select_message()
        +update_memory()
        +get_env_description()
        +reset()
    }
    
    class BaseAgent {
        +name: str
        +memory: BaseMemory
        +step()
        +astep()
        +reset()
    }
    
    class Message {
        +content: Any
        +sender: str
        +receiver: Set[str]
        +sender_agent: object
        +tool_response: List[Tuple]
    }
    
    Simulation --> BaseEnvironment: uses
    BaseEnvironment --> BaseAgent: contains
    BaseEnvironment --> SimulationRule: applies
    BaseEnvironment --> Message: processes
    BaseAgent --> Message: generates
```

Sources:
- [agentverse/__init__.py:16]()
- [agentverse/environments/base.py]() (referenced but not provided)
- [agentverse/environments/simulation_env/basic.py:20-102]()
- [agentverse/environments/simulation_env/rules/base.py:31-99]()
- [agentverse/message.py:7-12]()

## Simulation Environments

The framework provides various environment implementations, each tailored for specific simulation scenarios.

### Environment Types

| Environment | Description | Key Features |
|-------------|-------------|--------------|
| `BasicEnvironment` | A simple environment for agent conversations | Turn-based agent interactions, basic rule application |
| `ReflectionEnvironment` | Environment for Observation-Planning-Reflection | Time-tracking features, reflective reasoning support |
| `PokemonEnvironment` | Game-like environment simulating Pokemon interactions | Game mechanics, character interactions |
| `PrisonerDilemmaEnvironment` | Environment for the Prisoner's Dilemma scenario | Special agent handling for the dilemma scenario |
| `SdeTeamEnvironment` | Software development team simulation | Role-based team interactions |

Sources:
- [agentverse/environments/__init__.py:11-16]()
- [agentverse/environments/simulation_env/basic.py:20-102]()
- [agentverse/environments/simulation_env/reflection.py:23-129]()
- [agentverse/environments/simulation_env/prisoner_dilemma.py:16-49]()

### Environment Workflow

The core simulation logic is implemented in the `step()` method of environment classes:

```mermaid
sequenceDiagram
    participant E as Environment
    participant R as Rule
    participant A as Agents
    
    E->>R: get_next_agent_idx()
    R-->>E: agent_ids
    
    E->>R: get_env_description()
    R-->>E: env_descriptions
    
    E->>A: astep(env_descriptions)
    A-->>E: messages
    
    E->>R: select_message(messages)
    R-->>E: selected_messages
    
    E->>E: print_messages()
    
    E->>R: update_memory()
    E->>R: update_visible_agents()
    
    E->>E: cnt_turn += 1
```

Sources:
- [agentverse/environments/simulation_env/basic.py:57-84]()
- [agentverse/environments/simulation_env/reflection.py:71-106]()

## Rules System

The Rules System is a crucial part that controls agent interactions and environment dynamics. It's composed of five key components:

### Rule Components

1. **Order**: Controls the turn-taking mechanism, determining which agents act next
2. **Visibility**: Manages which agents can observe each other
3. **Selector**: Filters and selects messages that are processed by the environment
4. **Updater**: Handles updates to agent memories based on messages
5. **Describer**: Generates environment descriptions for each agent

```mermaid
graph TD
    SimRule["SimulationRule"] --> Order["Order Component"]
    SimRule --> Visibility["Visibility Component"]
    SimRule --> Selector["Selector Component"]
    SimRule --> Updater["Updater Component"]
    SimRule --> Describer["Describer Component"]
    
    Order --> |"get_next_agent_idx()"| Sequence["Sequential/Random/Custom order"]
    Visibility --> |"update_visible_agents()"| VisibilityControl["Controls who sees whom"]
    Selector --> |"select_message()"| MessageFiltering["Filters messages"]
    Updater --> |"update_memory()"| MemoryUpdates["Updates agent memories"]
    Describer --> |"get_env_description()"| EnvInfo["Generates environment info"]
```

Sources:
- [agentverse/environments/simulation_env/rules/base.py:31-99]()
- [agentverse/environments/__init__.py:3-8]()

## Simulation Agents

The framework uses several specialized agent types designed for simulation scenarios:

| Agent Type | Description |
|------------|-------------|
| `ConversationAgent` | Basic agent that can engage in dialogue |
| `ToolAgent` | Agent that can use tools to interact with the environment |
| `ReflectionAgent` | Agent with reflection capabilities for improved reasoning |
| `PrisonerAgent` | Specialized agent for the Prisoner's Dilemma scenario |
| `PoliceAgent` | Counterpart to the Prisoner agent in the Dilemma scenario |

Sources:
- [agentverse/agents/__init__.py:7-14]()

## Message System

Agents communicate via `Message` objects, which contain:

- **content**: The actual message content
- **sender**: Identifier of the sending agent
- **receiver**: Set of recipient agent identifiers
- **sender_agent**: Reference to the sender agent object
- **tool_response**: Any responses from tool usage

Messages are processed by the environment's rule system to control visibility and delivery.

Sources:
- [agentverse/message.py:7-12]()

## Simulation Execution Flow

The typical flow of a simulation involves:

1. **Initialization**: Setting up agents, environment, and rules
2. **Execution**: Running the simulation for a specified number of turns
3. **Termination**: Ending the simulation when conditions are met

```mermaid
graph TD
    subgraph "Simulation Execution"
        Init["Initialize Simulation"] --> Config["Configure Environment & Agents"]
        Config --> Rules["Set up Rules"]
        Rules --> Run["Run Simulation"]
        
        Run --> |"step()"| AgentSelection["Select Agents to Act"]
        AgentSelection --> EnvDescription["Generate Environment Descriptions"]
        EnvDescription --> AgentAction["Agents Generate Messages"]
        AgentAction --> MessageSelection["Select Valid Messages"]
        MessageSelection --> MemoryUpdate["Update Agent Memories"]
        MemoryUpdate --> VisibilityUpdate["Update Agent Visibility"]
        VisibilityUpdate --> CheckComplete["Check if Simulation Complete"]
        
        CheckComplete -->|"Not Done"| AgentSelection
        CheckComplete -->|"Done"| End["End Simulation"]
    end
```

Sources:
- [agentverse/__init__.py:16-24]()
- [agentverse/environments/simulation_env/basic.py:57-101]()

## Configuration

Simulations are typically configured using YAML configuration files that specify:

- Agent properties (name, role, capabilities)
- Environment type and parameters
- Rule components and their parameters
- Simulation parameters (max turns, etc.)

The configuration is processed by the initialization system to create the appropriate instances of agents, environments, and rules.

Sources:
- [agentverse/__init__.py:17-24]()
- [agentverse/environments/simulation_env/basic.py:41-55]()
- [agentverse/environments/simulation_env/reflection.py:54-69]()

## Integration with Other Systems

The Simulation Framework integrates with other AgentVerse components:

- **Memory System**: Agents use various memory types to store and retrieve information
- **LLM Integration**: Agents leverage language models for generating responses
- **Registry System**: Components are registered and instantiated through the registry pattern

For more details on built-in simulations, see [Built-in Simulations](#4.2) and [Creating Custom Simulations](#4.3).

Sources:
- [agentverse/__init__.py:1-24]()
- [agentverse/agents/__init__.py:2-4]()
- [agentverse/environments/__init__.py:1-5]()

---

# Page: Simulation Architecture

# Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/__init__.py](agentverse/__init__.py)
- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/tasksolving_agent/__init__.py](agentverse/agents/tasksolving_agent/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/simulation_env/basic.py](agentverse/environments/simulation_env/basic.py)
- [agentverse/environments/simulation_env/prisoner_dilemma.py](agentverse/environments/simulation_env/prisoner_dilemma.py)
- [agentverse/environments/simulation_env/reflection.py](agentverse/environments/simulation_env/reflection.py)
- [agentverse/environments/simulation_env/rules/__init__.py](agentverse/environments/simulation_env/rules/__init__.py)
- [agentverse/environments/simulation_env/rules/base.py](agentverse/environments/simulation_env/rules/base.py)
- [agentverse/message.py](agentverse/message.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)

</details>



This document details the components and workflow of the simulation system in AgentVerse. The simulation framework enables multi-agent interaction scenarios where agents can communicate and interact based on predefined rules. For information about solving specific tasks collaboratively with agents, see the [Task-Solving Framework](#3).

## Overview

The Simulation Architecture in AgentVerse provides a flexible environment for setting up multi-agent simulations. It consists of environments that orchestrate agent interactions, rule systems that control the simulation flow, and specialized simulation agents that can engage in conversations or use tools.

### Simulation Components Diagram

```mermaid
graph TD
    Simulation["Simulation"] --> |"uses"| SimEnvironment["SimulationEnvironment"]
    SimEnvironment --> |"contains"| SimAgents["Simulation Agents"]
    SimEnvironment --> |"applies"| SimRules["Simulation Rule"]
    
    SimRules --> |"has components"| Order["Order"]
    SimRules --> |"has components"| Visibility["Visibility"]
    SimRules --> |"has components"| Selector["Selector"]
    SimRules --> |"has components"| Updater["Updater"]
    SimRules --> |"has components"| Describer["Describer"]
    
    SimAgents --> |"use"| Memory["Memory"]
    SimAgents --> |"use"| LLM["Language Models"]
    
    SimEnvironment --> |"produces"| Messages["Messages"]
    SimAgents --> |"generate"| Messages
```

Sources: [agentverse/__init__.py:16-17](), [agentverse/environments/simulation_env/basic.py:20-102](), [agentverse/environments/simulation_env/rules/base.py:32-99]()

## Core Classes and Architecture

### Environment Hierarchy

The Simulation Architecture is built around different types of environments that inherit from `BaseEnvironment`. These environments handle the orchestration of agent interactions.

```mermaid
classDiagram
    class BaseEnvironment {
        +agents: List[BaseAgent]
        +rule: SimulationRule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +rule_params: Dict
        +step() List[Message]
        +reset()
        +is_done() bool
    }
    
    class BasicEnvironment {
        +step() List[Message]
        +reset()
        +is_done() bool
    }
    
    class ReflectionEnvironment {
        +current_time: datetime
        +time_delta: int
        +step() List[Message]
        +reset()
        +is_done() bool
        +tick_tock()
    }
    
    class PokemonEnvironment
    class PrisonerDilemmaEnvironment
    class SdeTeamEnvironment
    class SdeTeamGivenTestsEnvironment
    
    BaseEnvironment <|-- BasicEnvironment
    BaseEnvironment <|-- ReflectionEnvironment
    BaseEnvironment <|-- PokemonEnvironment
    BaseEnvironment <|-- PrisonerDilemmaEnvironment
    BaseEnvironment <|-- SdeTeamEnvironment
    BaseEnvironment <|-- SdeTeamGivenTestsEnvironment
```

Sources: [agentverse/environments/__init__.py:8-18](), [agentverse/environments/simulation_env/basic.py:20-102](), [agentverse/environments/simulation_env/reflection.py:23-130]()

### Simulation Agents

The simulation framework uses specialized agent types that inherit from `BaseAgent`. These agents can participate in simulations, respond to prompts, and interact with each other.

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +step(env_description: str) Message
        +astep(env_description: str) Message
        +reset()
    }
    
    class ConversationAgent {
        +respond(env_description: str) str
    }
    
    class ToolAgent {
        +respond(env_description: str) str
        +_call_tool() str
    }
    
    class ReflectionAgent {
        +respond(env_description: str) str
    }
    
    class PrisonerAgent
    class PoliceAgent
    
    BaseAgent <|-- ConversationAgent
    BaseAgent <|-- ToolAgent
    BaseAgent <|-- ReflectionAgent
    BaseAgent <|-- PrisonerAgent
    BaseAgent <|-- PoliceAgent
```

Sources: [agentverse/agents/__init__.py:7-21]()

### Simulation Rule System

The rule system is a core component that controls different aspects of the simulation, such as speaking order, visibility between agents, and message selection.

```mermaid
classDiagram
    class SimulationRule {
        +order: BaseOrder
        +visibility: BaseVisibility
        +selector: BaseSelector
        +updater: BaseUpdater
        +describer: BaseDescriber
        +get_next_agent_idx() List[int]
        +update_visible_agents() None
        +select_message() List[Message]
        +update_memory() None
        +get_env_description() List[str]
        +reset() None
    }
    
    class BaseOrder {
        +get_next_agent_idx() List[int]
        +reset() None
    }
    
    class BaseVisibility {
        +update_visible_agents() None
        +reset() None
    }
    
    class BaseSelector {
        +select_message() List[Message]
        +reset() None
    }
    
    class BaseUpdater {
        +update_memory() None
        +reset() None
    }
    
    class BaseDescriber {
        +get_env_description() List[str]
        +reset() None
    }
    
    SimulationRule *-- BaseOrder
    SimulationRule *-- BaseVisibility
    SimulationRule *-- BaseSelector
    SimulationRule *-- BaseUpdater
    SimulationRule *-- BaseDescriber
```

Sources: [agentverse/environments/simulation_env/rules/base.py:32-99](), [agentverse/__init__.py:3-7]()

### Message Structure

Messages are the primary means of communication between agents in the simulation.

```mermaid
classDiagram
    class Message {
        +content: Any
        +sender: str
        +receiver: Set[str]
        +sender_agent: object
        +tool_response: List[Tuple[AgentAction, str]]
    }
```

Sources: [agentverse/message.py:7-13]()

## Simulation Workflow

The simulation workflow is orchestrated by the environment's `step()` method, which performs the following operations:

```mermaid
sequenceDiagram
    participant Environment as "SimulationEnvironment"
    participant Rule as "SimulationRule"
    participant Agents as "SimulationAgents"
    
    Environment->>Rule: get_next_agent_idx()
    Rule-->>Environment: agent_ids
    
    Environment->>Rule: get_env_description()
    Rule-->>Environment: env_descriptions
    
    Environment->>Agents: astep(env_description)
    Agents-->>Environment: messages
    
    Environment->>Rule: select_message(messages)
    Rule-->>Environment: selected_messages
    
    Environment->>Environment: print_messages(selected_messages)
    
    Environment->>Rule: update_memory()
    Environment->>Rule: update_visible_agents()
    
    Environment->>Environment: cnt_turn += 1
    
    Note over Environment: Check if simulation is done (cnt_turn >= max_turns)
```

Sources: [agentverse/environments/simulation_env/basic.py:57-84](), [agentverse/environments/simulation_env/reflection.py:71-106]()

## Environment Initialization

Environment initialization follows a pattern where rule components (Order, Visibility, Selector, Updater, Describer) are configured and assembled into a `SimulationRule` object.

```mermaid
graph TD
    subgraph "Environment Initialization"
        A["Extract rule_config"] --> B["Configure order"]
        A --> C["Configure visibility"]
        A --> D["Configure selector"]
        A --> E["Configure updater"]
        A --> F["Configure describer"]
        
        B & C & D & E & F --> G["Create SimulationRule instance"]
        G --> H["Initialize Environment with rule and other parameters"]
    end
```

Sources: [agentverse/environments/simulation_env/basic.py:41-55](), [agentverse/environments/simulation_env/reflection.py:54-69]()

## Rule Components

Each rule component has a specific responsibility in the simulation:

| Component | Responsibility | Method |
|-----------|----------------|--------|
| Order | Determines which agent(s) should act next | `get_next_agent_idx()` |
| Visibility | Controls which agents can see each other | `update_visible_agents()` |
| Selector | Filters and selects valid messages | `select_message()` |
| Updater | Updates agent memories with messages | `update_memory()` |
| Describer | Generates environment descriptions | `get_env_description()` |

Sources: [agentverse/environments/simulation_env/rules/base.py:65-91]()

## Environment Reset and Termination

The simulation environment provides methods for resetting the simulation and determining when it's complete:

- `reset()`: Resets the environment, agents, and rules to their initial state
- `is_done()`: Checks if the simulation has reached its end condition (typically when the turn count exceeds the maximum)

Sources: [agentverse/environments/simulation_env/basic.py:92-101](), [agentverse/environments/simulation_env/reflection.py:113-123]()

## Specialized Environments

AgentVerse includes several specialized simulation environments:

### ReflectionEnvironment

The `ReflectionEnvironment` extends the basic environment with time-tracking capabilities. It adds:
- `current_time`: Tracks the current simulation time
- `time_delta`: Specifies how much time advances per step
- `tick_tock()`: Method to advance the simulation time

Sources: [agentverse/environments/simulation_env/reflection.py:23-130]()

### PrisonerDilemmaEnvironment

The `PrisonerDilemmaEnvironment` is a specialized environment for simulating prisoner's dilemma scenarios with `PrisonerAgent` and `PoliceAgent`.

Sources: [agentverse/environments/simulation_env/prisoner_dilemma.py:16-49]()

## Integration with the Larger System

The simulation system is one of two primary frameworks in AgentVerse, alongside the task-solving framework. It is used when creating multi-agent interaction scenarios rather than collaborative problem-solving tasks.

For more information about the built-in simulations, see [Built-in Simulations](#4.2).
For guidance on creating custom simulations, see [Creating Custom Simulations](#4.3).

Sources: [agentverse/__init__.py:16-24]()

---

# Page: Built-in Simulations

# Built-in Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/simulation_agent/prisoner_dilemma.py](agentverse/agents/simulation_agent/prisoner_dilemma.py)
- [agentverse/agents/simulation_agent/tool.py](agentverse/agents/simulation_agent/tool.py)
- [agentverse/environments/simulation_env/pokemon.py](agentverse/environments/simulation_env/pokemon.py)
- [agentverse/environments/simulation_env/rules/order/classroom.py](agentverse/environments/simulation_env/rules/order/classroom.py)
- [agentverse/environments/simulation_env/sde_team.py](agentverse/environments/simulation_env/sde_team.py)
- [agentverse/environments/simulation_env/sde_team_given_tests.py](agentverse/environments/simulation_env/sde_team_given_tests.py)
- [agentverse/memory_manipulator/basic.py](agentverse/memory_manipulator/basic.py)
- [agentverse/output_parser/output_parser.py](agentverse/output_parser/output_parser.py)
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml](agentverse/tasks/simulation/math_problem_2players_tools/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml](agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml)
- [ui/dist/assets/may.png](ui/dist/assets/may.png)
- [ui/dist/assets/tilemaps/json/town.json](ui/dist/assets/tilemaps/json/town.json)
- [ui/src/classes/npc.ts](ui/src/classes/npc.ts)
- [ui/src/scenes/town/town.ts](ui/src/scenes/town/town.ts)
- [ui/src/utils.ts](ui/src/utils.ts)

</details>



This page documents the pre-built simulation scenarios available in AgentVerse. These simulations showcase different agent interaction patterns and environments, serving as both examples and ready-to-use templates for your own projects. For information on creating custom simulations, see [Creating Custom Simulations](#4.3).

## Overview of Simulation Architecture

AgentVerse simulations are built on a common architecture that defines how agents interact within a structured environment. Each simulation defines specialized agent types, environment rules, and interaction patterns.

```mermaid
flowchart TD
    subgraph "Simulation Environment"
        Environment["BaseEnvironment"] --> |contains| Agents["Simulation Agents"]
        Environment --> |applies| Rules["Rule Components"]
        Environment --> |manages| State["Environment State"]
        
        Rules --> Order["Order Rule"]
        Rules --> Visibility["Visibility Rule"]
        Rules --> Selector["Selector Rule"]
        Rules --> Updater["Updater Rule"]
        Rules --> Describer["Describer Rule"]
    end
    
    Agents --> |use| Tools["Tools"]
    Agents --> |have| Memory["Memory"]
    Agents --> |use| LLMs["Language Models"]
    
    User --> |interacts with| Environment
    Config["Configuration Files"] --> |initializes| Environment
    
    step["Environment.step()"] --> |gets next agent| Order
    step --> |generates description| Describer
    step --> |agent.astep| Agents
    step --> |selects messages| Selector
    step --> |updates memory| Updater
    step --> |updates visibility| Visibility
```

Sources: 
- [agentverse/environments/simulation_env/pokemon.py:17-182]()
- [agentverse/environments/simulation_env/sde_team.py:19-139]()

Each simulation follows a core pattern where:

1. The `step()` method coordinates agent actions
2. Rules determine interaction patterns 
3. Agents generate messages based on prompts
4. The environment maintains state and coordinates message flow

## Available Simulations

AgentVerse includes the following built-in simulations:

| Simulation | Description | Key Features |
|------------|-------------|--------------|
| NLP Classroom | Professor teaching NLP to students | Classroom dynamics, hand-raising mechanism, tools |
| SDE Team | Software development team collaboration | Tool usage, code generation, team roles |
| Pokemon Game | Pokemon character interactions | Location-based movement, character interactions |
| Prisoner's Dilemma | Classic game theory scenario | Interrogation patterns, strategic decision-making |
| Math Problem | Turn-based math problem solving | Tool-assisted problem solving, competition |

Sources:
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-213]()
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:1-119]()
- [agentverse/agents/simulation_agent/prisoner_dilemma.py:18-168]()

## NLP Classroom Simulation

### Overview

The NLP Classroom simulation creates a classroom environment where a professor teaches students about NLP topics, particularly focusing on Transformer architecture. Students can raise hands, ask questions, and the professor can call on them to speak.

```mermaid
sequenceDiagram
    participant Professor
    participant Student1 as "Student Oliver"
    participant Student2 as "Student Amelia"
    
    Professor->>Professor: Initial lecture
    Student1->>Professor: [RaiseHand]
    Professor->>Student1: [CallOn] Yes, Oliver
    Student1->>Professor: Question about transformers
    Professor->>Student1: Answer and continue lecture
    Student2->>Professor: [RaiseHand]
    Professor->>Student2: [CallOn] Yes, Amelia
    Student2->>Professor: Question about attention mechanism
    Professor->>Student2: Answer and continue lecture
    
    Note over Professor,Student2: Group Discussion
    Professor->>All: [GroupDiscuss] Discuss RNN drawbacks
    Student1->>All: Thoughts on RNN issues
    Student2->>All: Additional perspectives
    Professor->>All: Summarize discussion and continue
```

Sources:
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-213]()
- [agentverse/output_parser/output_parser.py:60-86]()
- [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml:1-217]()

### Agent Types and Interactions

The NLP Classroom simulation includes two primary agent types:

1. **Professor Agent**: Leads the lecture, calls on students, and answers questions
2. **Student Agents**: Can listen, raise hands, ask questions, and use tools to research topics

The classroom follows a structured interaction pattern managed by `ClassroomOrder` rule:

1. Professor speaks first
2. Students can raise hands while professor speaks
3. Professor can call on a student
4. Called student can speak/ask a question
5. Group discussions allow multiple students to share thoughts

Students have access to research tools (like Bing search) to enhance their learning experience and ask more informed questions.

Sources:
- [agentverse/environments/simulation_env/rules/order/classroom.py:14-101]()
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-213]()

## SDE Team Simulation

### Overview

The SDE Team simulation creates a software development environment where multiple agents collaborate on coding tasks. This simulation demonstrates how agents can work together on technical problems, use tools for code execution, and follow software development workflows.

```mermaid
flowchart TD
    subgraph "SDE Team Environment"
        SdeTeamEnvironment["SdeTeamEnvironment"] --> |contains| SdeAgents["Team Members"]
        SdeTeamEnvironment --> |uses| CodeTools["Code Tools"]
        SdeTeamEnvironment --> |tracks| Code["Generated Code"]
        
        SdeAgents --> Engineer["Software Engineer"]
        SdeAgents --> Lead["Tech Lead"]
        SdeAgents --> Tester["Tester"]
        
        CodeTools --> CodeInterpreter["Code Interpreter"]
        CodeTools --> UnitTests["Unit Tests"]
    end
    
    Task["Coding Task"] --> SdeTeamEnvironment
    SdeTeamEnvironment --> |produces| Solution["Code Solution"]
    
    Lead --> |plans| TaskBreakdown["Task Breakdown"]
    Engineer --> |implements| Implementation["Implementation"]
    Tester --> |validates| TestCases["Test Cases"]
    
    Implementation --> UnitTests
    UnitTests --> |feedback| Engineer
```

Sources:
- [agentverse/environments/simulation_env/sde_team.py:19-139]()
- [agentverse/environments/simulation_env/sde_team_given_tests.py:18-129]()

### Key Components

The SDE Team simulation includes these key components:

1. **Code Tools Integration**: Agents can execute code through tools like `code_interpreter`
2. **Team Roles**: Different agents have specialized roles in the development process
3. **Feedback Loop**: Test results feed back into the development process
4. **Memory System**: Agents maintain memory of previous interactions and code snippets

The simulation continues until either reaching the maximum turn count or when the team considers the solution complete (setting the `end_flag` parameter).

Sources:
- [agentverse/environments/simulation_env/sde_team.py:19-139]()
- [agentverse/environments/simulation_env/sde_team_given_tests.py:18-129]()

## Pokemon Simulation

### Overview

The Pokemon simulation creates a game-like environment with Pokemon characters who can move between locations and interact with each other. This simulation showcases agent movement, location-based state management, and character-driven interactions.

```mermaid
flowchart TD
    subgraph "Pokemon Environment"
        PokemonEnvironment["PokemonEnvironment"] --> |contains| PokemonAgents["Character Agents"]
        PokemonEnvironment --> |manages| Locations["Location Map"]
        PokemonEnvironment --> |tracks| Time["Game Time"]
        
        Locations --> |contains| LocationsToAgents["Agents per Location"]
        PokemonAgents --> |use| Actions["Actions (MoveTo/Speak)"]
    end
    
    User["Player (Brendan)"] --> |interacts with| PokemonAgents
    PokemonEnvironment --> |renders in| TownScene["Town Scene (UI)"]
    
    Actions --> MoveTo["MoveTo Action"]
    Actions --> Speak["Speak Action"]
    
    MoveTo --> |updates| LocationsToAgents
    Speak --> |creates| Dialogue["Character Dialogue"]
    
    PokemonEnvironment --> |step loop| NextState["Next Game State"]
```

Sources:
- [agentverse/environments/simulation_env/pokemon.py:17-223]()
- [ui/src/scenes/town/town.ts:17-577]()
- [ui/src/classes/npc.ts:13-246]()

### Game Mechanics

The Pokemon simulation includes:

1. **Location System**: Characters exist in specific locations and can move between them
2. **Time Progression**: Game time advances with each step
3. **Character Actions**: 
   - `MoveTo`: Characters can move to different locations
   - `Speak`: Characters can speak to other characters
4. **Player Interaction**: A human player can interact with agents through the UI

The simulation features a visual UI component that renders the game world using Phaser.js, allowing for a more immersive experience than text-only simulations.

Sources:
- [agentverse/environments/simulation_env/pokemon.py:17-223]()
- [ui/src/scenes/town/town.ts:17-577]()

## Prisoner's Dilemma Simulation

### Overview

The Prisoner's Dilemma simulation recreates the classic game theory scenario where two prisoners must decide whether to cooperate with each other or betray one another. This simulation demonstrates strategic decision-making and agent psychology.

```mermaid
sequenceDiagram
    participant Police
    participant Prisoner1 as "Prisoner 1"
    participant Prisoner2 as "Prisoner 2"
    
    Police->>Prisoner1: Explain rules and options
    Police->>Prisoner2: Explain rules and options
    Prisoner1->>Prisoner2: Attempt to establish trust
    Prisoner2->>Prisoner1: Respond to trust attempt
    Prisoner1->>Prisoner2: Discuss strategy
    Prisoner2->>Prisoner1: Discuss counterstrategy
    Police->>Prisoner1: Request final decision
    Prisoner1->>Police: Decision (Silent/Testify)
    Police->>Prisoner2: Request final decision
    Prisoner2->>Police: Decision (Silent/Testify)
    Police->>All: Announce outcome and sentences
```

Sources:
- [agentverse/output_parser/output_parser.py:233-290]()
- [agentverse/agents/simulation_agent/prisoner_dilemma.py:18-168]()

### Agent Types and Rules

The simulation includes specialized agent types:

1. **PoliceAgent**: Explains rules, manages the interrogation process, and makes final judgments
2. **PrisonerAgent**: Makes strategic decisions based on personality and relationship with the other prisoner

Key features include:

- **Personality System**: Prisoners have defined personalities that influence their decisions
- **Relationship Dynamics**: The relationship between prisoners affects trust and cooperation
- **Multi-round Negotiation**: Prisoners can communicate before making final decisions
- **Outcome Calculation**: Final sentences are determined based on the classic prisoner's dilemma payoff matrix

Sources:
- [agentverse/agents/simulation_agent/prisoner_dilemma.py:18-168]()
- [agentverse/output_parser/output_parser.py:233-290]()

## Math Problem Simulation

### Overview

The Math Problem simulation creates a turn-based environment where agents compete in solving arithmetic challenges. This simulation demonstrates tool usage for problem-solving and competitive agent interactions.

```mermaid
sequenceDiagram
    participant Alice
    participant Bob
    participant Tool as "WolframAlpha Tool"
    
    Alice->>Bob: Present a math problem
    Bob->>Tool: Query to solve problem
    Tool->>Bob: Solution information
    Bob->>Alice: Answer & present new problem
    Alice->>Tool: Query to solve problem
    Tool->>Alice: Solution information
    Alice->>Bob: Answer & present new problem
    Note over Alice,Bob: Continue until max turns or error
```

Sources:
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:1-119]()
- [agentverse/agents/simulation_agent/tool.py:30-179]()

### Key Components

This simulation showcases:

1. **Tool Integration**: Agents use the WolframAlpha tool to help solve complex problems
2. **Turn-based Competition**: Agents alternate between solving and presenting problems
3. **Strategic Thinking**: Agents can present increasingly difficult problems to challenge opponents
4. **Memory Management**: Agents track previous problems and solutions

The tool agent implementation allows agents to:
- Call external tools to gather information
- Incorporate tool results into their reasoning
- Maintain a memory of previous tool usage

Sources:
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:1-119]()
- [agentverse/agents/simulation_agent/tool.py:30-179]()

## Using Built-in Simulations

To use a built-in simulation, you need to:

1. Choose a simulation type from the available options
2. Configure any simulation-specific parameters
3. Run the simulation using the AgentVerse CLI or API

Example configuration structure for the NLP Classroom simulation:

```yaml
name: NLP Classroom 3 Players with Tools

environment:
  env_type: sim-basic
  max_turns: 30
  rule:
    order:
      type: classroom
    visibility:
      type: all
    selector:
      type: classroom
    updater:
      type: basic
    describer:
      type: basic

agents:
  - agent_type: conversation
    name: Professor Michael
    role_description: "..."
    prompt_template: "..."
    # Additional agent configuration
  
  - agent_type: tool
    name: Student Oliver
    role_description: "..."
    prompt_template: "..."
    tools:
      - tool_name: "bing_search"
        tool_url: "http://127.0.0.1:8079/tools/bing_search/"
    # Additional agent configuration
```

Sources:
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-213]()
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:1-119]()

For more detailed information on each simulation, see the respective subsections in the wiki:
- [NLP Classroom Simulation](#4.2.1)
- [SDE Team Simulation](#4.2.2)
- [Pokemon Game Simulation](#4.2.3)

---

# Page: NLP Classroom Simulation

# NLP Classroom Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/simulation_agent/prisoner_dilemma.py](agentverse/agents/simulation_agent/prisoner_dilemma.py)
- [agentverse/agents/simulation_agent/tool.py](agentverse/agents/simulation_agent/tool.py)
- [agentverse/environments/simulation_env/pokemon.py](agentverse/environments/simulation_env/pokemon.py)
- [agentverse/environments/simulation_env/rules/order/classroom.py](agentverse/environments/simulation_env/rules/order/classroom.py)
- [agentverse/environments/simulation_env/sde_team.py](agentverse/environments/simulation_env/sde_team.py)
- [agentverse/environments/simulation_env/sde_team_given_tests.py](agentverse/environments/simulation_env/sde_team_given_tests.py)
- [agentverse/output_parser/output_parser.py](agentverse/output_parser/output_parser.py)
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml](agentverse/tasks/simulation/math_problem_2players_tools/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml](agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml)

</details>



## Overview

The NLP Classroom Simulation is a pre-built multi-agent scenario in AgentVerse that models a university classroom environment focused on teaching Natural Language Processing concepts. This simulation demonstrates how multiple language model-based agents can interact in a structured academic setting with defined roles, communication rules, and educational objectives.

The simulation specifically implements a classroom where a professor teaches about the Transformer architecture to multiple student agents, who can listen, ask questions, and in some configurations, use tools to research topics independently.

For information about other simulation environments, see [Built-in Simulations](#4.2) or specifically [SDE Team Simulation](#4.2.2) for a software development team scenario.

## System Architecture

The NLP Classroom Simulation consists of the following key components:

```mermaid
graph TD
    subgraph "NLP Classroom Simulation"
        Professor["Professor Agent"]
        Students["Student Agents"]
        ClassroomEnv["Classroom Environment"]
        Rules["Classroom Rules"]
        
        ClassroomEnv --> |uses| Rules
        Professor --> |teaches in| ClassroomEnv
        Students --> |learn in| ClassroomEnv
        
        subgraph "Rules"
            ClassroomOrder["ClassroomOrder"]
            Visibility["Visibility"]
            Selector["Selector"]
            Updater["Updater"]
            Describer["Describer"]
        end
        
        subgraph "Tools"
            BingSearch["Bing Search API"]
        end
        
        Students --> |may use| Tools
    end
    
    LLM["Language Models\n(GPT-4, GPT-3.5)"] --> Professor
    LLM --> Students
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-213](), [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml:1-229]()

## Agent Roles and Capabilities

### Professor Agent

The professor agent leads the lecture on the Transformer architecture of neural networks. The professor has specific capabilities:

- **Lecture delivery**: Presents the course material according to an outline
- **Question handling**: Calls on students who raise their hands
- **Group discussions**: Can initiate group discussions (in the 9-player version)

The professor agent uses a conversation agent type with specialized prompt templates that guide its behavior.

### Student Agents

Student agents simulate learners with different personality traits, knowledge levels, and learning styles. Students can:

- **Listen**: Pay attention to the professor's lecture
- **Raise hand**: Signal their desire to ask a question
- **Speak**: Ask questions when called upon by the professor
- **Use tools**: In the tool-enabled version, students can search for information

In the 3-player variant, student agents are implemented as tool agents that can use external tools like Bing Search to gather information before asking questions.

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:147-213](), [agentverse/agents/simulation_agent/tool.py:30-179]()

## Agent Communication Flow

This diagram illustrates the typical communication patterns in the NLP Classroom Simulation:

```mermaid
sequenceDiagram
    participant P as "Professor"
    participant S1 as "Student 1"
    participant S2 as "Student 2"
    
    P->>S1: Lecture content
    P->>S2: Lecture content
    S1->>P: [RaiseHand]
    P->>S1: [CallOn] Yes, Student 1
    S1->>P: Question about topic
    P->>S1: Answer to question
    P->>S2: Continuation of lecture
    
    Note over S1,S2: When using tools
    S1->>S1: Use search tool
    S1->>P: [RaiseHand]
    P->>S1: [CallOn] Yes, Student 1
    S1->>P: Informed question based on search
```

Sources: [agentverse/output_parser/output_parser.py:60-86](), [agentverse/environments/simulation_env/rules/order/classroom.py:1-101]()

## Classroom Environment Rules

The classroom environment has specialized rules that govern agent interactions:

### ClassroomOrder

Determines the speaking order of agents:
1. Professor speaks first
2. Students can raise hands to signal questions
3. Professor can call on students
4. Called-on students can speak for one turn
5. In group discussions, students speak in sequence within their groups

### Visibility Rules

Controls which messages are visible to which agents:
- All agents can see the professor's messages
- During regular lecture, all messages are visible to everyone
- In group discussions, visibility is limited to group members

### Selector Rules

Determines which messages are selected for processing:
- When a student raises their hand, the message is visible to the professor
- When the professor calls on a student, the student must respond

Sources: [agentverse/environments/simulation_env/rules/order/classroom.py:14-101](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:132-144]()

## Variants and Configurations

The NLP Classroom Simulation has two main variants:

### 3-Player with Tools

- One professor agent and two student agents
- Students have access to tools (e.g., Bing Search)
- Students use tool memory to track tool usage
- Configured for basic interactions without group discussions

Configuration excerpt:
```
- agent_type: conversation  # Professor
  name: Professor Micheal
  [...]
  
- agent_type: tool  # Student with tool access
  name: Student Oliver
  [...]
  tools:
    - tool_name: bing_search
      tool_url: http://127.0.0.1:8079/tools/bing_search/
```

### 9-Player with Group Discussions

- One professor and eight student agents
- Supports group discussions where students are divided into smaller groups
- No tool usage, but more complex social dynamics
- Configured for larger classroom interactions

Group discussion configuration:
```
visibility:
  type: classroom
  grouping: sequential
  student_per_group: 4
  num_discussion_turn: 4
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:125-213](), [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml:92-95]()

## Agent Implementation Details

The following diagram shows the relationship between the NLP Classroom components and the actual code entities:

```mermaid
classDiagram
    class "BaseEnvironment" {
        +agents: List[BaseAgent]
        +rule: SimulationRule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +step()
        +reset()
        +is_done()
    }
    
    class "SimulationRule" {
        +order: BaseOrder
        +visibility: BaseVisibility
        +selector: BaseSelector
        +updater: BaseUpdater
        +describer: BaseDescriber
    }
    
    class "ClassroomOrder" {
        +get_next_agent_idx()
        +get_next_agent_idx_ungrouped()
        +get_next_agent_idx_grouped()
    }
    
    class "BaseAgent" {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +step()
        +astep()
        +reset()
    }
    
    class "ConversationAgent" {
        +_fill_prompt_template()
        +add_message_to_memory()
    }
    
    class "ToolAgent" {
        +tools: List[BaseTool]
        +tool_memory: BaseMemory
        +_call_tool()
        +_acall_tool()
    }
    
    class "NLPClassroomOutputParser" {
        +parse()
    }
    
    BaseEnvironment --> SimulationRule
    SimulationRule --> ClassroomOrder
    BaseAgent <|-- ConversationAgent
    BaseAgent <|-- ToolAgent
    ConversationAgent --> NLPClassroomOutputParser
    ToolAgent --> NLPClassroomOutputParser
```

Sources: [agentverse/output_parser/output_parser.py:60-86](), [agentverse/agents/simulation_agent/tool.py:30-179]()

## Tool Integration for Student Agents

In the 3-player variant, students can use tools to gather information before asking questions. This enhances the realism of the simulation by allowing students to research topics independently.

The following diagram shows how tools are integrated into the student agent lifecycle:

```mermaid
flowchart TD
    Start["Student receives prompt"] --> Parse["Parse prompt with tool observation"]
    Parse --> Decision{"Use tool or respond?"}
    Decision -- "Use tool" --> ToolCall["Call tool (e.g., bing_search)"]
    ToolCall --> Observation["Add observation to memory"]
    Observation --> Parse
    Decision -- "Respond" --> Action{"Choose action"}
    Action -- "Listen" --> EmptyMessage["Return empty message"]
    Action -- "RaiseHand" --> RaiseHand["Return '[RaiseHand]' message"]
    Action -- "Speak" --> Speak["Return speech content"]
    
    subgraph "ToolAgent.astep() method"
    Start
    Parse
    Decision
    ToolCall
    Observation
    Action
    EmptyMessage
    RaiseHand
    Speak
    end
```

The tool integration follows these steps:
1. Student receives their prompt with any previous tool observations
2. Student decides whether to use a tool or respond directly
3. If using a tool, the tool is called and the observation is added to memory
4. This cycle can repeat multiple times in a single turn
5. Eventually, the student chooses an action (Listen, RaiseHand, or Speak)

Sources: [agentverse/agents/simulation_agent/tool.py:74-114](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:168-189]()

## Memory Management

Both professor and student agents maintain memory of the conversation history. In the tool-enabled variant, student agents also maintain a separate memory for tool interactions:

| Memory Type | Purpose | Implementation |
|-------------|---------|----------------|
| Chat History Memory | Stores the conversation history | Used by both professor and students |
| Summary Memory | Summarizes tool interactions | Used only by tool-enabled students |

The summary memory condenses tool usage to prevent exceeding context limits:

```
Current summary:
- I search for aaa, and I now know that bbb.

New lines:
Thought: I want to understand xxx
Action: search_top3
Action Input: {"key_words": "xxx"}
Observation: "page: 1\ntitle: ...\n"

New summary:
- I search for aaa, and I now know that bbb.
- I searched for xxx, and I now know that yyy.
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:86-124](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:166-182]()

## Agent Output Parsing

The NLP Classroom uses special output parsers to interpret agent responses and convert them into appropriate actions:

```mermaid
flowchart TD
    AgentResponse["Agent LLM Response"] --> OutputParser["CommonParser1\n(nlp_classroom_3players_withtool)"]
    OutputParser --> ParsedResponse{"Action type?"}
    ParsedResponse -- "Speak" --> AgentFinish["AgentFinish with content"]
    ParsedResponse -- "CallOn" --> AgentFinishCallOn["AgentFinish with [CallOn] prefix"]
    ParsedResponse -- "RaiseHand" --> AgentFinishRaiseHand["AgentFinish with [RaiseHand] prefix"]
    ParsedResponse -- "Listen" --> AgentFinishEmpty["AgentFinish with empty content"]
    ParsedResponse -- "Tool action" --> AgentAction["AgentAction with tool name and input"]
```

The parser handles several types of actions:
- **Speak**: Regular speech content from agents
- **CallOn**: Professor calling on a student
- **RaiseHand**: Student raising hand to ask a question
- **Listen**: Student passively listening (empty message)
- **Tool actions**: Student using tools like search

Sources: [agentverse/output_parser/output_parser.py:60-86]()

## Conclusion

The NLP Classroom Simulation provides a realistic model of a classroom environment with defined roles and communication patterns. It demonstrates how multiple agents can interact in a structured educational setting, showcasing AgentVerse's capabilities for creating multi-agent simulations with complex social dynamics.

The simulation is highly configurable, with options for different numbers of agents, tool integration, and group discussions. This makes it a flexible testbed for exploring agent interactions in educational contexts.

---

# Page: SDE Team Simulation

# SDE Team Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/memory/sde_team.py](agentverse/memory/sde_team.py)
- [agentverse/memory_manipulator/basic.py](agentverse/memory_manipulator/basic.py)

</details>



The SDE Team Simulation is a built-in simulation environment in AgentVerse that models a software development team with LLM-based agents performing distinct roles in the software development lifecycle. This simulation demonstrates how multiple agents can collaborate on coding tasks through an iterative process of writing, testing, and reviewing code.

For information about creating your own custom simulations, see [Creating Custom Simulations](#4.3).

## Overview

This simulation creates a virtual software development environment where specialized agents interact to complete coding tasks. Based on the implementation of the memory system, the simulation focuses on three core activities in software development:

1. Code writing (implementation)
2. Code testing (verification) 
3. Code review (quality assessment)

These activities form an iterative cycle typical in professional software development teams.

## Agent Roles

The SDE Team Simulation involves three distinct agent roles, as evidenced by the memory system implementation:

| Role | Description | Primary Responsibility |
|------|-------------|------------------------|
| Code Writer | Implements software features | Creating and modifying code |
| Code Tester | Validates code functionality | Testing and identifying issues |
| Code Reviewer | Evaluates code quality | Providing feedback and improvement suggestions |

Each agent is specialized to perform its role in the software development process, with appropriate prompts and objectives.

Sources: [agentverse/memory/sde_team.py:25-32]()

## Memory System

The simulation uses a specialized memory implementation called `SdeTeamMemory` that handles the unique interaction patterns between different roles in a software development team.

### Memory Component Architecture

```mermaid
classDiagram
    BaseMemory <|-- SdeTeamMemory
    
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
    }
    
    class SdeTeamMemory {
        +buffer: str
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
    }
```

Sources: [agentverse/memory/sde_team.py:15-38]()

The `SdeTeamMemory` class:
- Is registered with the memory registry as "sde_team" [agentverse/memory/sde_team.py:15]()
- Inherits from the base `BaseMemory` class [agentverse/memory/sde_team.py:16]()
- Uses a string buffer to store messages [agentverse/memory/sde_team.py:21]()
- Implements specialized handling for messages from different agent roles
- Provides methods to access and reset the stored information

### Message Handling Logic

The most revealing aspect of the SDE Team Simulation is how the memory system handles messages from different agent roles:

```mermaid
flowchart TD
    A["add_message()"] --> B{"From which agent?"}
    B -->|"code_writer"| C["Replace buffer\nwith new content"]
    B -->|"code_tester"| D["Append to buffer\nwith separator"]
    B -->|"code_reviewer"| E["Append to buffer\nwith separator"]
```

Sources: [agentverse/memory/sde_team.py:23-32]()

The specific handling for each agent type:
- Code Writer: `self.buffer = new_lines` [agentverse/memory/sde_team.py:26]()
- Code Tester: `self.buffer += "\n\n" + new_lines` [agentverse/memory/sde_team.py:28-29]()
- Code Reviewer: `self.buffer += "\n\n" + new_lines` [agentverse/memory/sde_team.py:31-32]()

This pattern creates a sequential record of the development process that preserves the most recent code along with its associated test results and reviews.

## Workflow Process

Based on the memory handling pattern and the general AgentVerse architecture, the SDE Team Simulation follows this workflow:

```mermaid
graph TD
    A["Initialize Simulation"] --> B["Code Writer\ncreates/modifies code"]
    B --> C["Code Tester\ntests the code"]
    C --> D["Code Reviewer\nreviews the code"]
    D --> E{"Requirements\nmet?"}
    E -->|"No"| B
    E -->|"Yes"| F["End Simulation"]
```

This represents an iterative software development process where code is written, tested, and reviewed in cycles until it meets the specified requirements.

Sources: [agentverse/memory/sde_team.py:23-32]()

## System Integration

The SDE Team Simulation integrates with the broader AgentVerse framework as shown below:

```mermaid
graph TD
    subgraph "AgentVerse Framework"
        REG["Registry System"]
        SIM["Simulation System"]
    end
    
    subgraph "SDE Team Components"
        STM["SdeTeamMemory"]
        STE["SdeTeamEnvironment"]
        CW["CodeWriter Agent"]
        CT["CodeTester Agent"]
        CR["CodeReviewer Agent"]
    end
    
    REG -->|"Registers"| STM
    SIM -->|"Uses"| STE
    
    STE -->|"Contains"| CW
    STE -->|"Contains"| CT
    STE -->|"Contains"| CR
    
    CW -->|"Uses"| STM
    CT -->|"Uses"| STM
    CR -->|"Uses"| STM
```

Sources: [agentverse/memory/sde_team.py:15](), [agentverse/memory_manipulator/basic.py:10-17]()

The simulation leverages the registry pattern of AgentVerse, with `SdeTeamMemory` registered under the name "sde_team" for use within the simulation.

## Practical Usage

### Configuration

To use the SDE Team Simulation, you would typically create a configuration file specifying the environment, agents, and task. Based on the AgentVerse configuration pattern, a typical configuration might look like:

```yaml
name: sde_team_simulation
environment:
  env_type: sde_team
  max_turns: 10
agents:
  - name: code_writer
    role: code_writer
    memory:
      memory_type: sde_team
    llm:
      llm_type: openai
      model_name: gpt-4
  - name: code_tester
    role: code_tester
    memory:
      memory_type: sde_team
    llm:
      llm_type: openai
      model_name: gpt-4
  - name: code_reviewer
    role: code_reviewer
    memory:
      memory_type: sde_team
    llm:
      llm_type: openai
      model_name: gpt-4
task:
  description: "Create a Python function that calculates the Fibonacci sequence"
```

### Running the Simulation

After creating the configuration file, you can run the simulation using the AgentVerse CLI:

```bash
python -m agentverse.run --task sde_team --config path/to/config.yaml
```

Or through the AgentVerse GUI, where you can observe the agents' interactions in real-time.

### Interaction Flow

A typical interaction sequence in the SDE Team Simulation would be:

```mermaid
sequenceDiagram
    participant CW as "Code Writer"
    participant CT as "Code Tester"
    participant CR as "Code Reviewer"
    participant STM as "SdeTeamMemory"
    
    CW->>STM: Send code implementation
    Note over STM: Buffer contains only code writer's message
    CT->>STM: Send test results
    Note over STM: Buffer contains code + test results
    CR->>STM: Send code review
    Note over STM: Buffer contains code + test results + review
    CW->>STM: Send revised code implementation
    Note over STM: Buffer reset with new code version
```

Sources: [agentverse/memory/sde_team.py:23-32]()

## Applications and Extensions

The SDE Team Simulation can be used for:

- **Educational purposes**: Teaching software development practices and team dynamics
- **Research**: Studying collaborative problem-solving in AI systems
- **Development**: Testing approaches to automated coding and code review
- **Process Improvement**: Simulating and optimizing software development workflows

The simulation can be extended by:
- Adding more specialized roles (e.g., DevOps engineer, UI designer)
- Integrating with actual development tools and environments
- Implementing more sophisticated testing and review processes
- Adding metrics for code quality and team efficiency

Through these extensions, the SDE Team Simulation can model increasingly complex and realistic software development scenarios.

---

# Page: Pokemon Game Simulation

# Pokemon Game Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/dist/assets/may.png](ui/dist/assets/may.png)
- [ui/dist/assets/tilemaps/json/town.json](ui/dist/assets/tilemaps/json/town.json)
- [ui/src/classes/npc.ts](ui/src/classes/npc.ts)
- [ui/src/scenes/town/town.ts](ui/src/scenes/town/town.ts)
- [ui/src/utils.ts](ui/src/utils.ts)

</details>



## Purpose and Scope

This document explains the Pokemon Game Simulation environment in AgentVerse, a 2D game world where multiple AI-controlled Pokemon characters (NPCs) autonomously interact with each other and with a human player. The simulation uses a web-based frontend built with Phaser.js game engine and communicates with the AgentVerse backend for agent decision-making.

This simulation demonstrates multi-agent interaction in a spatial environment, allowing agents to move, converse, and make decisions based on their surroundings and context.

## System Overview

The Pokemon Game Simulation consists of two main components: a web-based game frontend and the AgentVerse agent backend. The frontend renders the game world and characters, while the backend powers the NPCs with language models.

```mermaid
flowchart TD
    subgraph "Frontend"
        TownScene["TownScene Class"]
        Player["Player Character"]
        NPCs["NPC Characters"]
        Map["Town Map"]
        UI["User Interface Components"]
    end

    subgraph "Backend"
        Agents["AgentVerse Agents"]
        LLM["Language Models"]
        Memory["Agent Memory"]
    end

    Player --> |"Interacts with"| NPCs
    NPCs --> |"Request decisions"| Agents
    TownScene --> |"Manages"| NPCs
    TownScene --> |"Manages"| Player
    TownScene --> |"Renders"| Map
    TownScene --> |"Shows"| UI
    
    Agents --> |"Uses"| LLM
    Agents --> |"Uses"| Memory
    
    TownScene <--> |"HTTP API\n/make_decision\n/chat\n/update_location"| Agents
```

Sources: [ui/src/scenes/town/town.ts:74-121](). [ui/src/scenes/town/town.ts:371-398]()

## Game Environment

### Town Map and Locations

The Pokemon game world is a tile-based map representing a typical Pokemon town with several key locations where agents can visit and interact:

| Location Name | Description |
|---------------|-------------|
| Pokemon Center | Healing facility for Pokemon |
| Pokemon Gym | Battle facility for trainers |
| Bike Store | Shop for bicycles |
| Shop | General merchandise store |
| Park | Recreational area |

The map is built using multiple tile layers including ground, wall, tree, flower, and house layers, with collision properties defined for obstacles.

```mermaid
graph TD
    subgraph "TownMap"
        PokemonCenter["Pokemon Center"]
        PokemonGym["Pokemon Gym"]
        BikeStore["Bike Store"]
        Shop["Shop"]
        Park["Park"]
    end
    
    NPC1["May"] --- Park
    NPC2["Birch"] --- Park
    NPC3["Steven"] --- PokemonGym
    NPC4["Maxie"] --- PokemonCenter
    NPC5["Archie"] --- Shop
    NPC6["Joseph"] --- BikeStore
    
    Player["Human Player\n(Brendan)"] --- |"Can move\nanywhere"| TownMap
```

Sources: [ui/dist/assets/tilemaps/json/town.json:235-300](). [ui/src/scenes/town/town.ts:127-156]()

### NPCs and Characters

The simulation features several named NPCs from the Pokemon universe, each with their own position, appearance and behavior:

| NPC Name | ID | Initial Location |
|----------|-------|----------|
| May | 0 | Park |
| Birch | 1 | Park |
| Steven | 2 | Pokemon Gym |
| Maxie | 3 | Pokemon Center |
| Archie | 4 | Shop |
| Joseph | 5 | Bike Store |

The player character (named "Brendan") can freely move around the map and initiate conversations with any NPC.

Sources: [ui/dist/assets/tilemaps/json/town.json:301-419](). [ui/src/scenes/town/town.ts:158-230]()

## Game Mechanics

### NPC Behavior System

NPCs in the simulation can perform two main actions, controlled by the AgentVerse agent backend:

1. **MoveTo**: Move to a different location in the town
2. **Speak**: Engage in conversation with another NPC or the player

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Moving: "MoveTo action"
    Idle --> Talking: "Speak action"
    Moving --> Idle: "Path completed"
    Talking --> Idle: "Conversation ended"
    Idle --> PlayerInteraction: "Player presses space"
    PlayerInteraction --> Idle: "Conversation ended"
    
    state PlayerInteraction {
        [*] --> WaitForInput
        WaitForInput --> ProcessingResponse: "Player submits message"
        ProcessingResponse --> DisplayingResponse: "Backend responds"
        DisplayingResponse --> [*]: "Player presses key"
    }
```

The NPC behavior cycle:
1. The `TownScene` periodically calls the backend's `/make_decision` endpoint
2. The backend LLM agent decides what action each NPC should take
3. The frontend executes the action (moving or speaking)
4. When movement completes, the NPC's location is updated via `/update_location`

Sources: [ui/src/scenes/town/town.ts:58-124](). [ui/src/classes/npc.ts:55-108]()

### NPC Movement

Movement is handled using Phaser's board plugin with pathfinding capabilities:

1. When an NPC receives a MoveTo action, the system:
   - Finds a random valid tile at the target location
   - Calculates a path using pathfinding
   - Moves the NPC along the path
   - Updates the NPC's registered location on the backend

2. The NPC navigates around obstacles (walls, trees, buildings, other NPCs)

```mermaid
flowchart TD
    MakeDecision["Agent makes MoveTo decision"]
    GetTile["Get random tile at location"]
    PathFind["Calculate path using pathfinder"]
    MoveNPC["Move NPC along path"]
    UpdateLocation["Update location on backend"]
    
    MakeDecision --> GetTile
    GetTile --> PathFind
    PathFind --> MoveNPC
    MoveNPC --> UpdateLocation
    
    subgraph "TownScene Methods"
        GetTile --> |"getRandomTileAtLocation()"| RandomTile
        PathFind --> |"pathFinder.findPath()"| Path
        MoveNPC --> |"moveNPC()"| Move
    end
    
    subgraph "NPC Methods"
        Move --> |"moveAlongPath()"| NPCMovement
        NPCMovement --> |"moveTo.moveTo()"| PhysicalMovement
    end
```

Sources: [ui/src/scenes/town/town.ts:516-533](). [ui/src/scenes/town/town.ts:448-473](). [ui/src/classes/npc.ts:208-219]()

### Player-NPC Interaction

Player interactions follow this process:

1. Player moves near an NPC and presses the space key
2. An input box appears for the player to type a message
3. The message is sent to the backend via `/chat` endpoint
4. The backend's language model generates a response for the NPC
5. The response is displayed as text above the NPC

Sources: [ui/src/scenes/town/town.ts:220-400]()

## Technical Implementation

### Frontend Architecture

The Pokemon simulation frontend is built with Phaser 3 and consists of several key components:

```mermaid
classDiagram
    class TownScene {
        -map: Tilemap
        -player: Player
        -npcGroup: Group
        -board: Board
        -pathFinder: PathFinder
        +initMap()
        +initSprite()
        +moveNPC()
        +getRandomTileAtLocation()
        +getNPCNeighbor()
        +createInputBox()
        +submitPrompt()
    }
    
    class NPC {
        -id: number
        -name: string
        -direction: number
        -moveTo: MoveTo
        -path: NodeType[]
        -textBox: Label
        +update()
        +changeDirection()
        +moveAlongPath()
        +setTextBox()
        +pauseMoving()
        +resumeMoving()
        +isMoving()
        +isTalking()
    }
    
    class Player {
        // Player properties and methods
    }
    
    TownScene "1" --> "1" Player: manages
    TownScene "1" --> "many" NPC: manages
    Actor <|-- NPC: extends
    Actor <|-- Player: extends
```

Sources: [ui/src/scenes/town/town.ts:17-577](). [ui/src/classes/npc.ts:13-246]()

### Backend Integration

The Pokemon simulation interfaces with the AgentVerse backend through HTTP API calls:

| Endpoint | Purpose | Payload | Response |
|----------|---------|---------|----------|
| `/make_decision` | Request NPC actions | `{ agent_ids: number[] }` | Array of agent actions (MoveTo/Speak) |
| `/chat` | Send player message to NPC | `{ content, sender, receiver_id, receiver }` | NPC response message |
| `/update_location` | Update NPC location | `{ agent_locations: {[name]: location} }` | - |

The frontend polls the backend every 5 seconds to receive new decisions for NPCs that are not currently moving or talking.

Sources: [ui/src/scenes/town/town.ts:58-124](). [ui/src/scenes/town/town.ts:371-398](). [ui/src/classes/npc.ts:71-83]()

### Decision-Making Flow

```mermaid
sequenceDiagram
    participant Frontend as Game Frontend
    participant Backend as AgentVerse Backend
    
    note over Frontend: Game update cycle (every 5s)
    
    Frontend->>Frontend: Find idle NPCs
    Frontend->>Backend: POST /make_decision with agent_ids
    Backend->>Backend: Agents use LLMs to decide actions
    Backend->>Frontend: Return NPC actions
    
    alt MoveTo action
        Frontend->>Frontend: Calculate path to location
        Frontend->>Frontend: Move NPC along path
        Frontend->>Backend: POST /update_location when complete
    else Speak action
        Frontend->>Frontend: Move NPC near target
        Frontend->>Frontend: Display speech text
    end
    
    note over Frontend: Player interaction
    
    Frontend->>Frontend: Player presses Space near NPC
    Frontend->>Frontend: Show input box
    Frontend->>Backend: POST /chat with player message
    Backend->>Backend: Process message with agent's LLM
    Backend->>Frontend: Return NPC response
    Frontend->>Frontend: Display response in text box
```

Sources: [ui/src/scenes/town/town.ts:58-124](). [ui/src/scenes/town/town.ts:220-400]()

## Agent Implementation

While the frontend code focuses on rendering the simulation, the actual intelligence of NPCs is implemented in the AgentVerse backend. Each NPC is controlled by an agent that has:

1. A memory of past interactions
2. Knowledge about their location and surroundings
3. Ability to make decisions about:
   - Where to move within the town
   - Who to speak with and what to say
   - How to respond to the player's messages

The agent implementation leverages language models to generate contextually appropriate responses and make decisions that create believable character behaviors in the Pokemon world.

The connections between frontend NPCs and backend agents are maintained by the agent_ids, which are used in all API calls to identify specific NPCs.

## Integrating with AgentVerse

The Pokemon simulation is a specialized environment in the AgentVerse framework. It demonstrates how multiple agents can interact in a spatial environment with autonomous movement and conversations. The simulation showcases:

1. Multi-agent cooperative and social behaviors
2. Integration of spatial reasoning with language-based interactions
3. Real-time agent decision-making in a dynamic environment
4. Human-agent interaction in an engaging game setting

The simulation can be used as a testbed for various agent behaviors and social dynamics in a constrained but rich environment.

---

# Page: Creating Custom Simulations

# Creating Custom Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/simulation_agent/prisoner_dilemma.py](agentverse/agents/simulation_agent/prisoner_dilemma.py)
- [agentverse/agents/simulation_agent/tool.py](agentverse/agents/simulation_agent/tool.py)
- [agentverse/environments/simulation_env/pokemon.py](agentverse/environments/simulation_env/pokemon.py)
- [agentverse/environments/simulation_env/rules/order/classroom.py](agentverse/environments/simulation_env/rules/order/classroom.py)
- [agentverse/environments/simulation_env/sde_team.py](agentverse/environments/simulation_env/sde_team.py)
- [agentverse/environments/simulation_env/sde_team_given_tests.py](agentverse/environments/simulation_env/sde_team_given_tests.py)
- [agentverse/initialization.py](agentverse/initialization.py)
- [agentverse/output_parser/output_parser.py](agentverse/output_parser/output_parser.py)
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml](agentverse/tasks/simulation/math_problem_2players_tools/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml](agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml)

</details>



This document guides you through the process of creating your own custom simulations in AgentVerse. Custom simulations allow you to define scenarios where multiple AI agents interact with each other or with tools according to specific rules. For information about the simulation architecture, see [Simulation Architecture](#4.1). For details about built-in simulations, see [Built-in Simulations](#4.2).

## Overview of Custom Simulations

Custom simulations in AgentVerse consist of several key components that work together:

```mermaid
graph TD
    subgraph "Custom Simulation"
        Config["Configuration File"]
        Config --> |defines| Agents["Agents"]
        Config --> |configures| Environment["Environment"]
        Config --> |specifies| Rules["Rules"]
        Config --> |includes| Prompts["Prompt Templates"]
        Config --> |optional| Tools["External Tools"]
        
        Environment --> |applies| Rules
        Agents --> |use| Prompts
        Agents --> |optional| Tools
        
        Rules --> |contains| Order["Order Rule"]
        Rules --> |contains| Visibility["Visibility Rule"]
        Rules --> |contains| Selector["Selector Rule"]
        Rules --> |contains| Updater["Updater Rule"]
        Rules --> |contains| Describer["Describer Rule"]
    end
```

Sources: [agentverse/initialization.py](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml]()

## Creating a New Simulation

### Step 1: Define Your Requirements

Before creating a simulation, clearly define:

1. **Purpose**: What scenario or interaction you want to simulate
2. **Agents**: The number and roles of agents in your simulation
3. **Interaction Pattern**: How agents communicate and interact
4. **Rules**: Special rules governing the simulation
5. **Success Criteria**: How to determine when the simulation is complete

### Step 2: Create a Configuration File

All simulations in AgentVerse are defined through YAML configuration files. A typical configuration file has the following structure:

```mermaid
graph TD
    subgraph "Configuration File Structure"
        Root["Root"] 
        Root --> Prompts["prompts: Template definitions"]
        Root --> Environment["environment: Environment config"]
        Root --> Agents["agents: Agent definitions"]
        Root --> Tools["tools: External tool definitions"]
        
        Environment --> EnvType["env_type: Type of environment"]
        Environment --> MaxTurns["max_turns: Max simulation turns"]
        Environment --> Rules["rule: Environment rules"]
        
        Rules --> Order["order: Turn order rule"]
        Rules --> Visibility["visibility: Message visibility rule"]
        Rules --> Selector["selector: Message selection rule"]
        Rules --> Updater["updater: State update rule"]
        Rules --> Describer["describer: Description generation rule"]
        
        Agents --> Agent1["agent1: First agent definition"]
        Agents --> Agent2["agent2: Second agent definition"]
        Agents --> AgentN["agentN: Nth agent definition"]
        
        Agent1 --> AgentType["agent_type: Type of agent"]
        Agent1 --> Name["name: Agent name"]
        Agent1 --> Role["role_description: Agent role"]
        Agent1 --> Prompt["prompt_template: Prompt reference"]
        Agent1 --> Memory["memory: Memory configuration"]
        Agent1 --> LLM["llm: Language model config"]
        Agent1 --> Parser["output_parser: Parser type"] 
    end
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](), [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml]()

### Step 3: Define Prompt Templates

Prompt templates guide agent behavior and responses. They are defined in the `prompts` section of your configuration file:

```yaml
prompts:
  main_prompt: &main_prompt |-
    You are ${agent_name}, a participant in a simulation. ${role_description}
    
    # Rules and Format Instructions for Response
    - Follow these formatting rules...
    
    Here is the conversation history
    ${chat_history}
    
    What will you do next?
```

Key placeholders in prompt templates include:
- `${agent_name}`: Agent's name
- `${role_description}`: Description of the agent's role
- `${chat_history}`: History of the conversation
- `${env_description}`: Description of the environment
- `${tools}`: List of available tools (for tool-using agents)
- `${tool_observation}`: Results from tool usage

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-84]()

### Step 4: Configure the Environment

The environment section defines how the simulation operates:

```yaml
environment:
  env_type: sim-basic  # Type of environment
  max_turns: 30        # Maximum number of turns
  rule:
    order:
      type: sequential  # Agents take turns in sequence
    visibility:
      type: all         # All messages visible to all agents
    selector:
      type: basic       # Basic message selection
    updater:
      type: basic       # Basic state updates
    describer:
      type: basic       # Basic environment descriptions
```

Common environment types:
- `sim-basic`: Basic simulation environment
- `pokemon`: Environment for Pokemon-style simulations
- `sde_team`: Software development team environment
- `prisoner_dilemma`: Environment for prisoner's dilemma scenarios

Sources: [agentverse/environments/simulation_env/pokemon.py](), [agentverse/environments/simulation_env/sde_team.py](), [agentverse/environments/simulation_env/sde_team_given_tests.py]()

### Step 5: Define Agents

Each agent needs specific configuration:

```yaml
agents:
  - agent_type: conversation  # Type of agent
    name: "Agent Name"        # Name of the agent
    role_description: |-      # Description of the agent's role
      You are a helpful agent who...
    prompt_template: *main_prompt  # Reference to prompt template
    memory:
      memory_type: chat_history    # Type of memory to use
    llm:
      llm_type: gpt-4              # LLM to use
      temperature: 0.7             # Temperature setting
      max_tokens: 250              # Maximum tokens
    output_parser:
      type: custom_parser          # Parser for agent outputs
```

Common agent types:
- `conversation`: Basic agent for dialogue
- `tool`: Agent with ability to use tools
- `prisoner`: Agent for prisoner's dilemma
- `police`: Agent for prisoner's dilemma

Sources: [agentverse/agents/simulation_agent/prisoner_dilemma.py](), [agentverse/agents/simulation_agent/tool.py]()

### Step 6: Add Tools (Optional)

If agents need to use external tools:

```yaml
tools:
  - tool_name: "bing_search"
    tool_url: "http://127.0.0.1:8079/tools/bing_search/"
```

Sources: [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:69-71]()

## Environment Rules System

The rules system is a crucial part of simulation environments. It determines how agents interact and how the simulation progresses.

```mermaid
graph TD
    subgraph "Simulation Rules System"
        Environment["BaseEnvironment"] --> |applies| Rule["SimulationRule"]
        
        Rule --> Order["Order Rule"]
        Rule --> Visibility["Visibility Rule"]
        Rule --> Selector["Selector Rule"]
        Rule --> Updater["Updater Rule"]
        Rule --> Describer["Describer Rule"]
        
        Order --> |types| Sequential["sequential: Agents take turns sequentially"]
        Order --> |types| Classroom["classroom: Teacher-students interaction"]
        
        Visibility --> |types| All["all: All messages visible to everyone"]
        Visibility --> |types| ClassroomVis["classroom: Classroom visibility rules"]
        
        Selector --> |types| BasicSelector["basic: Process all messages"]
        Selector --> |types| ClassroomSelector["classroom: Special message handling"]
        
        Updater --> |types| BasicUpdater["basic: Simple state updates"]
        Updater --> |types| SdeTeamUpdater["sde_team: Software team updates"]
        
        Describer --> |types| BasicDescriber["basic: Simple descriptions"]
        Describer --> |types| ClassroomDescriber["classroom: Enhanced descriptions"]
    end
```

Sources: [agentverse/environments/simulation_env/rules/order/classroom.py]()

### Order Rules

Order rules determine which agents act in each turn. Common types:

- `sequential`: Agents take turns in sequence
- `classroom`: Special ordering for classroom simulations
- `sde_team`: Special ordering for software team simulations

### Visibility Rules

Visibility rules control which agents can see messages from other agents:

- `all`: All messages visible to all agents
- `classroom`: Special visibility rules for classroom settings

### Selector Rules

Selector rules determine which messages are processed:

- `basic`: Process all messages
- `classroom`: Special message handling for classroom settings

### Updater Rules

Updater rules manage how the environment state is updated:

- `basic`: Simple state updates
- `sde_team`: Special updates for software team simulations

### Describer Rules

Describer rules generate environment descriptions for agents:

- `basic`: Simple descriptions
- `classroom`: Enhanced descriptions for classroom simulations

## Output Parsers

Output parsers interpret agent responses and convert them into actions. Different simulations require different parsers:

```mermaid
graph TD
    subgraph "Output Parser System"
        BaseParser["OutputParser"]
        
        BaseParser --> CommonParser1["CommonParser1"]
        BaseParser --> PokemonParser["PokemonParser"]
        BaseParser --> PrisonerDilemmaParser["PrisonerDilemmaParser"]
        BaseParser --> CommonParser2["CommonParser2"]
        BaseParser --> NlpClassroomParser["NlpClassroomParser"]
        
        CommonParser1 --> |registers| DBDiagRegistry["db_diag"]
        CommonParser1 --> |registers| NlpClassroomToolRegistry["nlp_classroom_3players_withtool"]
        
        PokemonParser --> |registers| PokemonRegistry["pokemon"]
        
        PrisonerDilemmaParser --> |registers| PrisonerRegistry["prisoner_dilemma"]
        
        NlpClassroomParser --> |registers| NlpRegistry["nlp_classroom_3players"]
        
        CommonParser2 --> |registers| SdeTeamRegistry["sde_team/sde_team_2players"]
        CommonParser2 --> |registers| SdeTeam3Registry["sde_team/sde_team_3players"]
        CommonParser2 --> |registers| DummyRegistry["dummy"]
    end
```

Sources: [agentverse/output_parser/output_parser.py]()

You need to choose an appropriate parser based on your simulation type or create a custom one if needed.

## Example: Creating a Classroom Simulation

Here's an example of how to create a classroom simulation with a professor and students:

### Configuration File Structure

```yaml
prompts:
  professor_prompt: &professor_prompt |-
    You are in a university classroom and it is a lecture. ${role_description}
    
    # Rules and Format Instructions for Response
    - When you are speaking, you must use the following format:
    Thought: (your thought)
    Action: Speak
    Action Input: (what you want to say)
    
    - When students raise hands, you can call on them using:
    Thought: (your thought)
    Action: CallOn
    Action Input: Yes, (student's name)
    
    Here is the conversation history
    ${chat_history}
    
  student_prompt: &student_prompt |-
    You are in a university classroom and it is a lecture. ${role_description}
    
    # Rules and Format Instructions for Response
    - To listen to the professor:
    Thought: (your thought)
    Action: Listen
    Action Input: "None"
    
    - To raise your hand:
    Thought: (your thought)
    Action: RaiseHand
    Action Input: "None"
    
    - To speak when called on:
    Thought: (your thought)
    Action: Speak
    Action Input: (what you want to say)
    
    Here is the conversation history
    ${chat_history}

environment:
  env_type: sim-basic
  max_turns: 30
  rule:
    order:
      type: classroom
    visibility:
      type: all
    selector:
      type: classroom
    updater:
      type: basic
    describer:
      type: basic

agents:
  - agent_type: conversation
    name: "Professor Michael"
    role_description: |-
      You are Professor Michael, a knowledgeable professor in NLP. Today, you will give a lecture on the Transformer architecture.
    prompt_template: *professor_prompt
    llm:
      llm_type: gpt-4
      temperature: 0.7
    output_parser:
      type: nlp_classroom_3players
    memory:
      memory_type: chat_history
      
  - agent_type: conversation
    name: "Student Oliver"
    role_description: "You are Oliver, a curious student who wants to learn about NLP."
    prompt_template: *student_prompt
    memory:
      memory_type: chat_history
    llm:
      llm_type: gpt-4
      temperature: 0.7
    output_parser:
      type: nlp_classroom_3players
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](), [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml]()

## Initialization Process

When you run a simulation, AgentVerse initializes the components in this order:

```mermaid
flowchart TD
    subgraph "Simulation Initialization Process"
        Config["Load Configuration File"]
        Config --> LoadLLMs["Load LLM Configurations"]
        Config --> LoadMemory["Load Memory Systems"]
        Config --> LoadTools["Load External Tools"] 
        Config --> LoadParser["Load Output Parsers"]
        
        LoadLLMs --> InitAgents["Initialize Agents"]
        LoadMemory --> InitAgents
        LoadTools --> InitAgents
        LoadParser --> InitAgents
        
        Config --> LoadEnvRules["Load Environment Rules"]
        LoadEnvRules --> InitEnv["Initialize Environment"]
        InitAgents --> InitEnv
        
        InitEnv --> RunSim["Run Simulation"]
    end
```

Sources: [agentverse/initialization.py]()

This process is handled by the initialization system, which uses the registry pattern to dynamically load components based on your configuration file.

## Advanced Features

### Tool Integration

To enable agents to use external tools:

1. Add tools configuration to your YAML file
2. Use the `tool` agent type
3. Include tool placeholders in your prompt templates
4. Configure appropriate output parsers

```yaml
tools:
  - tool_name: "wolframalpha"
    tool_url: "http://127.0.0.1:8079/tools/wolframalpha/"

agents:
  - agent_type: tool
    name: "Math Expert"
    # other configuration...
    tools: *tools  # Reference to tools section
```

Sources: [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml]()

### Group Discussions

For simulations with group discussions (like classroom group work):

```yaml
environment:
  # other configuration...
  rule:
    visibility:
      type: classroom
      grouping: sequential
      student_per_group: 4
      num_discussion_turn: 4
    describer:
      type: classroom
      start_prompt: *discussion_start_prompt
      end_prompt: *discussion_end_prompt
```

Sources: [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml:83-101]()

## Troubleshooting

Common issues when creating custom simulations:

1. **Parsing Errors**: Ensure your prompt templates instruct agents to respond in formats your output parser can handle
2. **Agent Coordination**: Check order and visibility rules if agents aren't interacting as expected
3. **Memory Problems**: Verify memory configuration if agents seem to forget previous interactions
4. **Tool Errors**: Ensure tool URLs are correct and the tools are running if you're using external tools

## Conclusion

Creating custom simulations in AgentVerse involves defining the simulation components in a configuration file, including prompt templates, environment settings, agent definitions, and optional tools. By carefully designing these components, you can create complex multi-agent interactions tailored to your specific needs.

For examples of built-in simulations, see [Built-in Simulations](#4.2). For more details on the simulation architecture, see [Simulation Architecture](#4.1).

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README_simulation_cases.md](README_simulation_cases.md)
- [README_tasksolving_cases.md](README_tasksolving_cases.md)
- [agentverse/agents/simulation_agent/conversation.py](agentverse/agents/simulation_agent/conversation.py)
- [agentverse/agentverse.py](agentverse/agentverse.py)
- [agentverse/demo.py](agentverse/demo.py)
- [agentverse/gui.py](agentverse/gui.py)
- [agentverse/tasks/simulation/sde_team/readme.md](agentverse/tasks/simulation/sde_team/readme.md)
- [imgs/db_diag/-1.png](imgs/db_diag/-1.png)
- [imgs/db_diag/speaking.png](imgs/db_diag/speaking.png)
- [imgs/sde/1.png](imgs/sde/1.png)
- [imgs/sde/2.png](imgs/sde/2.png)
- [imgs/sde/speaking.png](imgs/sde/speaking.png)
- [requirements_local.txt](requirements_local.txt)
- [setup.py](setup.py)

</details>



This page provides documentation on the different user interfaces available for interacting with AgentVerse. We'll cover both the Command Line Interface (CLI) and the Graphical User Interface (GUI) options, explaining how to use them for running simulations and task-solving scenarios.

For implementation details of specific simulations, see [Built-in Simulations](#4.2).
For information about the task-solving framework, see [Task-Solving Architecture](#3.1).

## Command Line Interface

AgentVerse provides several command-line tools for running simulations and task-solving scenarios. These commands are registered as entry points when you install the AgentVerse package.

### Available Commands

| Command | Purpose |
|---------|---------|
| `agentverse-simulation` | Run simulation scenarios from the command line |
| `agentverse-tasksolving` | Run task-solving scenarios from the command line |
| `agentverse-simulation-gui` | Launch the graphical interface for simulations |
| `agentverse-benchmark` | Run benchmark tests for AgentVerse |

These commands are defined in the package's entry points:

Sources: [setup.py:49-54]()

### Command Usage

#### Simulation CLI

The simulation CLI allows you to run multi-agent simulations defined in the tasks directory:

```bash
agentverse-simulation --task simulation/[task_name]
```

Where `[task_name]` is one of the available simulation scenarios such as:
- `nlp_classroom_9players`
- `prisoner_dilemma`
- `sde_team/sde_team_2players`
- `db_diag`

#### Task-Solving CLI

The task-solving CLI allows you to run collaborative problem-solving scenarios with multiple agents:

```bash
agentverse-tasksolving --task tasksolving/[task_name]
```

Where `[task_name]` is one of the available task-solving scenarios such as:
- `brainstorming`

#### Simulation GUI

The simulation GUI command launches a graphical interface for running and visualizing simulations:

```bash
agentverse-simulation-gui --task simulation/[task_name]
```

Sources: [setup.py:49-54]()

## Graphical User Interface

AgentVerse provides a graphical user interface built with the Gradio framework, which allows for interactive visualization of agent simulations and collaborative task-solving.

### GUI Architecture Diagram

```mermaid
graph TD
    User["User"]
    GUIClass["GUI Class"]
    ChatbotMode["Chatbot Mode for Task-Solving"]
    SimulationMode["Simulation Mode with Visualization"]
    GradioFramework["Gradio Framework"]
    BackendInterface["Backend Interface\n(Simulation/TaskSolving)"]
    AgentVerseCore["AgentVerse Core"]
    
    User --> GUIClass
    GUIClass --> ChatbotMode
    GUIClass --> SimulationMode
    ChatbotMode --> GradioFramework
    SimulationMode --> GradioFramework
    ChatbotMode --> BackendInterface
    SimulationMode --> BackendInterface
    BackendInterface --> AgentVerseCore
    GradioFramework --> User
```

Sources: [agentverse/gui.py:31-45](), [agentverse/gui.py:425-562]()

### GUI Implementation

The GUI is implemented through the `GUI` class, which manages:

1. **Backend Integration**: Connects to either the `Simulation` or `TaskSolving` backend
2. **State Management**: Tracks messages, turns remaining, and agent states
3. **Visualization**: Renders images representing the environment and agent interactions
4. **User Input Handling**: Processes user inputs and forwards them to the backend

The GUI initializes with a specific task:

```python
class GUI:
    def __init__(self, task: str, tasks_dir: str, ui_kwargs: Dict[str, str]):
        self.task = task
        # Initialize appropriate backend
        if task == "tasksolving/brainstorming":
            self.backend = TaskSolving.from_task(task, tasks_dir)
        else:
            self.backend = Simulation.from_task(task, tasks_dir)
```

Sources: [agentverse/gui.py:31-58]()

### GUI Modes

The GUI supports two primary modes of operation:

1. **Chatbot Mode**: Used for task-solving scenarios like brainstorming, presenting a simple chat interface where users can interact with multiple agents.

2. **Simulation Mode**: Used for visualization-heavy simulations like the NLP classroom, prisoner's dilemma, and software development scenarios. This mode displays images representing the environment and agents, along with text output showing agent conversations.

#### Mode Selection Logic

```mermaid
flowchart TD
    Start["Launch GUI"] --> TaskCheck{"Task Type?"}
    TaskCheck -->|"tasksolving/brainstorming"| ChatbotMode["Initialize Chatbot Interface"]
    TaskCheck -->|"Other tasks"| SimulationMode["Initialize Simulation Interface\nwith visualization"]
    ChatbotMode --> GradioBlocks["Create Gradio Blocks UI"]
    SimulationMode --> GradioBlocks
    GradioBlocks --> Launch["Launch UI Server"]
```

Sources: [agentverse/gui.py:425-564]()

### GUI-Backend Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI (agentverse/gui.py)"
    participant Backend as "AgentVerse Backend"
    
    User->>GUI: Launch simulation/task
    GUI->>Backend: Initialize Backend (Backend.from_task())
    Backend->>GUI: Return agent configuration
    
    User->>GUI: Click "Next" button
    GUI->>Backend: Request next step (Backend.next())
    Backend->>GUI: Return messages
    GUI->>GUI: Format messages & generate image
    GUI->>User: Update visualization
    
    opt User Input Enabled
        User->>GUI: Submit message
        GUI->>Backend: Forward user message (Backend.submit())
        Backend->>GUI: Return updated state
        GUI->>User: Update visualization
    end
    
    opt Autoplay Enabled
        GUI->>Backend: Automatic step requests
        Backend->>GUI: Stream of responses
        GUI->>User: Continuous updates
    end
```

Sources: [agentverse/gui.py:308-329](), [agentverse/gui.py:415-423](), [agentverse/gui.py:82-108]()

### Simulation Visualization

For simulation mode, the GUI visualizes the environment and agents using predefined images. Different simulations have different visualization styles:

- **NLP Classroom**: Shows a classroom with professor and students
- **Prisoner Dilemma**: Shows prisoners and police officers
- **SDE Team**: Shows software development team members
- **Database Diagnosis**: Shows database administrators

The visualization system uses OpenCV to manipulate images based on agent states and messages:

```python
def gen_img(self, data: List[Dict]):
    # Create appropriate background based on simulation type
    if self.task == "simulation/prisoner_dilemma":
        background = cv2.imread(f"{IMG_PATH}/prison/case_1.png")
    elif self.task == "simulation/db_diag":
        background = cv2.imread(f"{IMG_PATH}/db_diag/background.png")
    # ...
    
    # Add indicators for speaking agents
    for agent in agents_with_messages:
        img = cv2.imread(f"{IMG_PATH}/speaking.png", cv2.IMREAD_UNCHANGED)
        cover_img(background, img, (agent_position))
```

Sources: [agentverse/gui.py:194-273]()

### Available Simulations with GUI Support

| Simulation | Description | Launch Command |
|------------|-------------|----------------|
| NLP Classroom | Interactive classroom with professor and students | `agentverse-simulation-gui --task simulation/nlp_classroom_9players` |
| Prisoner Dilemma | Classical game theory scenario | `agentverse-simulation-gui --task simulation/prisoner_dilemma` |
| Software Design | Software development team collaboration | `agentverse-simulation-gui --task simulation/sde_team/sde_team_2players` |
| Database Administrator | Database diagnosis scenario | `agentverse-simulation-gui --task simulation/db_diag` |

Sources: [README_simulation_cases.md:10-47]()

### Example: Running the SDE Team Simulation

The Software Design Environment (SDE) simulation provides a collaborative coding environment with multiple agents:

```bash
agentverse-simulation-gui --task simulation/sde_team/sde_team_2players
```

This launches a simulation with:
- Code Writer: Implements code based on provided requirements
- Code Tester: Tests the code against unit tests
- Code Reviewer: Provides feedback on the implementation

The GUI visualizes the interaction between these agents and shows their messages in a conversation format.

Sources: [README_simulation_cases.md:29-37](), [agentverse/tasks/simulation/sde_team/readme.md:22-41]()

## UI Configuration and Customization

### GUI Configuration Parameters

When launching the GUI, you can customize its behavior using various parameters:

```python
gui = GUI(
    task="simulation/my_task", 
    tasks_dir="path/to/tasks", 
    ui_kwargs={
        "server_name": "0.0.0.0",
        "server_port": 7860,
        "share": True
    }
)
gui.launch()
```

These parameters are passed to Gradio's `launch()` method:

```python
demo.queue(concurrency_count=5, max_size=20).launch(**self.ui_kwargs)
```

Sources: [agentverse/gui.py:564]()

### UI Controls

The simulation mode GUI provides several controls:

- **Reset**: Resets the simulation to its initial state
- **Next**: Advances the simulation by one step
- **Start Autoplay**: Automatically advances the simulation
- **Stop Autoplay**: Stops the automatic advancement
- **Submit** (for interactive simulations): Allows user input

```python
reset_btn = gr.Button("Reset")
next_btn = gr.Button("Next", interactive=False)
stop_autoplay_btn = gr.Button("Stop Autoplay", interactive=False)
start_autoplay_btn = gr.Button("Start Autoplay", interactive=False)
```

Sources: [agentverse/gui.py:448-456]()

## Local Development and Requirements

AgentVerse UI components require the following key dependencies:

- **Gradio**: For creating the web-based GUI
- **OpenCV**: For image manipulation in visualizations
- **Optional Model Workers**: For running local language models

The package provides optional requirements for running local language models:

```
fschat[model_worker,webui]==0.2.30
```

Sources: [requirements_local.txt:1]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [MANIFEST.in](MANIFEST.in)
- [README_simulation_cases.md](README_simulation_cases.md)
- [README_tasksolving_cases.md](README_tasksolving_cases.md)
- [agentverse_command/__init__.py](agentverse_command/__init__.py)
- [agentverse_command/main_simulation_cli.py](agentverse_command/main_simulation_cli.py)
- [agentverse_command/main_tasksolving_cli.py](agentverse_command/main_tasksolving_cli.py)
- [data/mgsm/test_sample.jsonl](data/mgsm/test_sample.jsonl)
- [requirements_local.txt](requirements_local.txt)
- [setup.py](setup.py)

</details>



This document explains the command-line tools available in AgentVerse, which allow users to run simulations and task-solving scenarios without a graphical interface. For information about the graphical user interface, see [Graphical User Interface](#5.2).

## Overview

AgentVerse provides several command-line tools that enable developers and researchers to leverage the framework's capabilities directly from the terminal. These tools are automatically installed with the AgentVerse package and serve as the primary interface for running simulations and task-solving pipelines in headless environments.

```mermaid
graph TD
    subgraph "AgentVerse CLI Commands"
        agentverse-simulation["agentverse-simulation
        (Run simulation in CLI)"]
        agentverse-simulation-gui["agentverse-simulation-gui
        (Launch simulation with GUI)"]
        agentverse-tasksolving["agentverse-tasksolving
        (Run task-solving in CLI)"]
        agentverse-benchmark["agentverse-benchmark
        (Evaluate task performance)"]
    end
    
    agentverse-simulation --> |Uses| SimulationFramework["Simulation Framework"]
    agentverse-simulation-gui --> |Uses| SimulationFramework
    agentverse-simulation-gui --> |Launches| WebInterface["Web Interface"]
    agentverse-tasksolving --> |Uses| TaskSolvingFramework["Task-Solving Framework"]
    agentverse-benchmark --> |Uses| BenchmarkSystem["Benchmark System"]
    
    SimulationFramework --> AgentVerseCore["AgentVerse Core"]
    TaskSolvingFramework --> AgentVerseCore
    BenchmarkSystem --> AgentVerseCore
```

Sources: [setup.py:48-55]()

## Installation

The command-line tools are automatically installed when you install the AgentVerse package. The CLI commands are defined as entry points in the package's setup file.

```bash
# Install AgentVerse with standard dependencies
pip install agentverse

# Install with support for local models
pip install agentverse[local]
```

Sources: [setup.py:43-46](), [requirements_local.txt:1-2]()

## Available CLI Commands

### agentverse-simulation

This command runs a simulation scenario using the command-line interface, without launching a GUI.

**Usage:**
```bash
agentverse-simulation --task TASK_PATH [--tasks_dir TASKS_DIR] [--debug]
```

**Arguments:**
- `--task`: Path to the simulation task configuration (relative to tasks directory)
- `--tasks_dir`: Custom directory containing task configurations (optional)
- `--debug`: Enable debug logging (optional)

**Examples:**
```bash
# Run prisoner's dilemma simulation
agentverse-simulation --task simulation/prisoner_dilemma

# Run NLP classroom simulation with 9 players
agentverse-simulation --task simulation/nlp_classroom_9players
```

Sources: [agentverse_command/main_simulation_cli.py:1-27](), [README_simulation_cases.md:10-13]()

### agentverse-tasksolving

This command runs a task-solving pipeline where multiple agents collaborate to solve a specific problem.

**Usage:**
```bash
agentverse-tasksolving --task TASK_PATH [--tasks_dir TASKS_DIR] [--debug]
```

**Arguments:**
- `--task`: Path to the task-solving configuration (relative to tasks directory)
- `--tasks_dir`: Custom directory containing task configurations (optional)
- `--debug`: Enable debug logging (optional)

**Examples:**
```bash
# Run brainstorming task
agentverse-tasksolving --task tasksolving/brainstorming

# Run mathematical problem-solving task
agentverse-tasksolving --task tasksolving/mgsm/gpt-3.5
```

Sources: [agentverse_command/main_tasksolving_cli.py:1-35](), [.github/workflows/test.yml:41]()

### agentverse-benchmark

This command allows users to benchmark and evaluate task-solving performance across multiple examples.

**Usage:**
```bash
agentverse-benchmark --task TASK_PATH --dataset_path DATASET --output_path OUTPUT_DIR [--overwrite] [--tasks_dir TASKS_DIR]
```

**Arguments:**
- `--task`: Path to the task configuration to benchmark
- `--dataset_path`: Path to the dataset file (usually in JSONL format)
- `--output_path`: Directory to store benchmark results
- `--overwrite`: Flag to overwrite existing results (optional)
- `--tasks_dir`: Custom directory containing task configurations (optional)

**Example:**
```bash
# Benchmark a math problem-solving task on a test dataset
agentverse-benchmark --task tasksolving/mgsm/gpt-3.5 --dataset_path data/mgsm/test_sample.jsonl --output_path results --overwrite
```

Sources: [.github/workflows/test.yml:41-42](), [setup.py:50](), [data/mgsm/test_sample.jsonl:1]()

### agentverse-simulation-gui

This command launches a simulation with the web-based graphical user interface.

**Usage:**
```bash
agentverse-simulation-gui --task TASK_PATH [--tasks_dir TASKS_DIR] [--debug]
```

**Arguments:**
- Same as `agentverse-simulation`

For more information about using the GUI, see [Graphical User Interface](#5.2).

Sources: [setup.py:52](), [README_simulation_cases.md:12-13]()

## CLI Workflow

The following diagram illustrates the typical workflow when using the AgentVerse CLI commands:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Command"
    participant Config as "Configuration System"
    participant Framework as "Framework (Simulation/TaskSolving)"
    participant LLM as "Language Models"
    
    User->>CLI: Execute command with task parameter
    CLI->>Config: Load task configuration
    Config->>Framework: Initialize environment & agents
    Framework->>LLM: Connect to LLM service
    
    loop Execution
        Framework->>Framework: Run agent interactions
        Framework->>User: Display progress/results
    end
    
    Framework->>User: Return final results
```

Sources: [agentverse_command/main_simulation_cli.py:21-23](), [agentverse_command/main_tasksolving_cli.py:29-31]()

## Task Configuration

When using CLI commands, you specify the task to run through the `--task` parameter. Tasks are organized in a directory structure within the AgentVerse package:

```
agentverse/tasks/
├── simulation/
│   ├── nlp_classroom_9players/
│   ├── prisoner_dilemma/
│   ├── sde_team/
│   │   └── sde_team_2players/
│   └── db_diag/
└── tasksolving/
    ├── brainstorming/
    └── mgsm/
        └── gpt-3.5/
```

The task directory contains configuration files that define the environment, agents, and other parameters needed to run the simulation or task-solving scenario.

You can also specify a custom tasks directory using the `--tasks_dir` parameter.

Sources: [agentverse_command/main_simulation_cli.py:9-14](), [agentverse_command/main_tasksolving_cli.py:13-23](), [MANIFEST.in:1-2]()

## Example Use Cases

The following table shows some common use cases for the AgentVerse CLI tools:

| Use Case | CLI Command | Example |
|----------|-------------|---------|
| Run a classroom simulation | agentverse-simulation | `agentverse-simulation --task simulation/nlp_classroom_9players` |
| Run a prisoner's dilemma game | agentverse-simulation | `agentverse-simulation --task simulation/prisoner_dilemma` |
| Run a software development team simulation | agentverse-simulation-gui | `agentverse-simulation-gui --task simulation/sde_team/sde_team_2players` |
| Solve a mathematical problem | agentverse-tasksolving | `agentverse-tasksolving --task tasksolving/mgsm/gpt-3.5` |
| Benchmark a task solver | agentverse-benchmark | `agentverse-benchmark --task tasksolving/mgsm/gpt-3.5 --dataset_path data/mgsm/test_sample.jsonl --output_path results` |

Sources: [README_simulation_cases.md:10-46](), [.github/workflows/test.yml:41]()

## Command Implementation Architecture

The following diagram shows how the CLI commands are implemented and their relationship to the core AgentVerse components:

```mermaid
classDiagram
    class Entry_Points {
        agentverse-simulation
        agentverse-simulation-gui
        agentverse-tasksolving
        agentverse-benchmark
    }
    
    class main_simulation_cli {
        -ArgumentParser parser
        +cli_main()
    }
    
    class main_tasksolving_cli {
        -ArgumentParser parser
        +cli_main()
    }
    
    class benchmark {
        -ArgumentParser parser
        +cli_main()
    }
    
    class main_simulation_gui {
        -ArgumentParser parser
        +cli_main()
    }
    
    class Simulation {
        +from_task(task_path, tasks_dir)
        +run()
    }
    
    class TaskSolving {
        +from_task(task_path, tasks_dir)
        +run()
    }
    
    Entry_Points --> main_simulation_cli: agentverse-simulation
    Entry_Points --> main_tasksolving_cli: agentverse-tasksolving
    Entry_Points --> benchmark: agentverse-benchmark
    Entry_Points --> main_simulation_gui: agentverse-simulation-gui
    
    main_simulation_cli --> Simulation: uses
    main_tasksolving_cli --> TaskSolving: uses
    main_simulation_gui --> Simulation: uses
```

Sources: [setup.py:48-55](), [agentverse_command/main_simulation_cli.py:21-23](), [agentverse_command/main_tasksolving_cli.py:29-31]()

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/simulation_agent/conversation.py](agentverse/agents/simulation_agent/conversation.py)
- [agentverse/agentverse.py](agentverse/agentverse.py)
- [agentverse/demo.py](agentverse/demo.py)
- [agentverse/gui.py](agentverse/gui.py)
- [agentverse/tasks/simulation/sde_team/readme.md](agentverse/tasks/simulation/sde_team/readme.md)
- [documentation/index.html](documentation/index.html)
- [documentation/style.css](documentation/style.css)
- [imgs/agentverse](imgs/agentverse)
- [imgs/db_diag/-1.png](imgs/db_diag/-1.png)
- [imgs/db_diag/speaking.png](imgs/db_diag/speaking.png)
- [imgs/docs/Python-virtual-env.png](imgs/docs/Python-virtual-env.png)
- [imgs/docs/environmentKeys.png](imgs/docs/environmentKeys.png)
- [imgs/docs/prisoner_env.png](imgs/docs/prisoner_env.png)
- [imgs/docs/simulations.png](imgs/docs/simulations.png)
- [imgs/docs/ts_env.png](imgs/docs/ts_env.png)
- [imgs/sde/1.png](imgs/sde/1.png)
- [imgs/sde/2.png](imgs/sde/2.png)
- [imgs/sde/speaking.png](imgs/sde/speaking.png)

</details>



The AgentVerse framework provides a Graphical User Interface (GUI) that allows users to visualize and interact with agent simulations and task-solving scenarios. This document covers the implementation, architecture, and usage of the GUI system. For information about the Command Line Interface, see [Command Line Interface](#5.1).

## Overview

The AgentVerse GUI is built using Gradio, a Python library for creating web interfaces. It provides visualization for different types of agent scenarios including:

- Simulation scenarios (such as prisoner's dilemma, database diagnostics, and software development teams)
- Task-solving scenarios (such as brainstorming)

The GUI renders agents and their interactions visually, allowing users to observe agent behaviors, step through simulation turns, and in some cases directly interact with agents.

Sources: [agentverse/gui.py:1-35]()

## Architecture

The GUI system sits on top of the core AgentVerse framework, providing a visual interface to the simulation and task-solving capabilities.

### GUI Component Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        GUI["GUI Class"]
        Gradio["Gradio Interface"]
    end

    subgraph "AgentVerse Core"
        Simulation["Simulation Class"]
        TaskSolving["TaskSolving Class"]
        Agents["Agents"]
        Environment["Environment"]
    end

    subgraph "Resources"
        Images["Image Assets"]
    end

    User["User"] --> GUI
    GUI --> Gradio
    Gradio --> User
    
    GUI --> Simulation
    GUI --> TaskSolving
    
    Simulation --> Agents
    Simulation --> Environment
    TaskSolving --> Agents
    
    GUI --> Images
```

Sources: [agentverse/gui.py:31-48](), [agentverse/agentverse.py:20-45]()

### GUI Class Structure

```mermaid
classDiagram
    class GUI {
        -messages: List
        -task: str
        -ui_kwargs: Dict
        -backend: Simulation or TaskSolving
        -turns_remain: int
        -agent_id: Dict
        -stu_num: int
        -autoplay: bool
        -image_now: Any
        -text_now: str
        -tot_solutions: int
        -solution_status: List
        +__init__(task, tasks_dir, ui_kwargs)
        +get_avatar(idx)
        +stop_autoplay()
        +start_autoplay()
        +delay_gen_output()
        +delay_reset()
        +reset(stu_num)
        +gen_img(data)
        +return_format(messages)
        +gen_output()
        +gen_message()
        +submit(message)
        +launch(single_agent, discussion_mode)
    }

    class Simulation {
        +from_task(task, tasks_dir)
        +reset()
        +next()
        +submit(message)
    }

    class TaskSolving {
        +from_task(task, tasks_dir)
        +iter_run(single_agent, discussion_mode)
    }

    GUI --> Simulation : uses
    GUI --> TaskSolving : uses
```

Sources: [agentverse/gui.py:31-131](), [agentverse/gui.py:425-565]()

## Interface Components

The GUI provides different interface elements depending on the type of task:

### Simulation Interface Elements

For simulation scenarios (like prisoner's dilemma, database diagnostics, or SDE team), the interface includes:

- Visual representation of agents with background images
- Speaking indicators for active agents
- Message display area showing conversation history
- Control buttons (Reset, Next, Start/Stop Autoplay)
- Task-specific UI elements (e.g., solution buttons for database diagnostics)

### Task-Solving Interface Elements

For task-solving scenarios (like brainstorming), the interface uses a chatbot-style UI:

- Text input field for user queries
- Chat history display showing the conversation between user and agents
- Auto-scrolling message area

### Common Control Elements

```mermaid
flowchart LR
    subgraph "GUI Controls"
        Reset["Reset Button"]
        Next["Next Button"]
        StartAutoplay["Start Autoplay Button"]
        StopAutoplay["Stop Autoplay Button"]
        MessageDisplay["Message Display"]
    end

    subgraph "Task-Specific Controls"
        UserInput["User Input Field (for some tasks)"]
        Submit["Submit Button (for some tasks)"]
        SolutionButtons["Solution Buttons (for DB Diag task)"]
    end

    Reset --> GUI["GUI System"]
    Next --> GUI
    StartAutoplay --> GUI
    StopAutoplay --> GUI
    UserInput --> Submit
    Submit --> GUI
    GUI --> MessageDisplay
    GUI --> SolutionButtons
```

Sources: [agentverse/gui.py:445-475](), [agentverse/gui.py:427-442]()

## Initialization and Operation

The GUI is initialized with a specific task and launched using Gradio:

```mermaid
sequenceDiagram
    participant User
    participant GUI as GUI Class
    participant Backend as Simulation/TaskSolving
    participant Agents
    participant Environment

    User->>GUI: Launch GUI with task
    GUI->>Backend: Initialize backend with task
    Backend->>Agents: Create agents
    Backend->>Environment: Initialize environment
    GUI->>GUI: Load images and assets
    GUI->>User: Display initial interface

    loop Interaction
        alt Reset
            User->>GUI: Click Reset
            GUI->>Backend: Reset()
            Backend->>Agents: Reset agents
            Backend->>Environment: Reset environment
            GUI->>User: Update display
        else Next Step
            User->>GUI: Click Next
            GUI->>Backend: next()
            Backend->>Agents: Process agent steps
            Backend->>Environment: Update environment
            Backend->>GUI: Return messages
            GUI->>User: Update display with new messages
        else Autoplay
            User->>GUI: Click Start Autoplay
            loop While autoplay and turns remain
                GUI->>Backend: next()
                Backend->>GUI: Return messages
                GUI->>User: Update display
            end
        else Submit (for interactive tasks)
            User->>GUI: Enter message and submit
            GUI->>Backend: submit(message)
            Backend->>Agents: Process user input
            Backend->>GUI: Return response messages
            GUI->>User: Update display with responses
        end
    end
```

Sources: [agentverse/gui.py:425-565](), [agentverse/gui.py:309-329]()

## Key Methods

The `GUI` class includes several important methods:

1. **Initialization**: `__init__` sets up the backend and initial state
2. **Control Methods**:
   - `reset`: Resets the simulation to its initial state
   - `gen_output`: Generates output for the next step
   - `start_autoplay` / `stop_autoplay`: Controls automatic progression
3. **Rendering Methods**:
   - `gen_img`: Generates visual representation of agents
   - `gen_message`: Formats agent messages for display
4. **Interaction Methods**:
   - `submit`: Handles user input submission
   - `launch`: Creates and launches the Gradio interface

### Message Flow

```mermaid
flowchart TD
    Backend["Backend (Simulation/TaskSolving)"] -->|return_message| Format["return_format()"]
    Format -->|formatted data| GenImg["gen_img()"]
    Format -->|message data| Messages["messages list"]
    Messages --> GenMessage["gen_message()"]
    GenImg -->|image| Display["Display Update"]
    GenMessage -->|formatted HTML| Display
```

Sources: [agentverse/gui.py:275-307](), [agentverse/gui.py:308-329](), [agentverse/gui.py:331-414]()

## Visual Rendering

The GUI uses a system of overlaid images to represent agents and their states:

1. **Background Images**: Task-specific backgrounds (classroom, prison, SDE team)
2. **Agent Avatars**: Images representing each agent
3. **State Indicators**: Speaking bubbles, hand-raising indicators

The `gen_img` method handles the image composition:

```mermaid
flowchart LR
    subgraph "Image Rendering Process"
        LoadBackground["Load Background Image"]
        LoadAvatars["Load Agent Avatars"]
        LoadIndicators["Load State Indicators"]
        CoverImg["cover_img Function"]
        ConvertImage["Convert to RGB"]
    end

    LoadBackground --> CoverImg
    LoadAvatars --> CoverImg
    LoadIndicators --> CoverImg
    CoverImg --> ConvertImage
    ConvertImage --> FinalImage["Final Rendered Image"]
```

Sources: [agentverse/gui.py:17-28](), [agentverse/gui.py:194-273]()

## Task-Specific Customizations

The GUI adapts to different tasks:

### Prisoner's Dilemma

- Special background images for different case states
- Specific positioning of speaking indicators

### Database Diagnostics

- Solution suggestion buttons
- Knowledge display with highlighted terms
- Interactive user input

### SDE Team Simulation

- Software development team layout
- Code testing feedback display

### Task-Solving (Brainstorming)

- Chat-like interface
- Progressive responses from agents

Sources: [agentverse/gui.py:167-193](), [agentverse/gui.py:204-240](), [agentverse/gui.py:347-397]()

## Launching the GUI

The GUI is launched using Gradio's queue system to handle multiple users:

```python
demo.queue(concurrency_count=5, max_size=20).launch(**self.ui_kwargs)
```

The `ui_kwargs` parameter allows passing additional parameters to Gradio's launch method for customization such as server port, sharing options, etc.

For brainstorming tasks, a simpler chatbot interface is used:

```mermaid
flowchart TD
    Launch["launch()"] -->|tasksolving/brainstorming| ChatInterface["Create Chatbot Interface"]
    Launch -->|simulation tasks| SimInterface["Create Simulation Interface"]
    
    ChatInterface --> GradioBlocks["Gradio Blocks UI"]
    SimInterface --> GradioBlocks
    
    GradioBlocks --> Queue["Queue System"]
    Queue --> WebServer["Web Server"]
```

Sources: [agentverse/gui.py:425-441](), [agentverse/gui.py:564-565]()

## Usage Example

To use the GUI, you would typically:

1. Create an instance of the GUI class with a specific task
2. Call the launch method to start the web interface
3. Interact with the interface to observe or participate in agent interactions

Example code structure:
```python
from agentverse import GUI

# Initialize the GUI with a task
gui = GUI(task="simulation/prisoner_dilemma", tasks_dir="path/to/tasks", ui_kwargs={})

# Launch the GUI
gui.launch()
```

Sources: [agentverse/gui.py:31-48](), [agentverse/gui.py:425-565]()

## Differences from Demo Implementation

The current GUI system evolved from an earlier demo implementation (`demo.py`). Key improvements include:

1. Support for both simulation and task-solving scenarios
2. Better organization of image paths
3. More configurable initialization
4. Enhanced UI features

Sources: [agentverse/demo.py:1-487](), [agentverse/gui.py:1-565]()

## Summary

The AgentVerse GUI provides a visual and interactive way to observe and interact with agent-based simulations and task-solving scenarios. It uses Gradio to create web interfaces that visualize agent states, conversations, and interactions. The system is adaptable to different types of tasks and provides different interface elements accordingly.

The GUI bridges the gap between the technical agent framework and human users, making agent behaviors more accessible and interpretable through visual representation and interactive controls.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/logging.py](agentverse/logging.py)
- [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml](agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml)
- [dataloader/commongen.py](dataloader/commongen.py)
- [scripts/run_local_model_server.sh](scripts/run_local_model_server.sh)

</details>



This document covers advanced features and customization options for power users and contributors of the AgentVerse framework. It builds upon the foundations explained in other sections of the documentation, focusing on technical aspects that enable deeper customization and optimization of agent systems.

For information about basic concepts and architecture, see [Core Architecture](#2). For specific implementations of agent systems, refer to [Task-Solving Framework](#3) and [Simulation Framework](#4).

## Logging System

The AgentVerse logging system provides comprehensive monitoring and debugging capabilities for tracking agent behaviors, system events, and interactions.

```mermaid
classDiagram
    class Logger {
        -typing_console_handler: TypingConsoleHandler
        -console_handler: ConsoleHandler
        -file_handler: FileHandler
        -typing_logger: Logger
        -logger: Logger
        -json_logger: Logger
        -speak_mode: bool
        -chat_plugins: List
        +typewriter_log(title, title_color, content, speak_text, level)
        +debug(message, title, title_color)
        +info(message, title, title_color)
        +warn(message, title, title_color)
        +error(title, message)
        +log_json(data, file_name)
        +log_prompt(prompt)
        +get_log_directory()
    }
    
    class TypingConsoleHandler {
        +emit(record)
    }
    
    class ConsoleHandler {
        +emit(record)
    }
    
    class JsonFileHandler {
        +emit(record)
    }
    
    class AutoGptFormatter {
        +format(record)
    }
    
    Logger --> TypingConsoleHandler : "uses"
    Logger --> ConsoleHandler : "uses"
    Logger --> JsonFileHandler : "uses"
    TypingConsoleHandler --> AutoGptFormatter : "uses"
    ConsoleHandler --> AutoGptFormatter : "uses"
```

The `Logger` class is implemented as a Singleton pattern and offers various logging methods:

| Method | Purpose | Example |
|--------|---------|---------|
| `typewriter_log()` | Console output with simulated typing effect | `logger.typewriter_log("Title", Fore.GREEN, "Content")` |
| `debug()`, `info()`, `warn()` | Standard logging at different levels | `logger.info("Message", "Title", Fore.BLUE)` |
| `error()` | Error logging with red highlighting | `logger.error("Error Title", "Error message")` |
| `log_json()` | JSON data logging to separate files | `logger.log_json(data_dict, "data.json")` |
| `log_prompt()` | Specialized logging for LLM prompts | `logger.log_prompt(prompt_list)` |

Log destinations include:
- Console (with or without typing simulation)
- `activity.log` file for general logs
- `error.log` file for error messages
- Custom JSON files for structured data storage

Sources: [agentverse/logging.py:1-292]()

## Testing and CI/CD

AgentVerse implements a testing framework and continuous integration/deployment pipeline to ensure code quality and reliability.

```mermaid
graph TD
    Developer["Developer"] -->|"Push code"| Repository["GitHub Repository"]
    Repository -->|"Trigger"| CI["CI/CD Pipeline"]
    
    CI -->|"Run"| UnitTests["Unit Tests"]
    CI -->|"Run"| IntegrationTests["Integration Tests"]
    CI -->|"Generate"| Documentation["Documentation"]
    
    UnitTests -->|"Report"| TestResults["Test Results"]
    IntegrationTests -->|"Report"| TestResults
    TestResults -->|"If passing"| Deployment["Deployment"]
    
    Deployment -->|"Update"| Package["Package Distribution"]
    Deployment -->|"Update"| DocSite["Documentation Site"]
```

For contributors to the AgentVerse codebase:
- Run tests locally before submitting pull requests
- Ensure new features include appropriate test coverage
- Follow the established code style and documentation patterns
- Check that CI pipeline passes before merging changes

## Using Local Language Models

AgentVerse supports using local language models as an alternative to API-based models, providing benefits such as reduced API costs, enhanced privacy, and flexible model selection.

```mermaid
graph TD
    User["User"] -->|"Execute"| Script["run_local_model_server.sh"]
    Script -->|"Launch"| Components["Server Components"]
    
    Components -->|"Start"| Controller["FastChat Controller"]
    Components -->|"Start"| Worker["Multi Model Worker"]
    Components -->|"Start"| APIServer["OpenAI API Server"]
    
    Controller -->|"Port: 20002"| Network["Network"]
    Worker -->|"Port: 21002"| Network
    APIServer -->|"Port: 5000"| Network
    
    Worker -->|"Load"| LLM["Local LLM (llama-2-7b-chat-hf)"]
    
    AgentConfig["Agent Config"] -->|"Specify"| LLMConfig["llm_type: local"]
    LLMConfig -->|"Connect to"| APIServer
```

### Setup Process

1. **Install dependencies**:
   - FastChat (`pip install fschat`)
   - Model-specific dependencies

2. **Download a compatible model**:
   - Llama-2-7b-chat-hf or similar

3. **Run the local model server**:
   ```bash
   # Set environment variables
   MODEL_PATH="meta-llama/Llama-2-7b-chat-hf"
   MODEL_NAME="llama-2-7b-chat-hf"
   CONTROLLER_PORT=20002
   
   # Start the server components
   python -m fastchat.serve.controller --host 127.0.0.1 --port ${CONTROLLER_PORT}
   python -m fastchat.serve.multi_model_worker \
       --model-path ${MODEL_PATH} \
       --model-names ${MODEL_NAME} \
       --controller-address http://127.0.0.1:${CONTROLLER_PORT}
   python -m fastchat.serve.openai_api_server --port 5000 \
       --controller-address http://127.0.0.1:${CONTROLLER_PORT}
   ```

4. **Configure your agent to use the local model**:
   ```yaml
   llm:
     llm_type: local
     model: llama-2-7b-chat-hf
     temperature: 0
     max_tokens: 1024
   ```

Example configuration from CommonGen task:

```yaml
agents:
  - agent_type: solver
    name: Planner
    llm:
      llm_type: local
      model: llama-2-7b-chat-hf
      temperature: 0
      max_tokens: 1024
```

Sources: 
- [scripts/run_local_model_server.sh:1-15]()
- [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml:115-119]()

## Tool Integration

AgentVerse supports equipping agents with tools that extend their capabilities beyond language generation, allowing interaction with external systems and specialized operations.

```mermaid
graph TD
    Agent["ToolAgent"] -->|"Contains"| ToolManager["Tool Manager"]
    ToolManager -->|"Accesses"| ToolRegistry["Tool Registry"]
    
    ToolRegistry -->|"Contains"| Tool1["SearchTool"]
    ToolRegistry -->|"Contains"| Tool2["CalculatorTool"]
    ToolRegistry -->|"Contains"| Tool3["CodeExecutionTool"]
    ToolRegistry -->|"Contains"| Tool4["CustomTool"]
    
    Agent -->|"Processes"| Input["User Input"]
    Agent -->|"Identifies"| ToolInvocation["Tool Invocation"]
    ToolInvocation -->|"Selects"| SelectedTool["Selected Tool"]
    SelectedTool -->|"Executes"| Operation["Tool Operation"]
    Operation -->|"Returns"| Result["Result"]
    Result -->|"Incorporates into"| Response["Agent Response"]
```

### Tool System Features

- **Tool Registry**: Central registry for tool discovery and instantiation
- **Tool Interface**: Standard interface for consistent integration
- **Tool Selection Logic**: Mechanisms for selecting appropriate tools
- **Result Processing**: Handling and incorporating tool outputs
- **Custom Tool Development**: Framework for creating specialized tools

Tools enable agents to:
- Retrieve real-time information
- Perform calculations and data processing
- Execute code in various languages
- Access external APIs and services
- Manipulate files and databases

The tool system follows AgentVerse's registry pattern, allowing for dynamic tool registration and discovery at runtime.

### Integration Example

In a typical workflow:
1. An agent receives input requiring external capabilities
2. The agent identifies which tool can fulfill the requirement
3. The agent calls the tool with appropriate parameters
4. The tool executes its functionality and returns results
5. The agent incorporates the results into its response

For custom tool development, developers can extend the base tool interface and register their tool with the appropriate registry.

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/logging.py](agentverse/logging.py)

</details>



## Overview

The AgentVerse Logging System provides a flexible and feature-rich logging infrastructure for both internal system operations and user debugging. It supports multiple output formats (console, file, JSON), different logging levels, and special features like typed animation output for enhanced user experience.

The system is designed to handle both traditional text-based logging and structured data logging through JSON, making it suitable for both human and machine consumption of log information.

## Architecture

The logging system in AgentVerse is built on top of Python's standard `logging` module with customizations for agent-based systems. It implements a singleton pattern to ensure consistent logging behavior throughout the application.

### Logging System Components

```mermaid
classDiagram
    class "Logger" {
        -typing_logger
        -logger
        -json_logger
        +typewriter_log()
        +debug()
        +info()
        +warn()
        +error()
        +log_json()
        +log_prompt()
    }
    
    class "TypingConsoleHandler" {
        +emit()
    }
    
    class "ConsoleHandler" {
        +emit()
    }
    
    class "AutoGptFormatter" {
        +format()
    }
    
    class "JsonFileHandler" {
        +emit()
    }
    
    class "JsonFormatter" {
        +format()
    }
    
    class "Python logging.Logger" {
        +addHandler()
        +log()
        +debug()
        +info()
        +warning()
        +error()
    }
    
    "Logger" --> "Python logging.Logger" : uses
    "Logger" --> "TypingConsoleHandler" : has
    "Logger" --> "ConsoleHandler" : has
    "Logger" --> "AutoGptFormatter" : uses
    "Logger" --> "JsonFileHandler" : uses
    "Logger" --> "JsonFormatter" : uses
    "TypingConsoleHandler" --|> "logging.StreamHandler" : inherits
    "ConsoleHandler" --|> "logging.StreamHandler" : inherits
    "AutoGptFormatter" --|> "logging.Formatter" : inherits
    "JsonFileHandler" --|> "logging.FileHandler" : inherits
    "JsonFormatter" --|> "logging.Formatter" : inherits
```

Sources: [agentverse/logging.py:32-193]()

### Logging Flow

```mermaid
graph TD
    A["Application Code"] -->|"logger.info/debug/warn/error"| B["Logger"]
    A -->|"logger.typewriter_log"| B
    A -->|"logger.log_json"| B
    A -->|"logger.log_prompt"| B
    
    B -->|"For console with typing effect"| C["typing_logger"]
    B -->|"For regular console output"| D["logger"]
    B -->|"For JSON data"| E["json_logger"]
    
    C -->|"format message"| F["AutoGptFormatter"]
    D -->|"format message"| F
    E -->|"format message"| G["JsonFormatter"]
    
    F -->|"output to console"| H["TypingConsoleHandler"]
    F -->|"output to console"| I["ConsoleHandler"]
    F -->|"save to file"| J["FileHandler (activity.log)"]
    F -->|"save errors"| K["FileHandler (error.log)"]
    G -->|"save to JSON file"| L["JsonFileHandler"]
    
    H -->|"simulated typing"| M["Console Output"]
    I -->|"direct output"| M
    J --> N["Log Files"]
    K --> N
    L --> N
```

Sources: [agentverse/logging.py:32-193](), [agentverse/logging.py:219-239](), [agentverse/logging.py:241-247]()

## Key Components

### Logger Class

The central component of the logging system is the `Logger` class, implemented as a singleton to ensure a consistent logging interface throughout the application.

```mermaid
classDiagram
    class "Logger" {
        -typing_console_handler: TypingConsoleHandler
        -console_handler: ConsoleHandler
        -file_handler: FileHandler
        -typing_logger: logging.Logger
        -logger: logging.Logger
        -json_logger: logging.Logger
        -speak_mode: bool
        -chat_plugins: List
        +typewriter_log()
        +debug()
        +info()
        +warn()
        +error()
        +log_json()
        +log_prompt()
        +set_level()
        +double_check()
        +get_log_directory()
    }
```

Sources: [agentverse/logging.py:32-211]()

The Logger maintains three different logging channels:
- `typing_logger`: For console output with simulated typing effect
- `logger`: For standard logging without typing effects
- `json_logger`: For structured data logging in JSON format

### Custom Handlers

AgentVerse implements custom handlers to manage different types of log output:

#### TypingConsoleHandler

This handler creates a human-like typing animation when outputting logs to the console. It's useful for creating a more natural interaction experience.

Sources: [agentverse/logging.py:219-239]()

#### ConsoleHandler

A simplified console handler that outputs logs directly without animation.

Sources: [agentverse/logging.py:241-247]()

#### JsonFileHandler

Specialized handler for outputting structured data in JSON format to files.

Sources: [agentverse/logging.py:17-25]()

### Custom Formatters

AgentVerse uses custom formatters to control the appearance of log messages:

#### AutoGptFormatter

Handles special placeholders for colored output and maintains a version of the message without color codes.

Sources: [agentverse/logging.py:250-276]()

#### JsonFormatter

Simplifies the formatting of log records for JSON output.

Sources: [agentverse/logging.py:27-30]()

## Log Levels and Methods

The Logger supports standard log levels from Python's logging module:

| Log Level | Method | Description |
|-----------|--------|-------------|
| DEBUG | `logger.debug()` | Detailed information, typically for diagnosing problems |
| INFO | `logger.info()` | Confirmation that things are working as expected |
| WARN | `logger.warn()` | Indication that something unexpected happened, but the application still works |
| ERROR | `logger.error()` | Due to a more serious problem, the application couldn't perform a function |

Sources: [agentverse/logging.py:121-146]()

## Special Logging Features

### Typewriter Effect

The logging system can simulate typing animation for more natural-looking console output:

```python
logger.typewriter_log(
    title="Example Title",
    title_color=Fore.BLUE,
    content="This is the message content",
    level=logging.INFO
)
```

This produces console output where the text appears to be typed character by character, with random variations in typing speed to mimic human typing.

Sources: [agentverse/logging.py:102-119](), [agentverse/logging.py:219-239]()

### Colored Output

Log messages can include colored text using ANSI color codes (through the `colorama` library):

```python
logger.info("This is an informational message", title="INFO", title_color=Fore.BLUE)
logger.error("Operation Failed", "This is a detailed error message")
```

Errors are automatically colored red for visibility.

Sources: [agentverse/logging.py:121-146](), [agentverse/logging.py:250-276]()

### JSON Logging

For structured data, the system provides specialized JSON logging capabilities:

```python
data = {"key": "value", "results": [1, 2, 3]}
logger.log_json(data, "results.json")
```

This creates a formatted JSON file with the provided data, useful for storing structured information that needs to be machine-readable.

Sources: [agentverse/logging.py:179-192](), [agentverse/logging.py:17-25]()

### Prompt Logging

The system includes a specialized method for logging LLM prompts:

```python
logger.log_prompt(prompt_list)
```

This formats and logs the prompt messages with clear separation between different roles and highlights function calls.

Sources: [agentverse/logging.py:194-206]()

## Log File Structure

The logging system creates and manages a logs directory with several file types:

| File | Purpose |
|------|---------|
| `activity.log` | Records all log messages at DEBUG level or higher |
| `error.log` | Records only ERROR level messages with additional context information |
| Custom JSON files | Created when using `log_json()` method |

The log directory is created at `[project_root]/logs` if it doesn't already exist.

Sources: [agentverse/logging.py:40-80](), [agentverse/logging.py:179-192]()

## Using the Logging System

### Getting the Logger Instance

To use the logging system in your code:

```python
from agentverse.logging import get_logger

logger = get_logger()
logger.info("This is an information message")
```

Sources: [agentverse/logging.py:282-286]()

### Setting Log Levels

You can control the verbosity of logging by setting the log level:

```python
logger.set_level(logging.DEBUG)  # Show all messages
logger.set_level(logging.ERROR)  # Show only errors
```

Sources: [agentverse/logging.py:164-166]()

### Utility Functions

The module provides a convenience function for typewriter logging:

```python
from agentverse.logging import typewriter_log

typewriter_log("This will be displayed with typing animation", color=Fore.GREEN)
```

Sources: [agentverse/logging.py:289-291]()

## Integration with AgentVerse

The logging system is designed to be used throughout the AgentVerse framework for both internal logging and debugging purposes. It serves as a centralized mechanism for monitoring agent interactions, environment changes, and system operations.

When agents perform actions or update their state, these events are typically logged using appropriate log levels and can be tracked in the log files or observed through the console output.

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [agentverse_command/__init__.py](agentverse_command/__init__.py)
- [agentverse_command/main_simulation_cli.py](agentverse_command/main_simulation_cli.py)
- [agentverse_command/main_tasksolving_cli.py](agentverse_command/main_tasksolving_cli.py)
- [data/mgsm/test_sample.jsonl](data/mgsm/test_sample.jsonl)
- [dataloader/humaneval.py](dataloader/humaneval.py)

</details>



This document outlines the testing framework and continuous integration/continuous deployment (CI/CD) pipeline used in the AgentVerse project. It covers how tests are configured, executed, and automated through the CI/CD process. For information on debugging and logging, see [Logging System](#6.1).

## Overview of Testing in AgentVerse

AgentVerse employs a testing strategy focused on validating the functionality of its multi-agent systems across different operating systems. The testing approach primarily focuses on functional testing of task-solving capabilities through benchmark tasks.

```mermaid
flowchart TD
    subgraph "AgentVerse Testing Architecture"
        Tests["Test Suite"] --> BenchmarkTests["Benchmark Tests"]
        BenchmarkTests --> MGSM["MGSM Math Problems"]
        BenchmarkTests --> HumanEval["HumanEval Code Tasks"]
        
        Tests --> CI["CI Pipeline"]
        CI --> GithubActions["GitHub Actions"]
        
        GithubActions --> CrossPlatform["Cross-Platform Testing"]
        CrossPlatform --> MacOS["macOS"]
        CrossPlatform --> Windows["Windows"]
        CrossPlatform --> Ubuntu["Ubuntu"]
    end
```

Sources: [.github/workflows/test.yml:1-43](), [dataloader/humaneval.py:1-22]()

## Continuous Integration Pipeline

AgentVerse uses GitHub Actions for continuous integration to automatically test code changes across multiple platforms. The CI pipeline is triggered on:
- Push events to the main branch
- Pull requests targeting the main branch

### CI Workflow Architecture

```mermaid
flowchart TB
    subgraph "GitHub Repository Events"
        push["Push to main branch"]
        pr["Pull Request to main"]
    end
    
    subgraph "GitHub Actions Workflow"
        trigger["Trigger test.yml workflow"]
        cancel["Cancel previous runs"]
        setup["Setup Python 3.9"]
        deps["Install dependencies"]
        envVars["Set environment variables"]
        develop["Run setup.py develop"]
        benchmark["Run benchmark test"]
        evaluate["Evaluate results"]
    end
    
    push --> trigger
    pr --> trigger
    trigger --> cancel --> setup --> deps --> envVars --> develop --> benchmark --> evaluate
    
    subgraph "Environment Variables"
        apiKey["OPENAI_API_KEY"]
        org["OPENAI_ORGANIZATION"]
        baseUrl["OPENAI_BASE_URL"]
    end
    
    envVars --> apiKey
    envVars --> org
    envVars --> baseUrl
```

Sources: [.github/workflows/test.yml:1-43]()

### Cross-Platform Testing Strategy

AgentVerse tests run on a matrix of operating systems to ensure compatibility across different environments:

| Operating System | GitHub Runner         |
|------------------|------------------------|
| macOS            | `macos-latest`        |
| Windows          | `windows-latest`      |
| Ubuntu           | `ubuntu-latest`       |

The workflow can be skipped by including `ci skip` in the commit message.

Sources: [.github/workflows/test.yml:12-17]()

## Test Execution Process

The CI pipeline executes tests in a specific sequence to validate AgentVerse's task-solving capabilities:

1. The environment is prepared with Python 3.9 and dependencies
2. AgentVerse is installed in development mode using `setup.py develop`
3. A benchmark test is run using the MGSM (MultiLingual Grade School Math) dataset
4. Results are evaluated with a specialized math evaluation script

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant PY as "Python Environment"
    participant AV as "AgentVerse"
    participant BM as "benchmark.py"
    participant EV as "evaluate_math.py"
    participant DS as "Test Datasets"

    GH->>PY: Set up Python 3.9
    GH->>PY: Install dependencies
    GH->>PY: Set OpenAI API credentials
    PY->>AV: Install AgentVerse (setup.py develop)
    PY->>BM: Execute benchmark
    BM->>DS: Load test_sample.jsonl
    BM->>AV: Run tasksolving/mgsm/gpt-3.5
    AV-->>BM: Return results
    BM->>GH: Save results.jsonl
    GH->>EV: Run evaluation script
    EV->>GH: Report test success/failure
```

Sources: [.github/workflows/test.yml:23-42](), [data/mgsm/test_sample.jsonl:1]()

## Test Datasets

AgentVerse uses several datasets for testing the system's capabilities:

### MGSM Test Sample

The MGSM (MultiLingual Grade School Math) dataset contains math problems used to evaluate the task-solving capabilities of the agents. The sample file contains structured problems with:
- Question text
- Expected numerical answer
- Fields for solution details

Example from test dataset:
```
{
  "question": "Sophia is thinking of taking a road trip...",
  "answer": null,
  "answer_number": 300,
  "equation_solution": null
}
```

Sources: [data/mgsm/test_sample.jsonl:1]()

### HumanEval Dataset

The HumanEval dataset is used for evaluating code generation capabilities, with each example containing:
- A programming prompt
- Test cases to verify the generated solution

```mermaid
classDiagram
    class DataLoader {
        +load()
    }
    
    class HumanevalLoader {
        +path: str
        +examples: list
        +load()
    }
    
    DataLoader <|-- HumanevalLoader
    
    class DataloaderRegistry {
        +register(name)
    }
    
    DataloaderRegistry --> HumanevalLoader : registers
```

Sources: [dataloader/humaneval.py:1-22]()

## Running Tests Locally

To run the same tests that are executed in the CI pipeline locally, you can use the command-line interfaces provided by AgentVerse:

### Task-Solving Tests

You can run task-solving benchmarks using the `benchmark.py` script:

```bash
python agentverse_command/benchmark.py --task tasksolving/mgsm/gpt-3.5 --dataset_path data/mgsm/test_sample.jsonl --output_path test_output
```

To evaluate the results:

```bash
python scripts/evaluate_math.py --path test_output/results.jsonl
```

Sources: [.github/workflows/test.yml:39-42](), [agentverse_command/main_tasksolving_cli.py:1-36]()

### Testing Simulations

For simulation-based tests, you can use the simulation CLI:

```bash
python agentverse_command/main_simulation_cli.py --task simulation/prisoner_dilemma --debug
```

Setting the `--debug` flag provides more verbose output for troubleshooting.

Sources: [agentverse_command/main_simulation_cli.py:1-28]()

## Testing Architecture and Code Structure

The testing framework integrates with AgentVerse's core architecture to validate different components:

```mermaid
flowchart TD
    subgraph "Testing Components"
        benchmark["agentverse_command/benchmark.py"]
        evaluateMath["scripts/evaluate_math.py"]
        ciWorkflow[".github/workflows/test.yml"]
    end
    
    subgraph "Data Components"
        dataLoader["dataloader/humaneval.py"]
        testData["data/mgsm/test_sample.jsonl"]
    end
    
    subgraph "Execution Components"
        taskSolving["TaskSolving.from_task()"]
        simulation["Simulation.from_task()"]
        taskCli["main_tasksolving_cli.py"]
        simCli["main_simulation_cli.py"]
    end
    
    benchmark --> taskSolving
    benchmark --> testData
    evaluateMath --> benchmark
    
    ciWorkflow --> benchmark
    ciWorkflow --> evaluateMath
    
    taskCli --> taskSolving
    simCli --> simulation
    
    dataLoader --> testData
```

Sources: [.github/workflows/test.yml:1-43](), [agentverse_command/main_tasksolving_cli.py:1-36](), [agentverse_command/main_simulation_cli.py:1-28](), [dataloader/humaneval.py:1-22]()

## Best Practices for Adding New Tests

When extending the AgentVerse test suite, consider the following best practices:

1. **Create specific test datasets** in the `data/` directory following the format of existing test samples
2. **Register new dataloaders** with the dataloader registry if needed
3. **Test on all supported platforms** by running tests locally on different operating systems before pushing
4. **Include both task-solving and simulation tests** to cover all components of the system

For benchmark tests, ensure your test cases:
- Have well-defined expected outputs
- Cover edge cases and typical usage patterns
- Are compatible with the evaluation scripts

## Conclusion

The AgentVerse testing and CI/CD infrastructure ensures the reliability and cross-platform compatibility of the multi-agent system. Through automated benchmark tests on GitHub Actions, the system validates core functionality across different operating systems and configurations.

For related information on debugging and troubleshooting, refer to the [Logging System](#6.1) documentation.

---

# Page: Using Local Language Models

# Using Local Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [agentverse/environments/tasksolving_env/rules/executor/tool_using.py](agentverse/environments/tasksolving_env/rules/executor/tool_using.py)
- [agentverse/llms/__init__.py](agentverse/llms/__init__.py)
- [agentverse/llms/base.py](agentverse/llms/base.py)
- [agentverse/llms/openai.py](agentverse/llms/openai.py)
- [agentverse/llms/utils/llm_server_utils.py](agentverse/llms/utils/llm_server_utils.py)
- [agentverse/llms/utils/token_counter.py](agentverse/llms/utils/token_counter.py)
- [agentverse/memory/chat_history.py](agentverse/memory/chat_history.py)
- [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml](agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml)
- [agentverse_command/main_simulation_gui.py](agentverse_command/main_simulation_gui.py)
- [dataloader/commongen.py](dataloader/commongen.py)
- [requirements.txt](requirements.txt)
- [scripts/evaluate_responsegen.py](scripts/evaluate_responsegen.py)
- [scripts/run_local_model_server.sh](scripts/run_local_model_server.sh)

</details>



This guide covers how to set up and use local language models (LLMs) with AgentVerse instead of relying on cloud-based APIs like OpenAI GPT models. Using local LLMs can provide benefits such as reduced costs, privacy, and the ability to work offline. For information about integrating with external tools, see [Tool Integration](#6.4).

## Overview

AgentVerse supports multiple ways to use local language models:

1. **FSChat Integration** - Run local models like LLaMA, Vicuna, etc. using the FastChat framework
2. **vLLM Integration** - Use vLLM for efficient serving of large language models

```mermaid
flowchart TD
    subgraph "AgentVerse Framework"
        Agent["Agent"] --> LLMClient["LLM Client"]
        LLMClient --> |"Local Model"| LocalLLMAdapter["LocalLLM Adapter"]
        LLMClient --> |"Cloud Model"| CloudLLMAdapter["OpenAI/Azure Adapter"]
    end
    
    LocalLLMAdapter --> |"API Call"| LocalServer["Local LLM Server"]
    CloudLLMAdapter --> |"API Call"| CloudAPI["OpenAI/Azure API"]
    
    subgraph "Local Infrastructure"
        LocalServer --> |"Inference"| ModelWeights["Model Weights (HuggingFace Format)"]
    end
```

Sources: [agentverse/llms/openai.py:147-152](), [agentverse/llms/__init__.py:1-37]()

## Local Model Setup Requirements

Before you can use local language models with AgentVerse, you'll need to:

1. Install additional dependencies
2. Set up a local model server
3. Configure your AgentVerse tasks to use the local model

### 1. Install Dependencies

AgentVerse requires additional packages to support local models:

```bash
pip install -r requirements_local.txt
```

This installs the necessary libraries for model loading, tokenization, and serving.

Sources: [README.md:255-258]()

## FSChat Integration

FSChat (based on FastChat) is a framework that allows you to run open-source models like LLaMA and Vicuna locally.

### 1. Launch the Local Model Server

AgentVerse provides a script to launch a local server with FastChat:

```bash
bash scripts/run_local_model_server.sh
```

By default, this script launches a server for the LLaMA-2-7b-chat model. You can modify the `MODEL_PATH` and `MODEL_NAME` variables in the script to use different models.

```mermaid
sequenceDiagram
    title "FSChat Server Setup & Communication Flow"
    participant U as "User"
    participant C as "Controller<br>(Port 20002)"
    participant W as "Model Worker<br>(Port 21002)"
    participant A as "API Server<br>(Port 5000)"
    participant Av as "AgentVerse<br>Application"
    
    U->>+C: Start Controller
    U->>+W: Start Worker with Model
    W->>C: Register with Controller
    U->>+A: Start API Server
    A->>C: Connect to Controller
    
    Note over Av,A: When AgentVerse makes a request
    
    Av->>A: API Call (OpenAI Compatible)
    A->>C: Ask for available model
    C->>A: Return worker information
    A->>W: Forward request
    W->>W: Run inference
    W->>A: Return response
    A->>Av: Return API response
```

Sources: [scripts/run_local_model_server.sh:1-14](), [README.md:372-383]()

### 2. Supported Local Models

AgentVerse currently supports the following models out of the box:

| Model Name | Hugging Face Path |
|------------|-------------------|
| llama-2-7b-chat-hf | meta-llama/Llama-2-7b-chat-hf |
| llama-2-13b-chat-hf | meta-llama/Llama-2-13b-chat-hf |
| llama-2-70b-chat-hf | meta-llama/Llama-2-70b-chat-hf |
| vicuna-7b-v1.5 | lmsys/vicuna-7b-v1.5 |
| vicuna-13b-v1.5 | lmsys/vicuna-13b-v1.5 |

To add support for additional models that are compatible with FastChat:

1. Add the new model name to `LOCAL_LLMS` list in `agentverse/llms/__init__.py`
2. Add the mapping from the model name to its HuggingFace identifier in `LOCAL_LLMS_MAPPING`

Sources: [agentverse/llms/__init__.py:4-37](), [README.md:384-386]()

### 3. Configure Your Tasks to Use Local Models

To use a local model in your AgentVerse tasks, modify the `llm` section in your task configuration file:

```yaml
llm:
  llm_type: local
  model: llama-2-7b-chat-hf
  temperature: 0
  max_tokens: 512
```

Set `llm_type` to `local` and `model` to one of the supported model names from the `LOCAL_LLMS` list.

Sources: [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml:99-102](), [README.md:388-394]()

## vLLM Integration

vLLM is an alternative serving system that optimizes GPU memory usage and throughput for large language models.

### 1. Set Up vLLM Server

Install and set up vLLM following the [official vLLM documentation](https://docs.vllm.ai/en/latest/getting_started/quickstart.html).

### 2. Configure Environment Variables

Set the following environment variables to connect to your vLLM server:

```bash
export VLLM_API_KEY="your_api_key_here"
export VLLM_API_BASE="http://your_vllm_url_here"
```

### 3. Configure Your Tasks

Modify your task configuration to use vLLM:

```yaml
llm:
  model_type: vllm
  model: llama-2-7b-chat-hf
  temperature: 0
  max_tokens: 512
```

Sources: [README.md:356-368]()

## Implementation Details

### Local Model Detection

AgentVerse automatically detects available local language models by checking the server running at `http://localhost:5000` on startup. It then adds these models to the `LOCAL_LLMS` list for easy use.

```mermaid
flowchart TB
    subgraph "LocalModelIntegration"
        A["Start AgentVerse"] --> B{"Check Local Models"}
        B -->|"Model Found"| C["Add Model to LOCAL_LLMS"]
        B -->|"No Model"| D["Use Cloud Models Only"]
        
        C --> E["Create Mapping to HF Model"]
        E --> F["Make Available for Agent Config"]
        
        subgraph "ModelHandling"
            G["OpenAIChat Class"] --> |"model in LOCAL_LLMS?"| H{"Local or Cloud?"}
            H -->|"Local"| I["Use LOCAL_LLMS_MAPPING"]
            H -->|"Cloud"| J["Use Default Client"]
            I --> K["Configure Local Client"]
        end
    end
```

Sources: [agentverse/llms/openai.py:81-94](), [agentverse/llms/utils/llm_server_utils.py:1-42]()

### Request Processing

When using local models, AgentVerse:

1. Detects if the requested model is in the `LOCAL_LLMS` list
2. Configures the client to use the local endpoint specified in `LOCAL_LLMS_MAPPING`
3. Uses the OpenAI-compatible API provided by FastChat or vLLM
4. Processes the response as it would with cloud-based models

For token counting, AgentVerse uses Hugging Face tokenizers instead of tiktoken when dealing with local models.

Sources: [agentverse/llms/openai.py:174-182](), [agentverse/llms/utils/token_counter.py:13-16]()

## Example Configuration

Here's a complete example configuration for a task using a local LLaMA model:

```yaml
agents:
  - agent_type: role_assigner
    name: role assigner
    max_retry: 1000
    prepend_prompt_template: *role_assigner_prepend_prompt
    append_prompt_template: *role_assigner_append_prompt
    memory:
      memory_type: chat_history
    llm:
      llm_type: local
      model: llama-2-7b-chat-hf
      temperature: 0
      max_tokens: 512
    output_parser:
      type: role_assigner
```

Sources: [agentverse/tasks/tasksolving/commongen/llama-2-7b-chat-hf/config.yaml:90-104]()

## Memory and Token Usage 

When using local models, AgentVerse needs to handle tokenization and memory management differently:

1. Token counting uses Hugging Face tokenizers instead of tiktoken
2. Local models have their own context windows that might differ from OpenAI models
3. The cost tracking for local models is set to 0.0, as they don't incur API costs

```mermaid
flowchart TD
    subgraph "Token Management System"
        TokenCounter["Token Counter"] --> |"Cloud Model?"| CloudTokenizer["Use tiktoken"]
        TokenCounter --> |"Local Model?"| LocalTokenizer["Use HF Tokenizer"]
        
        subgraph "Memory Management"
            Memory["ChatHistoryMemory"] --> TokenCounter
            Memory --> |"Trim History"| MaxContextWindow["Respect Model Context Window"]
        end
        
        subgraph "Cost Tracking"
            CostTracker["Get Spend Method"] --> |"Cloud Model?"| CloudCost["Calculate API Cost"]
            CostTracker --> |"Local Model?"| LocalCost["Return 0.0"]
        end
    end
```

Sources: [agentverse/llms/utils/token_counter.py:13-16](), [agentverse/memory/chat_history.py:130-148](), [agentverse/llms/openai.py:465-480]()

## Limitations and Considerations

When using local language models with AgentVerse, keep in mind:

1. **Performance**: Local models typically require substantial computational resources, especially for larger models
2. **Compatibility**: Not all features available with OpenAI models may work with local models
3. **Tokenization**: Token counting may not be exactly the same between local models and OpenAI models
4. **Context Window**: Different models have different context window limitations
5. **Response Format**: Local models may not follow the exact same output format as OpenAI models, which might affect output parsing

## Troubleshooting

If you encounter issues with local models:

1. Check that the local model server is running and accessible
2. Verify that the model name in your configuration matches exactly with the names in `LOCAL_LLMS`
3. Ensure you have sufficient GPU memory for your chosen model
4. Check the server logs for any error messages
5. Try using a smaller model if you're experiencing memory issues

---

# Page: Tool Integration

# Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/simulation_agent/prisoner_dilemma.py](agentverse/agents/simulation_agent/prisoner_dilemma.py)
- [agentverse/agents/simulation_agent/tool.py](agentverse/agents/simulation_agent/tool.py)
- [agentverse/environments/simulation_env/pokemon.py](agentverse/environments/simulation_env/pokemon.py)
- [agentverse/environments/simulation_env/rules/order/classroom.py](agentverse/environments/simulation_env/rules/order/classroom.py)
- [agentverse/environments/simulation_env/sde_team.py](agentverse/environments/simulation_env/sde_team.py)
- [agentverse/environments/simulation_env/sde_team_given_tests.py](agentverse/environments/simulation_env/sde_team_given_tests.py)
- [agentverse/memory/base.py](agentverse/memory/base.py)
- [agentverse/memory/summary.py](agentverse/memory/summary.py)
- [agentverse/output_parser/output_parser.py](agentverse/output_parser/output_parser.py)
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml](agentverse/tasks/simulation/math_problem_2players_tools/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml](agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml)

</details>



## Purpose and Scope

This document describes how external tools are integrated into the AgentVerse framework to extend agent capabilities. AgentVerse enables agents to interact with a variety of external services, APIs, and computational tools to enhance their reasoning and problem-solving abilities. This integration allows agents to search the web, solve mathematical problems, execute code, and perform other specialized functions beyond their inherent language model capabilities.

For information about LLM integration, see [LLM Integration](#2.6).

## Tool Integration Architecture

The tool integration system in AgentVerse is primarily built around the `ToolAgent` class, which extends the base agent functionality with the ability to call external tools and process their results.

```mermaid
graph TD
    subgraph "Tool Integration System"
        ToolAgent["ToolAgent"] -->|Uses| Tools["External Tools"]
        ToolAgent -->|Has| ToolMemory["Tool Memory"]
        ToolAgent -->|Uses| OutputParser["Output Parser"]
        
        LLM["Language Model"] -->|Generates response for| ToolAgent
        
        OutputParser -->|Parses response into| AgentAction["Tool Action"]
        OutputParser -->|Or parses response into| AgentFinish["Final Output"]
        
        AgentAction -->|Executed by| ToolAgent
        Tools -->|Returns| Observation["Tool Observation"]
        Observation -->|Stored in| ToolMemory
        ToolMemory -->|Informs next prompt of| ToolAgent
    end
```

**Tool Integration Workflow:**

```mermaid
sequenceDiagram
    participant TA as "ToolAgent"
    participant LM as "Language Model"
    participant OP as "Output Parser"
    participant TL as "External Tool"
    participant TM as "Tool Memory"
    
    TA->>LM: Send prompt with tool descriptions
    LM->>TA: Return response
    TA->>OP: Parse response
    
    alt Is Tool Action
        OP->>TA: Return AgentAction
        TA->>TL: Call tool with input
        TL->>TA: Return observation
        TA->>TM: Update with observation
        TA->>LM: Send updated prompt with observation
        note right of TA: Loop continues until final output
    else Is Final Output
        OP->>TA: Return AgentFinish
        TA->>TM: Update if needed
    end
```

Sources:
- [agentverse/agents/simulation_agent/tool.py:30-179]()
- [agentverse/output_parser/output_parser.py:32-62]()

## The ToolAgent Class

The `ToolAgent` class is the central component for tool integration, extending the base agent with tool capabilities:

```mermaid
classDiagram
    BaseAgent <|-- ToolAgent
    
    class BaseAgent {
        +name: str
        +role_description: str
        +llm: BaseLLM
        +memory: BaseMemory
        +step()
        +astep()
    }
    
    class ToolAgent {
        +tools: List[BaseTool]
        +tool_memory: BaseMemory
        +verbose: bool
        +step()
        +astep()
        -_call_tool()
        -_acall_tool()
        -_update_tool_memory()
        -_fill_prompt_template()
    }
```

### Key Components

1. **Tools List**: A collection of external tools the agent can utilize
2. **Tool Memory**: A specialized memory system to store and summarize tool execution results
3. **Tool Execution Methods**: Logic for calling tools and handling their responses

### Tool Execution Flow

The execution flow in `ToolAgent` follows these steps:

1. Generate a prompt including tool descriptions and previous observations
2. Get a response from the LLM
3. Parse the response to identify if it's a tool action or final output
4. If it's a tool action:
   - Call the appropriate tool with the provided input
   - Collect the observation from the tool
   - Add the observation to tool memory
   - Loop back to step 1 with updated observations
5. If it's a final output:
   - Update memory if needed
   - Return the final message

Sources:
- [agentverse/agents/simulation_agent/tool.py:30-116]()
- [agentverse/agents/simulation_agent/tool.py:116-132]()

## Tool Memory System

AgentVerse uses a specialized memory system for tools that stores and summarizes tool execution results:

```mermaid
graph TD
    ToolAgent["Tool Agent"] -->|Uses| ToolMemory["Tool Memory"]
    ToolMemory -->|May be| SummaryMemory["Summary Memory"]
    ToolMemory -->|May be| ChatHistoryMemory["Chat History Memory"]
    
    SummaryMemory -->|Has| LLM["Language Model"]
    SummaryMemory -->|Has| Buffer["Summary Buffer"]
    SummaryMemory -->|Uses| PromptTemplate["Summary Prompt Template"]
    
    ToolExecution["Tool Execution"] -->|Produces| RawObservation["Raw Observation"]
    RawObservation -->|Added to| ToolMemory
    
    SummaryMemory -->|Summarizes| RawObservation
    SummaryMemory -->|Updates| Buffer
```

The `SummaryMemory` is particularly useful for tool observations as it can:

1. Process potentially lengthy tool outputs into concise summaries
2. Maintain a running summary of all tool interactions
3. Use recursive summarization to continually refine the summary as new observations are added

Sources:
- [agentverse/memory/summary.py:15-87]()
- [agentverse/memory/base.py:9-24]()
- [agentverse/agents/simulation_agent/tool.py:134-142]()

## Tool Configuration

Tools are configured in YAML configuration files, which specify:

1. Tool names and URLs
2. Which agents have access to which tools
3. How tool observations should be handled

```mermaid
graph TD
    subgraph "YAML Configuration"
        ToolsDef["tools: definition"]
        AgentConfig["agent configuration"]
        
        ToolsDef -->|Defines| ToolName["tool_name"]
        ToolsDef -->|Defines| ToolURL["tool_url"]
        
        AgentConfig -->|Includes| AgentType["agent_type: tool"]
        AgentConfig -->|Includes| Tools["tools: reference"]
        AgentConfig -->|Includes| ToolMemConfig["tool_memory: configuration"]
        
        Tools -->|References| ToolsDef
        
        ToolMemConfig -->|Specifies| MemoryType["memory_type"]
        ToolMemConfig -->|Specifies| LLMConfig["llm configuration"]
        ToolMemConfig -->|Specifies| PromptTemplate["prompt_template"]
        ToolMemConfig -->|Specifies| Recursive["recursive: boolean"]
    end
```

### Example Configuration

```yaml
tools:
  - tool_name: "bing_search"
    tool_url: "http://127.0.0.1:8079/tools/bing_search/"

agents:
  - agent_type: tool
    name: "Student Oliver"
    tools: *tools
    tool_memory:
      memory_type: summary
      llm:
        llm_type: gpt-3.5-turbo
      prompt_template: *summary_prompt
      recursive: true
```

Sources:
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:124-128]()
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:166-190]()
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:69-71]()

## Output Parsing for Tools

The output parser is responsible for interpreting LLM responses and identifying tool actions. This component:

1. Recognizes when a response is a tool call vs. a final output
2. Extracts the tool name and input arguments
3. Creates the appropriate `AgentAction` or `AgentFinish` object

```mermaid
graph TD
    LLMResponse["LLM Response"] -->|Parsed by| OutputParser["Output Parser"]
    OutputParser -->|Extracts| ActionPattern["Action Pattern"]
    
    ActionPattern -->|May match| ToolAction["Tool Action Pattern"]
    ActionPattern -->|May match| FinalOutput["Final Output Pattern"]
    
    ToolAction -->|Creates| AgentAction["AgentAction"]
    FinalOutput -->|Creates| AgentFinish["AgentFinish"]
    
    AgentAction -->|Contains| ToolName["Tool Name"]
    AgentAction -->|Contains| ToolInput["Tool Input"]
    AgentAction -->|Contains| Log["Original Response"]
```

Sources:
- [agentverse/output_parser/output_parser.py:60-86]()
- [agentverse/output_parser/output_parser.py:87-106]()

## Available Tool Types

AgentVerse supports several types of tools that can be integrated with agents:

1. **Search Tools**:
   - Bing Search: Allows agents to search the web
   
2. **Mathematical Tools**:
   - WolframAlpha: Solves mathematical problems and provides factual information

3. **Code Tools**:
   - Code Interpreter: Executes code and returns the results
   - Unit Test Executor: Runs tests against provided code implementations

4. **Custom Tools**:
   - Any tool that conforms to the required interface can be integrated

Sources:
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:125-127]()
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:70-71]()
- [agentverse/environments/simulation_env/sde_team.py:61-69]()

## Examples of Tool Integration

### NLP Classroom with Search Tools

In this simulation, student agents have access to a Bing search tool to look up information during a lecture:

```mermaid
graph TD
    subgraph "NLP Classroom Simulation"
        Student["Student Agent"] -->|Uses| BingSearch["Bing Search Tool"]
        Student -->|Interacts with| Professor["Professor Agent"]
        
        BingSearch -->|Returns| SearchResults["Search Results"]
        SearchResults -->|Stored in| StudentMemory["Student Memory"]
        
        Student -->|May| RaiseHand["Raise Hand"]
        Professor -->|May| CallOn["Call On Student"]
        Student -->|May| AskQuestion["Ask Question based on Search"]
    end
```

The student prompt includes specific instructions for using tools:

```
- During class, you have access to the following tools:
${tools}

- You can respond as follows to use tool:
Thought: (your thought)
Action: (tool name)
Action Input: (input arguments for the tool)
```

Sources:
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:34-64]()
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:168-190]()

### Math Problem Solving with WolframAlpha

In this simulation, agents use WolframAlpha to solve mathematical problems:

```mermaid
graph TD
    subgraph "Math Problem Simulation"
        Player1["Alice"] -->|Presents problem to| Player2["Bob"]
        Player2 -->|Solves with| WolframAlpha["WolframAlpha Tool"]
        WolframAlpha -->|Returns| Solution["Solution"]
        Player2 -->|Presents new problem to| Player1
        Player1 -->|Solves with| WolframAlpha
    end
```

The prompt instructs agents on the format for using tools:

```
When you need to use a tool, output in the following format:
Action: (a tool name, it can be one of [${tool_names}])
Action Input: (input arguments for the tool)
```

Sources:
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:9-26]()
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:69-71]()
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml:89-119]()

### Software Development with Code Tools

In software development environments, agents can use code execution tools:

```mermaid
graph TD
    subgraph "SDE Team Environment"
        Developer["Developer Agent"] -->|Writes| Code["Code Implementation"]
        Developer -->|Uses| CodeInterpreter["Code Interpreter Tool"]
        
        CodeInterpreter -->|Executes| Code
        CodeInterpreter -->|Returns| ExecutionResults["Execution Results"]
        
        Developer -->|Uses| UnitTestExecutor["Unit Test Executor"]
        UnitTestExecutor -->|Tests| Code
        UnitTestExecutor -->|Returns| TestResults["Test Results"]
        
        ExecutionResults -->|Informs| CodeRevision["Code Revision"]
        TestResults -->|Informs| CodeRevision
    end
```

Sources:
- [agentverse/environments/simulation_env/sde_team.py:60-70]()
- [agentverse/environments/simulation_env/sde_team_given_tests.py:13-16]()

## Implementation Details

### Tool Call Method

The `_call_tool` method in `ToolAgent` handles the execution of tools:

```python
def _call_tool(self, response: NamedTuple) -> str:
    """Call a tool and return the output"""
    name_to_tool = {tool.name: tool for tool in self.tools}
    if response.tool not in name_to_tool:
        raise ToolNotExistError(response.tool)
    tool = name_to_tool[response.tool]
    observation = tool.run(response.tool_input, verbose=self.verbose)
    return observation
```

This method:
1. Creates a mapping from tool names to tool objects
2. Looks up the requested tool by name
3. Executes the tool with the provided input
4. Returns the observation (result)

Sources:
- [agentverse/agents/simulation_agent/tool.py:116-124]()
- [agentverse/agents/simulation_agent/tool.py:125-132]() (async version)

### Tool Prompt Template

The `_fill_prompt_template` method adds tool-specific information to the agent's prompt:

```python
def _fill_prompt_template(
    self, env_description: str = "", tool_observation: List[str] = []
) -> str:
    """Fill the placeholders in the prompt template"""
    tools = "\n".join([f"> {tool.name}: {tool.description}" for tool in self.tools])
    tools = tools.replace("{{", "{").replace("}}", "}")
    tool_names = ", ".join([tool.name for tool in self.tools])
    input_arguments = {
        "agent_name": self.name,
        "env_description": env_description,
        "role_description": self.role_description,
        "chat_history": self.memory.to_string(add_sender_prefix=True),
        "tools": tools,
        "tool_names": tool_names,
        "tool_observation": "\n".join(tool_observation),
    }
    return Template(self.prompt_template).safe_substitute(input_arguments)
```

This method:
1. Formats tool descriptions and names
2. Combines tool observations into a single string
3. Adds these to the prompt template along with other standard information

Sources:
- [agentverse/agents/simulation_agent/tool.py:144-171]()

## Conclusion

The tool integration system in AgentVerse provides a flexible framework for extending agent capabilities through external tools. By using the `ToolAgent` class and appropriate configuration, agents can be equipped with various tools for search, computation, code execution, and more. The tool memory system ensures that tool observations are properly stored and can inform future decisions, while the output parser correctly interprets tool actions from the LLM's responses.