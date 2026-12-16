<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page LowCodeLLM Architecture · fetched 2026-11-19 -->

# LowCodeLLM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [LowCodeLLM/src/executingLLM.py](LowCodeLLM/src/executingLLM.py)
- [LowCodeLLM/src/lowCodeLLM.py](LowCodeLLM/src/lowCodeLLM.py)
- [LowCodeLLM/src/planningLLM.py](LowCodeLLM/src/planningLLM.py)

</details>



## Purpose and Scope

This document details the architectural design of the LowCodeLLM system, a novel human-LLM interaction pattern that involves humans in the loop to achieve more controllable and stable responses. The architecture presented here focuses on the core components, their relationships, and the data flow between them. For information about the API server specifically, see [LowCodeLLM API Server](#1.2.2), and for details on the web interface, see [LowCodeLLM Web Interface](#1.2.3).

## Architectural Overview

LowCodeLLM implements a human-in-the-loop workflow system where large language models (LLMs) collaborate with humans to create and execute structured workflows for complex tasks.

```mermaid
graph TD
    User["User"] <--> WebUI["Web UI"]
    WebUI <--> APIServer["Flask API Server"]
    APIServer <--> LCLLM["lowCodeLLM Orchestrator"]
    
    LCLLM --> PLLM["planningLLM"]
    LCLLM --> ELLM["executingLLM"]
    
    PLLM --> OW1["OpenAIWrapper"]
    ELLM --> OW2["OpenAIWrapper"]
    
    OW1 --> OpenAI["OpenAI/Azure OpenAI API"]
    OW2 --> OpenAI
    
    User --> |"1. Enter task prompt"| WebUI
    WebUI --> |"2. Request workflow"| APIServer
    APIServer --> |"3. Get workflow"| LCLLM
    LCLLM --> |"4. Generate workflow"| PLLM
    PLLM --> |"5. Return JSON workflow"| LCLLM
    LCLLM --> |"6. Return workflow"| APIServer
    APIServer --> |"7. Display workflow"| WebUI
    User --> |"8. Edit workflow"| WebUI
    User --> |"9. Enter message"| WebUI
    WebUI --> |"10. Execute workflow"| APIServer
    APIServer --> |"11. Execute with workflow"| LCLLM
    LCLLM --> |"12. Follow workflow steps"| ELLM
    ELLM --> |"13. Return response"| LCLLM
    LCLLM --> |"14. Return response"| APIServer
    APIServer --> |"15. Display response"| WebUI
```

Sources: [LowCodeLLM/README.md:38-47](), [LowCodeLLM/src/lowCodeLLM.py:1-30]()

## Core Components

### lowCodeLLM Orchestrator

The `lowCodeLLM` class serves as the main orchestrator that coordinates between the planning and executing LLMs. It provides the central interface for generating, extending, and executing workflows.

```mermaid
classDiagram
    class "lowCodeLLM" {
        -planningLLM PLLM
        -executingLLM ELLM
        +get_workflow(task_prompt)
        +extend_workflow(task_prompt, current_workflow, step)
        +execute(task_prompt, confirmed_workflow, history, curr_input)
        -_json2txt(workflow_json)
    }
```

Key methods:
- `get_workflow`: Generates a structured workflow based on the task prompt
- `extend_workflow`: Creates a more detailed sub-workflow for a specific step
- `execute`: Processes user input according to the confirmed workflow
- `_json2txt`: Internal utility method for converting JSON workflow to text format

Sources: [LowCodeLLM/src/lowCodeLLM.py:8-47]()

### planningLLM Component

The `planningLLM` class is responsible for generating structured workflows in the form of Standard Operating Procedures (SOPs). It uses a specialized prompt structure to guide the LLM in creating well-formed workflows.

```mermaid
classDiagram
    class "planningLLM" {
        -String prefix
        -String suffix
        -OpenAIWrapper LLM
        -Array messages
        +get_workflow(task_prompt)
        +extend_workflow(task_prompt, current_workflow, step)
        -_txt2json(workflow_txt)
    }
```

Key methods:
- `get_workflow`: Generates a complete workflow for a given task
- `extend_workflow`: Creates a detailed sub-workflow for a specific step
- `_txt2json`: Converts the workflow from text format to JSON

Sources: [LowCodeLLM/src/planningLLM.py:1-105]()

### executingLLM Component

The `executingLLM` class follows the structured workflow to generate responses. It uses the workflow as a guide while interacting with the user, hiding the internal workflow structure from the user's view.

```mermaid
classDiagram
    class "executingLLM" {
        -String prefix
        -String suffix
        -OpenAIWrapper LLM
        -Array messages
        +execute(current_prompt, history)
    }
```

Key method:
- `execute`: Processes the current user input along with the dialogue history and workflow to generate a response

Sources: [LowCodeLLM/src/executingLLM.py:1-42]()

## Workflow Structure and Process

### Workflow Format

Workflows in LowCodeLLM are structured as Standard Operating Procedures (SOPs) with clear steps, descriptions, and conditional jumps.

```mermaid
graph TD
    subgraph "Workflow Structure"
        Step["Step"]
        StepID["StepID (e.g., STEP 1)"]
        StepName["StepName"]
        StepDescription["StepDescription"]
        JumpLogic["JumpLogic (Conditional branches)"]
        Extension["Extension (Sub-steps)"]
        
        Step --> StepID
        Step --> StepName
        Step --> StepDescription
        Step --> JumpLogic
        Step --> Extension
        
        JumpLogic --> Condition["Condition"]
        JumpLogic --> Target["Target Step"]
    end
```

Example workflow step format:
```
STEP 1: [StepName][StepDescription][[[if 'condition1'][Jump to STEP 2]], ...]
```

Sources: [LowCodeLLM/src/planningLLM.py:8-24](), [LowCodeLLM/src/lowCodeLLM.py:31-47]()

### Workflow Generation Process

The process of generating and using a workflow follows these steps:

1. The user provides a task prompt through the web interface
2. The system passes the prompt to the planningLLM to generate a workflow
3. The generated workflow is returned as JSON and displayed to the user
4. The user can edit the workflow using predefined low-code operations
5. The user provides input for the task execution
6. The system passes the workflow and input to the executingLLM
7. The executingLLM follows the workflow to generate a response
8. The response is displayed to the user
9. The user can continue refining the workflow and providing inputs until satisfied

Sources: [LowCodeLLM/README.md:38-47]()

## Implementation Details

### Text-to-JSON Conversion

The workflow is initially generated as text by the planningLLM and then converted to JSON format using regex pattern matching to extract the step ID, name, description, and jump logic.

Key conversion logic:
- The `_txt2json` method in planningLLM parses the text output
- It extracts step components using regex pattern matching
- The JSON structure includes stepId, stepName, stepDescription, jumpLogic, and extension arrays

Sources: [LowCodeLLM/src/planningLLM.py:77-105]()

### JSON-to-Text Conversion

When executing a workflow, the JSON format is converted back to text to be included in the prompt for the executingLLM.

Key conversion logic:
- The `_json2txt` method in lowCodeLLM converts the JSON workflow to text
- It rebuilds the step format with proper brackets and formatting
- It handles both main steps and sub-steps in the extension array

Sources: [LowCodeLLM/src/lowCodeLLM.py:31-47]()

## OpenAI Integration

LowCodeLLM supports both the OpenAI API and Azure OpenAI Service for its LLM capabilities.

```mermaid
graph TD
    subgraph "OpenAI Integration"
        OAW["OpenAIWrapper"]
        OA["OpenAI API"]
        AzOA["Azure OpenAI"]
        Config["Configuration"]
        
        OAW --> |"Uses"| OA
        OAW --> |"Uses"| AzOA
        Config --> |"Configures"| OAW
    end
```

Configuration options:
- Direct OpenAI API key
- Azure OpenAI Service with key, API base URL, API version, and model deployment name

Sources: [LowCodeLLM/README.md:14-35](), [LowCodeLLM/config.template:1-5]()

## Low-Code Operations

LowCodeLLM supports six types of predefined low-code operations that allow users to modify workflows through a graphical interface:

1. Add a step
2. Delete a step
3. Reorder steps
4. Modify step content
5. Add a branch
6. Extend a step

These operations enable users to control LLM execution logic without requiring programming skills.

Sources: [LowCodeLLM/README.md:48-49]()

## Data Flow

The following diagram illustrates the data flow through the LowCodeLLM system:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "API Server"
    participant LCLLM as "lowCodeLLM"
    participant PLLM as "planningLLM"
    participant ELLM as "executingLLM"
    participant OpenAI as "OpenAI/Azure"
    
    User->>WebUI: Enter task prompt
    WebUI->>API: /api/get_workflow
    API->>LCLLM: get_workflow(task_prompt)
    LCLLM->>PLLM: get_workflow(task_prompt)
    PLLM->>OpenAI: Send planning prompt
    OpenAI-->>PLLM: Return text workflow
    PLLM->>PLLM: Convert text to JSON
    PLLM-->>LCLLM: Return JSON workflow
    LCLLM-->>API: Return workflow
    API-->>WebUI: Display workflow as graph
    
    User->>WebUI: Edit workflow
    
    User->>WebUI: Enter dialogue message
    WebUI->>API: /api/execute
    API->>LCLLM: execute(task_prompt, workflow, history, input)
    LCLLM->>LCLLM: Convert JSON to text
    LCLLM->>ELLM: execute(input, history+workflow)
    ELLM->>OpenAI: Send executing prompt
    OpenAI-->>ELLM: Return response
    ELLM-->>LCLLM: Return response
    LCLLM-->>API: Return response
    API-->>WebUI: Display response
    WebUI-->>User: Show result
```

Sources: [LowCodeLLM/src/lowCodeLLM.py:13-29](), [LowCodeLLM/src/planningLLM.py:53-74](), [LowCodeLLM/src/executingLLM.py:34-41]()

## System Requirements and Deployment

LowCodeLLM is designed to be deployed as a Docker container:

```mermaid
graph TD
    subgraph "Deployment"
        Docker["Docker Container"]
        API["Flask API Server"]
        WebUI["Web UI"]
        Config["Configuration (API Keys)"]
        
        Docker --> API
        Docker --> WebUI
        Config --> Docker
    end
```

Deployment options:
- Docker with OpenAI API key provided as environment variable
- Docker with Azure OpenAI configuration provided via config.ini file

Sources: [LowCodeLLM/README.md:14-35](), [LowCodeLLM/config.template:1-5]()

## Summary

The LowCodeLLM architecture provides a novel way for humans and LLMs to collaborate through structured workflows. The system's planning component generates workflows, the user refines them through low-code operations, and the executing component follows these workflows to provide controlled, predictable responses. This architecture addresses key challenges in LLM interaction by making the process more transparent, controllable, and aligned with user requirements.

Sources: [LowCodeLLM/README.md:3-7](), [LowCodeLLM/README.md:51-56]()

---

