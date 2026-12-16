<!-- source: DeepWiki mcp.deepwiki.com · repo e2b-dev/open-computer-use · page 2 Sandbox Agent · fetched 2026-11-13 -->

# Sandbox Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/grounding.py](os_computer_use/grounding.py)
- [os_computer_use/sandbox_agent.py](os_computer_use/sandbox_agent.py)

</details>



The Sandbox Agent is the core component of the open-computer-use system responsible for interacting with the sandbox environment. It provides a structured interface for Large Language Models (LLMs) to control a Linux virtual machine by issuing commands, interacting with UI elements, and analyzing screen content. This page details the architecture, tools, and workflow of the SandboxAgent.

For information about the specific tools available to the agent, see [Agent Tools](#2.1). For details on how the agent makes decisions, see [Agent Workflow](#2.2).

## Overview

The SandboxAgent serves as the bridge between LLM-based decision making and the actual execution of actions within the sandbox environment. It orchestrates:

1. Screenshot capture and analysis
2. UI element location and interaction
3. Command execution
4. Action selection and planning
5. Memory management through message history

```mermaid
graph TD
    subgraph "SandboxAgent Components"
        SA["SandboxAgent"]
        MH["Message History"]
        TS["Tool System"]
        SS["Screenshot Function"]
    end
    
    subgraph "Models"
        VM["vision_model"]
        AM["action_model"] 
        GM["grounding_model"]
    end
    
    subgraph "Sandbox Environment"
        SB["E2B Sandbox"]
        UI["UI Elements"]
        Shell["Command Shell"]
    end
    
    SA --> MH
    SA --> TS
    SA --> SS
    
    SS --> SB
    
    SA --> VM
    SA --> AM
    SA --> GM
    
    VM --> |"Analyzes Screenshots"| SS
    AM --> |"Plans Actions"| TS
    GM --> |"Locates UI Elements"| UI
    
    TS --> |"Executes Actions"| SB
    SB --> |"Produces Output"| SS
```

Sources: [os_computer_use/sandbox_agent.py:23-216]()

## Core Architecture

The SandboxAgent's architecture consists of several key components that work together to enable interaction with the sandbox environment:

```mermaid
classDiagram
    class SandboxAgent {
        -messages: list
        -sandbox: Sandbox
        -latest_screenshot: str
        -image_counter: int
        -tmp_dir: str
        +__init__(sandbox, output_dir, save_logs)
        +call_function(name, arguments)
        +save_image(image, prefix)
        +screenshot()
        +run_command(command)
        +run_background_command(command)
        +send_key(name)
        +type_text(text)
        +click_element(query, click_command, action_name)
        +click(query)
        +double_click(query)
        +right_click(query)
        +append_screenshot()
        +run(instruction)
    }
```

The SandboxAgent maintains:
- A message history array that serves as the agent's memory
- References to the sandbox instance for executing actions
- A screenshot management system for visual understanding

Sources: [os_computer_use/sandbox_agent.py:23-36]()

## Tool System

The SandboxAgent provides a set of tools for interacting with the sandbox environment. These tools are defined using a decorator pattern and include detailed descriptions and parameter specifications.

### Available Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `click` | Click on a specified UI element | `query`: Item or UI element to click |
| `double_click` | Double click on a specified UI element | `query`: Item or UI element to double click |
| `right_click` | Right click on a specified UI element | `query`: Item or UI element to right click |
| `type_text` | Type specified text | `text`: Text to type |
| `run_command` | Run a shell command synchronously | `command`: Shell command to run |
| `run_background_command` | Run a shell command asynchronously | `command`: Shell command to run |
| `send_key` | Send keyboard keys | `name`: Key or combination (e.g., 'Return', 'Ctrl-C') |
| `stop` | Indicate task completion | None |

```mermaid
graph LR
    subgraph "Tool System"
        TS["tool decorator"]
        TDB["Tools Dictionary"]
    end
    
    subgraph "UI Interaction Tools"
        CL["click()"]
        DC["double_click()"]
        RC["right_click()"]
        TT["type_text()"]
        SK["send_key()"]
    end
    
    subgraph "Command Tools"
        RC2["run_command()"]
        RBC["run_background_command()"]
    end
    
    subgraph "Control Tools"
        STP["stop()"]
    end
    
    TS --> |"Registers"| TDB
    TDB --> CL
    TDB --> DC
    TDB --> RC
    TDB --> TT
    TDB --> SK
    TDB --> RC2
    TDB --> RBC
    TDB --> STP
    
    CL --> |"Uses"| CE["click_element()"]
    DC --> |"Uses"| CE
    RC --> |"Uses"| CE
    
    CE --> |"Uses"| GM["grounding_model"]
```

Sources: [os_computer_use/sandbox_agent.py:15-20](), [os_computer_use/sandbox_agent.py:80-150]()

## Agent Workflow

The SandboxAgent follows a structured workflow when executing instructions:

```mermaid
sequenceDiagram
    participant U as User
    participant SA as SandboxAgent
    participant VM as vision_model
    participant AM as action_model
    participant GM as grounding_model
    participant SB as Sandbox
    
    U->>SA: run(instruction)
    SA->>SA: Add instruction to messages
    
    loop Until completion
        SA->>SB: Set timeout(60)
        SA->>SB: screenshot()
        SA->>VM: Analyze screenshot
        SA->>SA: Add analysis to messages
        SA->>AM: Determine next action
        
        alt Tool requires UI interaction
            SA->>GM: Locate UI element
            SA->>SA: Save element location image
            SA->>SB: Execute interaction
        else Command execution
            SA->>SB: Execute command
        else Task complete
            SA->>SA: Stop loop
        end
        
        SA->>SA: Add result to messages
    end
```

The workflow consists of:

1. Adding the user instruction to the message history
2. Taking a screenshot of the current state
3. Analyzing the screenshot using the vision model
4. Determining the next action using the action model
5. Executing the action (which may involve the grounding model for UI interaction)
6. Adding the result to the message history
7. Repeating until the task is complete (when the "stop" tool is called)

Sources: [os_computer_use/sandbox_agent.py:171-215]()

## Model Integration

The SandboxAgent integrates with three specialized models:

1. **Vision Model**: Analyzes screenshots to understand the current state of the screen and determine progress toward the objective.

2. **Action Model**: Determines what actions to take next based on the current state and objective. It produces tool calls that the agent executes.

3. **Grounding Model**: Locates UI elements on the screen for click operations, providing precise coordinates for mouse interactions.

```mermaid
graph TD
    subgraph "SandboxAgent"
        AP["append_screenshot()"]
        RUN["run()"]
        CE["click_element()"]
    end
    
    subgraph "Models"
        VM["vision_model"]
        AM["action_model"]
        GM["grounding_model"]
    end
    
    subgraph "Image Processing"
        DBD["draw_big_dot()"]
    end
    
    AP --> |"Calls"| VM
    VM --> |"Returns analysis"| AP
    
    RUN --> |"Calls"| AM
    AM --> |"Returns tool calls"| RUN
    
    CE --> |"Calls"| GM
    GM --> |"Returns coordinates"| CE
    
    CE --> |"Uses"| DBD
    DBD --> |"Highlights element"| CE
```

Sources: [os_computer_use/sandbox_agent.py:152-169](), [os_computer_use/sandbox_agent.py:171-215](), [os_computer_use/sandbox_agent.py:118-129](), [os_computer_use/grounding.py:5-10]()

## Key Methods

### Screenshot Management

The SandboxAgent maintains a system for capturing, storing, and processing screenshots:

```python
def screenshot(self):
    file = self.sandbox.screenshot()
    filename = self.save_image(file, "screenshot")
    logger.log(f"screenshot {filename}", "gray")
    self.latest_screenshot = filename
    with open(filename, "rb") as image_file:
        return image_file.read()
```

This method:
1. Captures a screenshot from the sandbox
2. Saves it to a temporary file
3. Updates the latest_screenshot reference
4. Returns the raw image data

Sources: [os_computer_use/sandbox_agent.py:72-78]()

### UI Interaction

When interacting with UI elements, the SandboxAgent uses a common pattern:

```python
def click_element(self, query, click_command, action_name="click"):
    """Base method for all click operations"""
    self.screenshot()
    position = grounding_model.call(query, self.latest_screenshot)
    dot_image = draw_big_dot(Image.open(self.latest_screenshot), position)
    filepath = self.save_image(dot_image, "location")
    logger.log(f"{action_name} {filepath})", "gray")

    x, y = position
    self.sandbox.move_mouse(x, y)
    click_command()
    return f"The mouse has {action_name}ed."
```

This method:
1. Takes a screenshot
2. Uses the grounding model to locate the UI element based on a text query
3. Creates a visual marker showing where the click will occur
4. Moves the mouse to the specified coordinates
5. Executes the appropriate click command (left click, right click, double click)

Sources: [os_computer_use/sandbox_agent.py:118-129]()

### Execution Loop

The main execution loop in the `run` method orchestrates the entire agent workflow:

```python
def run(self, instruction):
    self.messages.append(Message(f"OBJECTIVE: {instruction}"))
    logger.log(f"USER: {instruction}", print=False)

    should_continue = True
    while should_continue:
        # Stop the sandbox from timing out
        self.sandbox.set_timeout(60)

        content, tool_calls = action_model.call([...])

        if content:
            self.messages.append(Message(logger.log(f"THOUGHT: {content}", "blue")))

        should_continue = False
        for tool_call in tool_calls:
            name, parameters = tool_call.get("name"), tool_call.get("parameters")
            should_continue = name != "stop"
            if not should_continue:
                break
            # Print the tool-call in an easily readable format
            logger.log(f"ACTION: {name} {str(parameters)}", "red")
            # Write the tool-call to the message history
            self.messages.append(Message(json.dumps(tool_call)))
            result = self.call_function(name, parameters)

            self.messages.append(
                Message(logger.log(f"OBSERVATION: {result}", "yellow"))
            )
```

This loop:
1. Adds the user instruction to the message history
2. Continuously determines and executes actions until the task is complete
3. Updates the message history with actions and observations
4. Handles tool calls from the action model

Sources: [os_computer_use/sandbox_agent.py:171-215]()

## Integration with the System

The SandboxAgent is initialized by `main.py` with a sandbox instance and is the primary interface for executing user instructions within the sandbox environment.

```mermaid
graph TD
    subgraph "Main System"
        MP["main.py"]
        CFG["config.py"]
    end
    
    subgraph "SandboxAgent"
        SA["SandboxAgent"]
        TOOLS["Tool System"]
    end
    
    subgraph "Models"
        VM["vision_model"]
        AM["action_model"]
        GM["grounding_model"]
    end
    
    subgraph "Sandbox"
        SB["E2B Sandbox"]
        SCR["Screenshot"]
        CMD["Commands"]
        MOUSE["Mouse Actions"]
        KBD["Keyboard Actions"]
    end
    
    MP --> |"Initializes"| SA
    MP --> |"Initializes"| SB
    SA --> |"References"| SB
    
    CFG --> |"Configures"| VM
    CFG --> |"Configures"| AM
    CFG --> |"Configures"| GM
    
    SA --> |"Uses"| VM
    SA --> |"Uses"| AM
    SA --> |"Uses"| GM
    
    TOOLS --> |"Executes"| SCR
    TOOLS --> |"Executes"| CMD
    TOOLS --> |"Executes"| MOUSE
    TOOLS --> |"Executes"| KBD
    
    SA --> |"Contains"| TOOLS
```

Sources: [os_computer_use/sandbox_agent.py:25-41]()

## Summary

The SandboxAgent is the central orchestrator that enables LLMs to interact with a Linux sandbox environment. It provides a structured interface for:

1. Visual perception of the screen through screenshots
2. UI element interaction through the grounding model
3. Command execution in the terminal
4. Decision making using vision and action models
5. Task execution through a tool-based architecture

The agent follows a consistent workflow of analyzing the current state, determining actions, executing them, and observing the results until the task is complete.

---

