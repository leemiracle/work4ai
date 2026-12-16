<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page LowCodeLLM Web Interface · fetched 2026-11-19 -->

# LowCodeLLM Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/src/index.html](LowCodeLLM/src/index.html)
- [assets/low-code-demovideo.mp4](assets/low-code-demovideo.mp4)
- [assets/low-code-llm.png](assets/low-code-llm.png)
- [assets/low-code-operation.png](assets/low-code-operation.png)

</details>



## Overview

The LowCodeLLM Web Interface provides a graphical user interface for designing, visualizing, and executing AI-powered workflows without requiring extensive programming knowledge. This document describes the interface components, their functionality, and how users can interact with the system through the web UI.

For information about the overall LowCodeLLM system architecture, see [LowCodeLLM Architecture](#1.2.1). For details about the backend API that powers this interface, see [LowCodeLLM API Server](#1.2.2).

Sources: [LowCodeLLM/src/index.html:1-691]()

## Interface Layout

The LowCodeLLM Web Interface is divided into two main sections:

1. **Left Panel**: Contains the task input field and workflow visualization area
2. **Right Panel**: Houses the dialogue interface for interacting with the workflow

The layout is designed to facilitate a human-in-the-loop approach where users can define tasks, visualize and modify the resulting workflows, and then execute them through natural language conversation.

### Interface Structure Diagram

```mermaid
graph TD
    subgraph "LowCodeLLM Web Interface"
        subgraph "Left Panel"
            TaskInput["Task Input Field"]
            WorkflowVisualizer["Workflow Visualizer (G6)"]
            RegenerateButton["Regenerate Button"]
        end
        
        subgraph "Right Panel"
            DialogueHistory["Dialogue History"]
            MessageInput["Message Input"]
            SendButton["Send Button"]
        end
    end
    
    TaskInput --> |"promptConfirm()"|WorkflowVisualizer
    RegenerateButton --> |"promptConfirm()"|WorkflowVisualizer
    MessageInput --> |"diaConfirm()"|DialogueHistory
    SendButton --> |"diaConfirm()"|DialogueHistory
```

Sources: [LowCodeLLM/src/index.html:93-117]()

## Workflow Visualization

The workflow visualization area uses the G6 graph visualization library to display and allow manipulation of workflow steps. Each node in the graph represents a step in the workflow with its description, and edges represent the flow between steps.

### Workflow Visualization Components

```mermaid
graph TD
    subgraph "Workflow Visualizer Components"
        G6Graph["G6 Graph Canvas"]
        ContextMenu["Context Menu Options"]
        EdgeMenu["Edge Menu Options"]
    end
    
    subgraph "Context Menu Actions"
        AddNode["Add Node"]
        DeleteNode["Delete Node"]
        EditNode["Edit Node"]
        MoveForward["Move Forward"]
        ExtendNode["Extend Node"]
        AddCondition["Add Condition"]
    end
    
    subgraph "Edge Menu Actions"
        DeleteEdge["Delete Edge"]
        EditEdge["Edit Edge"]
    end
    
    G6Graph --> ContextMenu
    G6Graph --> EdgeMenu
    ContextMenu --> AddNode
    ContextMenu --> DeleteNode
    ContextMenu --> EditNode
    ContextMenu --> MoveForward
    ContextMenu --> ExtendNode
    ContextMenu --> AddCondition
    EdgeMenu --> DeleteEdge
    EdgeMenu --> EditEdge
```

Sources: [LowCodeLLM/src/index.html:261-520]()

## Interaction Flow

The LowCodeLLM Web Interface enables a specific workflow for users to follow. This section outlines the typical user journey and data flow through the interface.

### User Interaction Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant WebInterface as "Web Interface"
    participant APIServer as "API Server"
    participant LowCodeLLM as "LowCodeLLM System"
    
    User->>WebInterface: Enter task prompt
    WebInterface->>APIServer: POST /api/get_workflow
    Note over WebInterface,APIServer: task_prompt as JSON
    APIServer->>LowCodeLLM: Process task
    LowCodeLLM-->>APIServer: Return workflow
    APIServer-->>WebInterface: Return JSON workflow
    WebInterface-->>User: Display workflow graph
    
    User->>WebInterface: Modify workflow (optional)
    Note over WebInterface: Using context menu options
    
    User->>WebInterface: Enter message
    WebInterface->>APIServer: POST /api/execute
    Note over WebInterface,APIServer: task_prompt, confirmed_workflow, message, history
    APIServer->>LowCodeLLM: Execute workflow
    LowCodeLLM-->>APIServer: Return response
    APIServer-->>WebInterface: Return text response
    WebInterface-->>User: Display response in dialogue
```

Sources: [LowCodeLLM/src/index.html:589-662]()

## Core Functions

The web interface implements several core JavaScript functions to handle interaction with the LowCodeLLM API and manage the workflow visualization.

### Data Conversion Functions

Two key functions handle the conversion between the API's data format and the visualization library's format:

1. `dataToG6()`: Converts the workflow data from the API to a format that the G6 visualization library can render.
2. `G6ToData()`: Converts the modified G6 graph back to a format that can be sent to the API.

### Workflow Generation and Execution

1. `promptConfirm()`: Sends the task prompt to the API to generate a workflow.
2. `diaConfirm()`: Sends the user message along with the current workflow to the API for execution.

### Workflow Manipulation

The interface provides several functions through context menus to manipulate the workflow:
- Add new steps
- Delete steps
- Edit steps
- Move steps
- Extend steps with more detailed sub-steps
- Add conditional branching

Sources: [LowCodeLLM/src/index.html:124-255](), [LowCodeLLM/src/index.html:589-662]()

## API Integration

The web interface interacts with three primary API endpoints:

| Endpoint | Purpose | Request Data | Response |
|----------|---------|--------------|----------|
| `/api/get_workflow` | Generate a workflow based on a task prompt | `task_prompt` | JSON workflow data structure |
| `/api/execute` | Execute the workflow with user input | `task_prompt`, `confirmed_workflow`, `curr_input`, `history` | Text response from LLM |
| `/api/extend_workflow` | Extend a specific step with more detailed sub-steps | `task_prompt`, `current_workflow`, `step` | JSON workflow data for the extension |

### API Communication Diagram

```mermaid
graph TD
    subgraph "Web Interface Components"
        TaskInput["Task Input"]
        WorkflowGraph["Workflow Graph"]
        MessageInput["Message Input"]
        DialogueHistory["Dialogue History"]
    end
    
    subgraph "API Endpoints"
        GetWorkflow["/api/get_workflow"]
        Execute["/api/execute"]
        ExtendWorkflow["/api/extend_workflow"]
    end
    
    TaskInput -->|"promptConfirm()"|GetWorkflow
    GetWorkflow -->|"response.data"|WorkflowGraph
    
    MessageInput -->|"diaConfirm()"|Execute
    WorkflowGraph -->|"G6ToData()"|Execute
    DialogueHistory -->|"history array"|Execute
    Execute -->|"response.data"|DialogueHistory
    
    WorkflowGraph -->|"extend context menu"|ExtendWorkflow
    ExtendWorkflow -->|"response.data"|WorkflowGraph
```

Sources: [LowCodeLLM/src/index.html:589-662](), [LowCodeLLM/src/index.html:405-446]()

## Workflow Data Structure

The workflow is represented as a JSON data structure with the following format:

```
[
  {
    "stepId": "STEP 1",
    "stepName": "Task Name",
    "stepDescription": "Detailed description of this step",
    "jumpLogic": [
      {
        "Condition": "Condition for jumping",
        "Target": "STEP X"
      }
    ],
    "extension": []
  },
  ...
]
```

Each step in the workflow contains:
- `stepId`: Unique identifier for the step
- `stepName`: Short name of the step
- `stepDescription`: Detailed description of what the step does
- `jumpLogic`: Array of conditional jumps to other steps
- `extension`: Array of sub-steps that can further break down this step

Sources: [LowCodeLLM/src/index.html:187-254]()

## User Interface Elements

### Task Definition Area

The task definition area consists of:
- Text input field for entering the task prompt
- Confirm button to generate the workflow
- Regenerate button to create a new workflow for the same task

### Workflow Visualization Area

The workflow visualization area uses G6 to render the workflow as a directed graph:
- Nodes represent steps in the workflow
- Straight edges represent normal flow between steps
- Polyline edges (with red color) represent conditional jumps
- Context menus provide options to modify the workflow

### Dialogue Interface

The dialogue interface consists of:
- Dialogue history display showing the conversation
- Text input field for entering messages
- Send button to submit messages for processing

Sources: [LowCodeLLM/src/index.html:93-117](), [LowCodeLLM/src/index.html:9-91]()

## Styling and Visual Design

The interface uses a simple, functional design with:
- Flexbox layout for the main containers
- Fixed dimensions for the workflow visualization area (800x750px)
- Scrollable dialogue history
- Distinct styling for user messages (blue border, right-aligned) and AI responses (red border, left-aligned)
- Loading indicator for the workflow visualization area

Sources: [LowCodeLLM/src/index.html:9-91]()

## Technical Implementation

The web interface is implemented using:
- HTML for structure
- CSS for styling
- G6 library for graph visualization
- Axios for API communication
- Native JavaScript for event handling and DOM manipulation

The G6 graph is configured with:
- Rectangular nodes for workflow steps
- Custom styling for nodes and edges
- Context menus for node and edge manipulation
- Event listeners for node and edge clicks

Sources: [LowCodeLLM/src/index.html:523-587]()

## Conclusion

The LowCodeLLM Web Interface provides an intuitive, visual way to define, customize, and execute AI workflows without requiring programming expertise. It bridges the gap between natural language task descriptions and structured workflow execution through a human-in-the-loop approach.

The interface allows users to:
1. Define tasks in natural language
2. Visualize the generated workflow
3. Modify the workflow using graphical tools
4. Execute the workflow through conversational interaction
5. Extend and refine specific steps as needed

This makes complex AI capabilities accessible to users with varying levels of technical expertise.

---

