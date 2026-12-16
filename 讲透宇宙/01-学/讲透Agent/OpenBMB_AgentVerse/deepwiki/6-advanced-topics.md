<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · page 6 Advanced Topics · fetched 2026-11-13 -->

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

