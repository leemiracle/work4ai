<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ProactiveAgent · page 6 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/agentmodule.py](agent/agentmodule.py)
- [agent/main.py](agent/main.py)
- [dataset/agent_data/README.md](dataset/agent_data/README.md)

</details>



This development guide provides resources for developers looking to extend or modify the ProactiveAgent system. It covers the system architecture, development environment setup, and guides for extending the system with new tools and components. For information about installing and configuring the system for use, see [Getting Started](#2). For evaluation and training details, see [Training and Evaluation](#4).

## System Architecture for Developers

The ProactiveAgent system is structured around several core components that work together to monitor user activity, make proactive suggestions, and execute actions. Understanding these components and their interactions is essential for extending the system.

### Core Components and Code Organization

```mermaid
classDiagram
    class AgentCore {
        +CodeLinker cl
        +str model_name
        +List[Dict] contexts
        +add_new_event(event)
        +update_response(response)
        +update_feedback(feedback)
        +reflect(operations, screen_shot, remain_content)
        +generate_response(prompt)
        +summary_context()
    }
    
    class ActionListener {
        +ActivityWatchClient aw_client
        +List[str] chrome_apps
        +List[Dict] raw_events
        +List[Dict] event_data
        +List[Dict] file_watch_events
        +str text_content
        +start()
        +reset_data()
        +send_data()
        +push_event(event)
        +on_press(key)
        +on_release(key)
        +on_click(x, y, button, pressed)
        +on_move(x, y)
        +on_scroll(x, y, scrollx, scrolly)
    }
    
    class Trigger {
        <<Abstract>>
        +receive(*args, **kwargs)
        +send()
    }
    
    class Executor {
        +str model
        +str api_key
        +str base_url
        +receive(response, exec_args)
        +send()
    }
    
    class ToolRegister {
        +register_tools()
        +__getitem__(name)
    }
    
    class FastAPI {
        +endpoint("/")
        +endpoint("/search")
        +endpoint("/chat")
        +endpoint("/read")
        +endpoint("/rename_file")
    }
    
    Trigger <|-- Executor
    AgentCore --> CodeLinker : uses
    Executor --> FastAPI : calls tool APIs
    ActionListener --> AgentCore : sends events
    ToolRegister --> FastAPI : registers tools
```

Sources: [agent/agentmodule.py:63-171](). [agent/agentmodule.py:218-236](). [agent/agentmodule.py:755-927](). [agent/main.py:11-14]().

### Data Flow in the Development Context

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant AL as "ActionListener"
    participant AC as "AgentCore"
    participant CL as "CodeLinker"
    participant RM as "RewardModel"
    participant EX as "Executor"
    participant TS as "ToolServer"
    
    Dev->>AL: Extends/Modifies monitoring
    AL->>AC: send_data()
    AC->>CL: exec(model, messages)
    AC->>RM: Evaluate proposed action
    AC->>EX: Pass response
    EX->>TS: HTTP request to tool endpoint
    TS-->>EX: Tool execution result
    EX-->>Dev: Toast notification display
    
    Note over Dev,TS: Development primarily focuses on:<br/>1. Extending ActionListener for new events<br/>2. Adding new Tools to ToolServer<br/>3. Modifying Agent behavior via AgentCore
```

Sources: [agent/agentmodule.py:243-500](). [agent/agentmodule.py:96-156](). [agent/agentmodule.py:770-927](). [agent/main.py:54-129]().

## Development Environment Setup

### Prerequisites

To develop for the ProactiveAgent system, you need:

1. Python 3.8 or higher
2. ActivityWatch client installed
3. Required Python packages

### Configuration Setup

1. Create a `private.toml` configuration file by copying `example_config.toml`
2. Configure API keys and model settings in this file

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create private.toml from example_config.toml"]
    B --> C["Install dependencies"]
    C --> D["Start Tool Server (agent/main.py)"]
    D --> E["Start Agent"]
    
    subgraph "Development Workflow"
        F["Modify Code"] --> G["Test Changes"]
        G --> F
        G --> H["Commit Changes"]
    end
```

Sources: [agent/agentmodule.py:26-43](). [.gitignore:16-17]().

## Extending the System

### Adding New Tools

The ProactiveAgent system uses a tool registration system that allows developers to easily add new tools. The tools are exposed as FastAPI endpoints.

#### Tool Registration Process

1. Create a new tool function in the `register/tools/` directory
2. Register the tool in the `ToolRegister` class
3. Expose the tool as an endpoint in `agent/main.py`

```mermaid
flowchart LR
    A["Create Tool Function"] --> B["Register in ToolRegister"]
    B --> C["Add Endpoint in main.py"]
    C --> D["Update Agent Prompt to Use Tool"]
    
    subgraph "Tool Function Structure"
        E["Define Parameters"] --> F["Implement Logic"]
        F --> G["Return Result Dictionary"]
    end
```

Sources: [agent/main.py:12-13](). [agent/main.py:54-129]().

#### Example Tool Implementation

Here's the structure of a tool endpoint in the FastAPI server:

```
@app.get('/tool_name')
async def tool_name(param1: str, param2: Optional[str] = "default") -> Dict[str,str]:
    """
    Tool documentation with clear description of function and parameters.
    
    Args:
        param1 (str): Description of first parameter
        param2 (str, optional): Description of optional parameter. Defaults to "default".
        
    Returns:
        Dict[str,str]: Status and result information
    """
    try:
        result = toolreg["tool_name"](param1, param2)
        return {'status': 'success', 'result': result}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
```

Sources: [agent/main.py:54-129]().

### Extending the Action Listener

To monitor new types of user activity, you can extend the ActionListener class:

1. Add new event handlers to the ActionListener class
2. Process and filter the events appropriately
3. Add the events to the event_data list using push_event()

#### Event Structure

Events should follow this structure:

```
{
    "from": "source_name",
    "type": "event_type",
    "time": timestamp,
    "data": {
        "key1": value1,
        "key2": value2
    }
}
```

Sources: [agent/agentmodule.py:243-754]().

## Testing and Debugging

### Testing Tools

1. Start the tool server: `python agent/main.py`
2. Test tools directly using HTTP requests to the server endpoints
3. Check the server logs for error messages

### Debugging the Agent

1. Use the logging module to add debug messages
2. Check for debug information in the console output
3. Inspect the event data and agent responses

## Platform-Specific Development

### Windows Development

The ProactiveAgent supports Windows through:
- Windows Toast notifications for user interaction
- Application registration for proper notification handling

Sources: [agent/agentmodule.py:50-55](). [agent/main.py:22-34]().

### macOS Development

For macOS, the system uses:
- Mac notifications client for user interaction
- Different event handling mechanisms

Sources: [agent/agentmodule.py:56-57](). [agent/agentmodule.py:862-927]().

## Development Best Practices

1. **Follow the existing code structure**: Maintain consistency with the existing codebase
2. **Document your code**: Write clear docstrings for all functions and classes
3. **Use typing annotations**: Maintain type hints for better code readability
4. **Handle exceptions properly**: Ensure tools and components gracefully handle errors
5. **Test cross-platform compatibility**: Test changes on both Windows and macOS if possible

## Implementing Custom Agent Behavior

To modify how the agent responds to user activity:

1. Adjust the `reflect` method in `AgentCore` to change decision-making logic
2. Modify the system prompt in `prompt.py` to adjust agent instructions
3. Implement custom filtering in `ActionListener` to change when the agent activates

```mermaid
flowchart TD
    A["User Activity"] --> B["ActionListener.send_data()"]
    B --> C["AgentCore.add_new_event()"]
    C --> D["AgentCore.reflect()"]
    D --> E["Execute Decision"]
    
    subgraph "Customization Points"
        F["1. Activity Filtering in ActionListener"] 
        G["2. Agent Logic in AgentCore.reflect()"]
        H["3. System Prompt in prompt.py"]
        I["4. Tool Implementation"]
    end
```

Sources: [agent/agentmodule.py:96-156](). [agent/agentmodule.py:500-510]().

## Data Collection and Handling

When extending the system to collect new types of user data:

1. Ensure user privacy is respected
2. Follow data minimization principles
3. Implement proper data storage and cleanup

Sources: [agent/agentmodule.py:318-321](). [.gitignore:1-26]().

---

