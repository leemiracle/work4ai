<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 4 Agent-Computer Interface (ACI) · fetched 2026-11-13 -->

# Agent-Computer Interface (ACI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s3/agents/grounding.py](gui_agents/s3/agents/grounding.py)

</details>



The Agent-Computer Interface (ACI) system provides a unified abstraction layer that bridges high-level agent intentions with low-level operating system interactions. The ACI translates natural language descriptions of UI elements (e.g., "the blue submit button in the top-right corner") into precise screen coordinates and executable PyAutoGUI commands, enabling autonomous GUI automation without hardcoded coordinates.

The ACI is a critical component across all Agent-S versions (S1, S2, S2.5, S3), with the primary implementation being `OSWorldACI` for desktop environments. In Agent-S3, the ACI layer also integrates with `CodeAgent` for programmatic execution of Python and Bash code as an alternative to GUI interaction for certain tasks.

## Purpose and Architecture

The ACI system decouples agent planning from low-level execution details, providing:

- **Visual Grounding**: Converts natural language element descriptions to (x, y) coordinates using vision-language models.
- **Text Grounding**: Locates text spans using OCR and text matching for precise text selection.
- **Action Primitives**: Provides a library of decorated `@agent_action` methods (click, type, scroll, etc.).
- **Code Generation**: Translates high-level actions into executable PyAutoGUI commands.
- **Platform Abstraction**: Handles OS-specific differences (macOS, Linux, Windows) transparently.

**ACI System Architecture Diagram**

```mermaid
graph TB
    subgraph "Agent Versions"
        AgentS3["AgentS3<br/>gui_agents.s3.agents.agent_s"]
        AgentS2["AgentS2<br/>gui_agents.s2.agents.agent_s"]
        Worker_S3["Worker<br/>gui_agents.s3.agents.worker"]
        Worker_S2["Worker<br/>gui_agents.s2.agents.worker"]
    end
    
    subgraph "ACI Implementation"
        OSWorldACI_S3["OSWorldACI<br/>gui_agents.s3.agents.grounding"]
        OSWorldACI_S2["OSWorldACI<br/>gui_agents.s2.agents.grounding"]
        ACI_Base["ACI<br/>base class with notes"]
    end
    
    subgraph "Grounding Mechanisms"
        GroundingModel["LMMAgent<br/>grounding_model<br/>UI-TARS-1.5-7B"]
        TextSpanAgent["LMMAgent<br/>text_span_agent<br/>OCR + LLM matching"]
        OCR["pytesseract<br/>get_ocr_elements()"]
    end
    
    subgraph "Optional Components (S3)"
        CodeAgent["CodeAgent<br/>gui_agents.s3.agents.code_agent"]
        LocalEnv["LocalEnv<br/>gui_agents.s3.utils.local_env"]
    end
    
    subgraph "Execution Layer"
        PyAutoGUI_Cmds["PyAutoGUI Commands<br/>click(), type(), scroll()"]
        PlatformCode["Platform-Specific Code<br/>wmctrl, AppleScript, Win32"]
    end
    
    AgentS3 --> Worker_S3
    AgentS2 --> Worker_S2
    Worker_S3 --> OSWorldACI_S3
    Worker_S2 --> OSWorldACI_S2
    
    OSWorldACI_S3 --> GroundingModel
    OSWorldACI_S3 --> TextSpanAgent
    OSWorldACI_S2 --> GroundingModel
    OSWorldACI_S2 --> TextSpanAgent
    
    TextSpanAgent --> OCR
    
    OSWorldACI_S3 -.->|optional| CodeAgent
    CodeAgent -.-> LocalEnv
    
    OSWorldACI_S3 --> PyAutoGUI_Cmds
    OSWorldACI_S2 --> PyAutoGUI_Cmds
    PyAutoGUI_Cmds --> PlatformCode
    
    ACI_Base -.->|inherits| OSWorldACI_S3
    ACI_Base -.->|inherits| OSWorldACI_S2
```

**Sources:** [gui_agents/s2/agents/grounding.py:19-22](), [gui_agents/s2/agents/grounding.py:159-192](), [gui_agents/s3/agents/grounding.py:19-22](), [gui_agents/s3/agents/grounding.py:180-225]()

## Core ACI Components

### Base ACI Class

The `ACI` base class provides minimal state management for storing interaction notes:

```python
class ACI:
    def __init__(self):
        self.notes: List[str] = []  # Text buffer for save_to_knowledge()
```

**Sources:** [gui_agents/s2/agents/grounding.py:19-22](), [gui_agents/s3/agents/grounding.py:19-22]()

### OSWorldACI Class Structure

**OSWorldACI Class Diagram**

```mermaid
classDiagram
    class ACI {
        +List~str~ notes
    }
    
    class OSWorldACI {
        +str platform
        +int width
        +int height
        +List~str~ notes
        +Optional~List~int~~ coords1
        +Optional~List~int~~ coords2
        +Dict engine_params_for_grounding
        +LMMAgent grounding_model
        +LMMAgent text_span_agent
        +Optional~LocalEnv~ env
        +__init__(platform, engine_params_for_generation, engine_params_for_grounding, width, height, env)
        +generate_coords(ref_expr, obs) List~int~
        +get_ocr_elements(b64_image_data) Tuple
        +generate_text_coords(phrase, obs, alignment) List~int~
        +assign_coordinates(plan, obs) void
        +resize_coordinates(coordinates) List~int~
        +click(element_description, num_clicks, button_type, hold_keys) str
        +type(element_description, text, overwrite, enter) str
        +scroll(element_description, clicks, shift) str
        +drag_and_drop(starting_description, ending_description, hold_keys) str
        +highlight_text_span(starting_phrase, ending_phrase) str
        +switch_applications(app_code) str
        +open(app_or_filename) str
        +hotkey(keys) str
        +hold_and_press(hold_keys, press_keys) str
        +set_cell_values(cell_values, app_name, sheet_name) str
        +save_to_knowledge(text) str
        +wait(time) str
        +done(return_value) str
        +fail() str
    }
    
    ACI <|-- OSWorldACI
```

The `OSWorldACI.__init__()` method in [gui_agents/s3/agents/grounding.py:181-225]() initializes the necessary components for visual and text grounding. For details on the initialization and coordinate generation, see [OSWorldACI Implementation](#4.1).

**Sources:** [gui_agents/s3/agents/grounding.py:180-225](), [gui_agents/s2/agents/grounding.py:159-192]()

## Visual and Text Grounding

The ACI employs two complementary grounding mechanisms to translate natural language into screen coordinates.

### Visual Grounding with Vision-Language Models

The `generate_coords()` method uses vision-language models (typically UI-TARS) to locate UI elements. It sends the screenshot and a natural language query to the `grounding_model` and parses the response for coordinates [gui_agents/s3/agents/grounding.py:228-245]().

### Text Grounding with OCR

The `generate_text_coords()` method uses OCR (via `pytesseract`) and a `text_span_agent` to locate specific text on the screen. This is particularly useful for tasks requiring precise text selection or clicking specific labels [gui_agents/s3/agents/grounding.py:284-325]().

For details on these processes, see [Visual and Text Grounding](#4.2).

**Sources:** [gui_agents/s3/agents/grounding.py:228-245](), [gui_agents/s3/agents/grounding.py:284-325](), [gui_agents/s3/agents/grounding.py:247-281]()

## Agent Action Primitives

The ACI provides a library of `@agent_action` decorated methods. These methods do not execute the actions directly; instead, they generate Python code (primarily using `pyautogui`) that is later executed in the target environment.

### Core Interaction Actions

| Action | Method | Description |
|--------|--------|-------------|
| **click** | `click()` | Performs mouse clicks on elements [gui_agents/s3/agents/grounding.py:404-428]() |
| **type** | `type()` | Enters text into input fields [gui_agents/s3/agents/grounding.py:452-499]() |
| **scroll** | `scroll()` | Scrolls the view at a specific location [gui_agents/s3/agents/grounding.py:571-584]() |
| **drag_and_drop**| `drag_and_drop()`| Drags from one element to another [gui_agents/s3/agents/grounding.py:511-535]() |

For a complete list and documentation of all primitives, see [Agent Action Primitives](#4.3).

**Sources:** [gui_agents/s3/agents/grounding.py:404-634](), [gui_agents/s2/agents/grounding.py:370-600]()

## Coordinate Systems and PyAutoGUI Execution

The ACI manages the transformation between different coordinate spaces. Grounding models often operate on a normalized space (e.g., 1000x1000), while the actual execution happens in screen space (e.g., 1920x1080).

### Coordinate Scaling

The `resize_coordinates()` method performs this mapping based on the `engine_params_for_grounding` configuration [gui_agents/s3/agents/grounding.py:359-375]().

**Coordinate Scaling Pipeline**

```mermaid
graph LR
    subgraph "Input Spaces"
        GROUNDING["Grounding Model Output<br/>grounding_width x grounding_height<br/>e.g., 1000x1000"]
        OCR["OCR Element Coords<br/>Image pixel coordinates"]
    end
    
    subgraph "Transformation"
        RESIZE["resize_coordinates()"]
    end
    
    subgraph "Output Space"
        SCREEN["Screen Coordinates<br/>self.width x self.height<br/>e.g., 1920x1080"]
    end
    
    GROUNDING --> RESIZE
    OCR --> RESIZE
    RESIZE --> SCREEN
```

### Execution Flow

The generated code strings are returned to the agent's main loop and executed via `exec()` or passed to a `LocalEnv` for local execution. For details on scaling and execution, see [Coordinate Systems and PyAutoGUI Execution](#4.4).

**Sources:** [gui_agents/s3/agents/grounding.py:359-375](), [gui_agents/s3/agents/grounding.py:329-357](), [gui_agents/s2/cli_app.py:209-217]()

## Platform-Specific Actions

The ACI handles OS-specific logic for actions like switching or opening applications.

| Platform | Strategy | Implementation |
|----------|----------|----------------|
| **Linux** | `wmctrl` | Uses `UBUNTU_APP_SETUP` template [gui_agents/s3/agents/grounding.py:30-48]() |
| **macOS** | Spotlight | `command` + `space` hotkey [gui_agents/s3/agents/grounding.py:431-442]() |
| **Windows**| Start Menu| `win` + `d` hotkey [gui_agents/s3/agents/grounding.py:431-442]() |

### LibreOffice UNO Integration

The `set_cell_values()` method uses a specialized `SET_CELL_VALUES_CMD` template [gui_agents/s3/agents/grounding.py:51-176]() to interact with LibreOffice Calc via the UNO bridge [gui_agents/s3/agents/grounding.py:556-568]().

**Sources:** [gui_agents/s3/agents/grounding.py:30-48](), [gui_agents/s3/agents/grounding.py:51-176](), [gui_agents/s3/agents/grounding.py:431-442](), [gui_agents/s3/agents/grounding.py:556-568]()

---

