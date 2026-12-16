<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 8 Domain-Specific Workflows · fetched 2026-11-13 -->

# Domain-Specific Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yaml_instance/ChatDev_v1.yaml](yaml_instance/ChatDev_v1.yaml)
- [yaml_instance/data_visualization_basic.yaml](yaml_instance/data_visualization_basic.yaml)
- [yaml_instance/net_example.yaml](yaml_instance/net_example.yaml)
- [yaml_instance/teach_video.yaml](yaml_instance/teach_video.yaml)

</details>



This page provides an overview of how ChatDev 2.0 (DevAll) supports multiple application domains through configuration-driven workflows. It explains the architectural principles that enable a single platform to orchestrate agents for data visualization, 3D generation, game development, research, and other domains without code modifications.

For detailed guides on specific domains, see the subsections: [Data Visualization](#8.1), [3D Generation](#8.2), [Game Development](#8.3), [Deep Research](#8.4), [Video Generation](#8.5), and [Software Development](#8.6). For information on creating workflows, see [Workflow System](#6). For extending the platform with custom tools, see [Extension System](#7).

---

## Overview

ChatDev 2.0 achieves domain-agnostic orchestration through a separation of concerns: the **core runtime and orchestration layers** ([Runtime Layer](#3.3), [Workflow Orchestration](#3.4)) provide generic multi-agent execution capabilities, while **YAML workflow configurations** define domain-specific agent roles, tool integrations, and data flows. This architecture enables the same platform to handle fundamentally different task types—from CSV data analysis to 3D model generation—by loading different configuration files.

The domain-specific workflows are located in `yaml_instance/` and fall into two categories:
- **Demo workflows** (`demo_*.yaml`): Feature demonstrations showing specific capabilities or modules
- **Production workflows** (e.g., `ChatDev_v1.yaml`, `GameDev_v1.yaml`): Complete, production-ready workflows for end-to-end task execution

**Key Principle**: Domain specificity is achieved through configuration, not code changes. The orchestration engine remains unchanged across all domains.

Sources: [README.md:19-23](), [README.md:199-203]()

---

## Architecture for Multi-Domain Support

The following diagram illustrates how ChatDev 2.0's layered architecture enables domain-agnostic orchestration:

```mermaid
graph TB
    subgraph "Domain Configurations"
        YAML_DATA["data_visualization_enhanced.yaml<br/>Domain: Data Analysis"]
        YAML_3D["blender_3d_builder_hub.yaml<br/>Domain: 3D Generation"]
        YAML_GAME["GameDev_v1.yaml<br/>Domain: Game Development"]
        YAML_RESEARCH["deep_research_v1.yaml<br/>Domain: Research"]
        YAML_VIDEO["teach_video.yaml<br/>Domain: Video Generation"]
        YAML_SW["ChatDev_v1.yaml<br/>Domain: Software Development"]
    end
    
    subgraph "Domain-Agnostic Orchestration Layer"
        WORKFLOW_LOADER["Workflow Loader<br/>YAML Parser<br/>Variable Resolver"]
        GRAPH_BUILD["DAG Constructor<br/>Node Graph Builder"]
        ORCHESTRATOR["Orchestration Engine<br/>Node Sequencer<br/>Context Manager"]
    end
    
    subgraph "Domain-Agnostic Runtime Layer"
        RUNTIME["Agent Runtime<br/>Tool Executor<br/>Memory Manager"]
    end
    
    subgraph "Domain-Specific Extensions"
        TOOLS_DATA["Data Tools<br/>pandas, matplotlib<br/>seaborn, plotly"]
        TOOLS_3D["3D Tools<br/>Blender MCP<br/>Material APIs"]
        TOOLS_GAME["Game Tools<br/>Code Execution<br/>Asset Management"]
        TOOLS_RESEARCH["Research Tools<br/>Web Search (Serper)<br/>Jina AI Embeddings"]
        TOOLS_VIDEO["Video Tools<br/>Video Editing<br/>Voice Synthesis"]
        TOOLS_SW["Software Tools<br/>Git Operations<br/>Testing Frameworks"]
    end
    
    YAML_DATA --> WORKFLOW_LOADER
    YAML_3D --> WORKFLOW_LOADER
    YAML_GAME --> WORKFLOW_LOADER
    YAML_RESEARCH --> WORKFLOW_LOADER
    YAML_VIDEO --> WORKFLOW_LOADER
    YAML_SW --> WORKFLOW_LOADER
    
    WORKFLOW_LOADER --> GRAPH_BUILD
    GRAPH_BUILD --> ORCHESTRATOR
    ORCHESTRATOR --> RUNTIME
    
    RUNTIME -.->|invokes| TOOLS_DATA
    RUNTIME -.->|invokes| TOOLS_3D
    RUNTIME -.->|invokes| TOOLS_GAME
    RUNTIME -.->|invokes| TOOLS_RESEARCH
    RUNTIME -.->|invokes| TOOLS_VIDEO
    RUNTIME -.->|invokes| TOOLS_SW
```

**Workflow Loading and Execution Pattern**:
1. User selects a domain workflow (YAML file)
2. Workflow Loader parses the YAML, resolves environment variables using `${VAR}` syntax
3. DAG Constructor builds the execution graph from node definitions and context_flow
4. Orchestration Engine sequences nodes and manages data flow between agents
5. Agent Runtime instantiates agents with domain-specific roles and executes tool calls
6. Domain-specific tools (in `functions/` directory) provide specialized capabilities

The key insight: the orchestration and runtime layers never contain domain-specific logic. All domain knowledge is encoded in:
- **Agent roles** (YAML `agent_role` field): "Data Analyst", "3D Modeler", "Game Designer", etc.
- **Tool selection** (YAML `parameters.tools` field): Which functions from `functions/` to expose
- **Context flow** (YAML `context_flow` section): How data passes between domain-specific agents

Sources: [README.md:186-191]()

---

## Workflow Template Organization

All production-ready workflows are stored in the `yaml_instance/` directory. The naming convention distinguishes feature demos from complete workflows:

| File Pattern | Purpose | Examples |
|--------------|---------|----------|
| `demo_*.yaml` | Feature demonstrations, module showcases | `demo_memory.yaml`, `demo_reasoning.yaml` |
| `[domain]_v[N].yaml` | Versioned production workflows | `ChatDev_v1.yaml`, `GameDev_v1.yaml`, `deep_research_v1.yaml` |
| `[domain]_[variant].yaml` | Domain workflow variants | `data_visualization_basic.yaml`, `data_visualization_enhanced.yaml` |

### Featured Production Workflows

The table below maps workflow files to their domain and key characteristics:

| Domain | Workflow Files | Agent Roles | Key Tools | Input Types | Output Types |
|--------|---------------|-------------|-----------|-------------|--------------|
| **Data Visualization** | `data_visualization_basic.yaml`<br>`data_visualization_enhanced.yaml` | Data Analyst, Visualization Planner, Data Cleaner, Visualization Programmer | `describe_available_files`, `load_file`, `read_text_file_snippet`, `install_python_packages` | CSV files | PNG charts<br>Analysis reports |
| **3D Generation** | `blender_3d_builder_simple.yaml`<br>`blender_3d_builder_hub.yaml`<br>`blender_scientific_illustration.yaml` | 3D Modelers<br>Scene Designers<br>Texture Artists | Blender MCP<br>Material Libraries | Text descriptions<br>Reference images | 3D models<br>Rendered scenes |
| **Game Development** | `GameDev_v1.yaml`<br>`ChatDev_v1.yaml` | Game Designers<br>Programmers<br>Testers | Code Execution<br>Asset Management<br>Testing Frameworks | Requirements<br>User stories | Working games<br>Documentation<br>Test reports |
| **Deep Research** | `deep_research_v1.yaml` | Research Agents<br>Literature Reviewers<br>Synthesizers | Serper (Web Search)<br>Jina AI (Embeddings)<br>Citation Tools | Research topics<br>Questions | Research reports<br>Literature reviews<br>Summaries |
| **Video Generation** | `teach_video.yaml` | Content Composer, Code Generator, Concluder, Paginator, Video Concat | `describe_available_files`, `render_manim`, `concat_videos` | Educational topics<br>Scripts | Video content<br>Tutorials |
| **Software Development** | `ChatDev_v1.yaml` | Chief Executive Officer, Programmer Code Review, Programmer Test Modification | `uv_related:All`, `apply_text_edits`, `create_folder`, `describe_available_files`, `delete_path`, `read_file_segment`, `search_in_files`, `save_file`, `list_directory` | Requirements<br>Feature descriptions | Source code<br>Documentation<br>Test suites |

Sources: [README.md:199-212](), [yaml_instance/data_visualization_basic.yaml:9-122](), [yaml_instance/teach_video.yaml:18-190](), [yaml_instance/ChatDev_v1.yaml:39-153]()

---

## Common Workflow Structure Patterns

Despite domain differences, all workflows share a common YAML structure. Understanding this pattern is essential for using and creating domain-specific workflows.

### Standard Workflow Anatomy

```mermaid
graph TB
    subgraph "YAML Workflow File Structure"
        META["Metadata Section<br/>id, description, version"]
        VARS["Variables Section<br/>${API_KEY}<br/>${BASE_URL}<br/>${DOMAIN_API_KEYS}"]
        NODES["Nodes Section<br/>Agent Definitions"]
        EDGES["Edges Section<br/>Data Passing Rules"]
    end
    
    subgraph "Node Definition Pattern"
        NODE_ID["id: NodeName"]
        NODE_TYPE["type: agent<br/>python<br/>literal<br/>passthrough<br/>loop_counter"]
        NODE_CONFIG["config:<br/>provider, name, role<br/>tooling, params"]
        NODE_DESC["description:<br/>Natural language purpose"]
    end
    
    subgraph "Edge Definition Pattern"
        EDGE_FROM["from: SourceNode"]
        EDGE_TO["to: TargetNode"]
        EDGE_COND["condition:<br/>type: keyword<br/>config: {any, none, regex}"]
        EDGE_DATA["carry_data: true/false<br/>keep_message: true/false"]
    end
    
    META --> NODES
    VARS --> NODES
    NODES --> NODE_ID
    NODES --> NODE_TYPE
    NODES --> NODE_CONFIG
    NODES --> NODE_DESC
    NODES --> EDGES
    EDGES --> EDGE_FROM
    EDGES --> EDGE_TO
    EDGES --> EDGE_COND
    EDGES --> EDGE_DATA
```

### Domain-Specific Customization Points

The following table shows which sections vary by domain versus which remain constant:

| Workflow Section | Domain-Agnostic | Domain-Specific | Example Variation |
|------------------|-----------------|-----------------|-------------------|
| **Metadata** (id, description) | Structure | Content | "data_visualization" vs "Video_Creator" |
| **Variables** | Syntax (`${VAR}`) | Required variables | Data workflows need CSV paths; 3D workflows need Blender paths |
| **Node Types** | Available types | Selected types | Data workflows use `agent`, `python`; video workflows use `agent`, `python`, `loop_counter` |
| **Agent Roles** | Role field | Role definitions | "Data Analyst" vs "Manim 动画生成 Agent" |
| **Tools** | Tool registry | Tool selection | Data workflows include `describe_available_files`, `load_file`; video workflows include `render_manim`, `concat_videos` |
| **Edges** | Edge mechanism | Edge topology | Linear for simple domains; iterative loops for complex coordination |

### Example: Data Visualization vs Video Generation

Both workflows use the same orchestration engine but differ in configuration:

**Data Visualization Pattern** (`data_visualization_basic.yaml`):
```yaml
nodes:
  - id: Data Analyst
    type: agent
    config:
      role: "You are the **[Central Control Node]** of a data analysis workflow..."
      tooling:
        - type: function
          config:
            tools:
              - name: describe_available_files
              - name: load_file
  - id: Data Cleaner
    type: agent
    config:
      role: "You are a highly fault-tolerant Python data cleaning script generator."
      tooling:
        - type: function
          config:
            tools:
              - name: install_python_packages
edges:
  - from: Data Analyst
    to: Data Cleaner
    condition:
      type: keyword
      config:
        any: ["CLEAN"]
```
Sources: [yaml_instance/data_visualization_basic.yaml:9-104]()

**Video Generation Pattern** (`teach_video.yaml`):
```yaml
nodes:
  - id: Content Composer
    type: agent
    config:
      role: "你是一名严谨的课程内容助教，请对你收到的内容生成一份教学大纲。"
      tooling: []
  - id: Code Generator
    type: agent
    config:
      role: "你是一名 **Manim 动画生成 Agent**，具备自动规划、代码生成与执行能力。"
      tooling: []
  - id: Concluder
    type: agent
    config:
      role: "请先调用 describe_available_files，检查当前目录中的.py脚本文件的路径；之后直接使用render_manim工具进行渲染..."
      tooling:
        - type: function
          config:
            tools:
              - name: render_manim
              - name: describe_available_files
edges:
  - from: Content Composer
    to: Paginator
  - from: Paginator
    to: Code Generator
```
Sources: [yaml_instance/teach_video.yaml:39-176]()

Note: The orchestration logic is identical; only the `id`s, `type`s, `config` (especially `role` and `tooling`), and `edges` (including `condition`s) differ.

---

## Using Domain Workflows

### Via Web Console

The Web Console provides a graphical interface for executing domain workflows:

```mermaid
sequenceDiagram
    participant User
    participant LaunchUI as "Launch Tab<br/>(Web Console)"
    participant Backend as "FastAPI Backend<br/>server_main.py"
    participant WorkflowEngine as "Workflow Engine"
    participant DomainTools as "Domain-Specific Tools<br/>(functions/)"
    
    User->>LaunchUI: "1. Select workflow from dropdown"
    Note over LaunchUI: "Displays yaml_instance/ files"
    
    User->>LaunchUI: "2. Upload domain-specific files"
    Note over User,LaunchUI: "e.g., CSV for data viz,<br/>reference images for 3D"
    
    User->>LaunchUI: "3. Enter task prompt"
    Note over User,LaunchUI: "e.g., 'Create 4-6 charts<br/>for sales data'"
    
    User->>LaunchUI: "4. Click Launch"
    LaunchUI->>Backend: "POST /execute_workflow"
    
    Backend->>WorkflowEngine: "Load YAML from yaml_instance/"
    WorkflowEngine->>WorkflowEngine: "Parse nodes, edges"
    
    loop For each node in workflow
        WorkflowEngine->>DomainTools: "Execute tool calls"
        DomainTools-->>WorkflowEngine: "Tool results"
        WorkflowEngine-->>Backend: "Stream logs (WebSocket)"
        Backend-->>LaunchUI: "Real-time updates"
        LaunchUI-->>User: "Display progress"
    end
    
    WorkflowEngine-->>Backend: "Final artifacts"
    Backend-->>LaunchUI: "Results + downloadable files"
    LaunchUI-->>User: "Display outputs (charts, models, code, etc.)"
```

**Workflow Selection Process**:
1. Navigate to **Launch** tab in Web Console (http://localhost:5173)
2. **Select Workflow**: Dropdown populated from `yaml_instance/` directory
   - Workflows are grouped by category (Data, 3D, Games, Research, etc.)
   - Hover tooltips show workflow descriptions from YAML metadata
3. **Upload Attachments** (domain-dependent):
   - Data workflows: CSV, Excel, JSON files
   - 3D workflows: Reference images, texture files
   - Game workflows: Asset files (optional)
   - Research workflows: PDF papers, documents (optional)
4. **Configure Variables** (if needed):
   - Override `.env` variables in the UI
   - Example: Set `SERPER_DEV_API_KEY` for research workflows
5. **Enter Task Prompt**: Natural language description of the desired output
   - Example (Data): "Create 4-6 high-quality charts showing trends over time"
   - Example (3D): "Build a Christmas tree with decorations"
   - Example (Game): "Design a Tank Battle game with AI opponents"
6. **Monitor Execution**: Real-time log streaming shows agent interactions and tool calls
7. **Download Results**: Artifacts are packaged as downloadable files (PNG, ZIP, etc.)

Sources: [README.md:147-159]()

---

### Via Python SDK

For automation and batch processing, use the `runtime.sdk.run_workflow()` function:

```python
from runtime.sdk import run_workflow

# Example 1: Data Visualization Workflow
result = run_workflow(
    yaml_file="yaml_instance/data_visualization_basic.yaml",
    task_prompt="Analyze sales trends and create 5 visualizations",
    attachments=["/path/to/sales_data.csv"],
    variables={"API_KEY": "sk-xxxx"}  # Override .env if needed
)

# Example 2: Video Generation Workflow
result = run_workflow(
    yaml_file="yaml_instance/teach_video.yaml",
    task_prompt="Create an educational video about the Pythagorean theorem.",
    variables={
        "API_KEY": "sk-xxxx",
        "BASE_URL": "http://localhost:8000"
    }
)

# Example 3: Software Development Workflow (ChatDev_v1)
result = run_workflow(
    yaml_file="yaml_instance/ChatDev_v1.yaml",
    task_prompt="Develop a simple calculator application.",
    variables={"API_KEY": "sk-xxxx"}
)

# Access results
if result.final_message:
    print(f"Final output: {result.final_message.text_content()}")
    
# Access artifacts (domain-dependent)
for artifact in result.artifacts:
    print(f"Generated file: {artifact.path}")
```

**Key Parameters**:
- `yaml_file`: Path to workflow YAML in `yaml_instance/`
- `task_prompt`: Natural language task description (injected into workflow context)
- `attachments`: List of file paths for domain-specific inputs (CSV, images, etc.)
- `variables`: Dictionary to override environment variables from `.env`

**Return Value** (`result` object):
- `final_message`: Last message produced by the workflow's terminal node
- `artifacts`: List of generated files (charts, 3D models, source code, etc.)
- `execution_log`: Full log of agent interactions and tool calls

Sources: [README.md:162-176]()

---

## Domain-Specific Dependencies

Some workflows require external tools or services. The following table lists domain-specific requirements:

| Domain | Required Dependencies | Installation | Configuration |
|--------|----------------------|--------------|---------------|
| **Data Visualization** | pandas, matplotlib, seaborn, plotly | `uv sync` (included in base dependencies) | None |
| **3D Generation** | Blender 4.0+<br>blender-mcp | 1. Install [Blender](https://www.blender.org/)<br>2. Install [blender-mcp](https://github.com/ahujasid/blender-mcp) | Set `BLENDER_PATH` in `.env` |
| **Game Development** | None (uses built-in code execution) | Included | None |
| **Deep Research** | Serper API (web search)<br>Jina AI (embeddings) | None (API-based) | Set `SERPER_DEV_API_KEY`<br>and `JINA_API_KEY` in `.env` |
| **Video Generation** | Manim (Python library for animation) | `pip install manim` | Ensure Manim is installed in the environment where the `python` node executes. |
| **Software Development** | Git (optional, for version control) | System package manager | None |

### Environment Variable Reference for Domains

Create a `.env` file in the project root with the following variables:

```bash
# Required for all domains (LLM access)
API_KEY=sk-xxxxxxxxxxxx
BASE_URL=https://api.openai.com/v1

# Data Visualization (optional, for enhanced features)
# No additional keys required

# 3D Generation
BLENDER_PATH=/usr/local/bin/blender  # Path to Blender executable

# Deep Research
SERPER_DEV_API_KEY=xxxxxxxxxxxx  # Get from https://serper.dev/
JINA_API_KEY=xxxxxxxxxxxx        # Get from https://jina.ai/

# Video Generation (workflow-dependent)
# No specific environment variables for teach_video.yaml, but Manim must be installed.

# Software Development (optional)
GIT_PATH=/usr/bin/git  # Optional, usually auto-detected
```

Sources: [README.md:137-142](), [README.md:207-212]()

---

## Creating Custom Domain Workflows

To create a workflow for a new domain:

### Step 1: Define Domain Requirements

Identify:
- **Agent roles**: What expertise is needed? (e.g., "Financial Analyst", "Medical Researcher")
- **Tools**: What operations must agents perform? (e.g., API calls, data processing, rendering)
- **Data flow**: How do agents collaborate? (linear pipeline, hub-and-spoke, iterative refinement)
- **Inputs/outputs**: What files/data does the workflow consume and produce?

### Step 2: Create YAML Workflow Configuration

Create a new file in `yaml_instance/` following the naming convention `[domain]_v1.yaml`:

```yaml
graph:
  id: "Custom_Domain_Workflow"
  description: "Workflow for [domain description]"
  log_level: INFO
  is_majority_voting: false
  nodes:
    - id: domain_expert_1
      type: agent
      config:
        name: gpt-4o
        provider: openai
        role: "Domain Expert - [expertise description]"
        base_url: ${BASE_URL}
        api_key: ${API_KEY}
        params:
          temperature: 0.7
        tooling:
          - type: function
            config:
              tools:
                - name: domain_tool_1
                - name: domain_tool_2
    - id: domain_expert_2
      type: agent
      config:
        name: gpt-4o
        provider: openai
        role: "Domain Specialist - [specialization description]"
        base_url: ${BASE_URL}
        api_key: ${API_KEY}
        params:
          temperature: 0.5
        tooling:
          - type: function
            config:
              tools:
                - name: domain_tool_3
  edges:
    - from: domain_expert_1
      to: domain_expert_2
      carry_data: true
      keep_message: false
      clear_context: false
      clear_kept_context: false
      process: null
      dynamic: null
```

### Step 3: Implement Domain-Specific Tools

If your domain requires custom operations, create Python tools in the `functions/` directory:

```python
# functions/domain_tools.py

from runtime.tools import tool

@tool
def domain_tool_1(param1: str, param2: int) -> dict:
    """
    Description of what this tool does.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Dictionary with tool results
    """
    # Implement domain-specific logic
    result = perform_domain_operation(param1, param2)
    return {"status": "success", "data": result}

@tool
def domain_tool_2(input_data: str) -> str:
    """
    Another domain-specific operation.
    """
    # Implement logic
    return processed_data
```

The `@tool` decorator automatically:
- Registers the tool with the runtime
- Generates JSON schemas from type hints for LLM tool calling
- Handles error reporting and logging

### Step 4: Test and Iterate

1. **Test via Web Console**:
   - Reload the frontend to detect the new YAML file
   - Select your workflow in the Launch tab
   - Execute with test inputs
   - Monitor logs for errors

2. **Test via Python SDK**:
   ```python
   from runtime.sdk import run_workflow
   
   result = run_workflow(
       yaml_file="yaml_instance/custom_domain_v1.yaml",
       task_prompt="Test task for my domain",
       attachments=["/path/to/test_input"],
       variables={"API_KEY": "sk-xxxx", "DOMAIN_SPECIFIC_KEY": "xxxx"}
   )
   ```

3. **Iterate**:
   - Refine agent roles based on output quality
   - Adjust tool selection
   - Modify context flow if agents need different information
   - Add error handling in custom tools

Sources: [README.md:186-195]()

---

## Domain Workflow Execution Flow

The following diagram shows the end-to-end execution path for domain workflows, bridging from YAML configuration to runtime execution:

```mermaid
graph TB
    subgraph "Configuration Space"
        YAML["yaml_instance/[domain]_v1.yaml"]
        ENV[".env<br/>API_KEY, BASE_URL<br/>Domain-specific keys"]
    end
    
    subgraph "Loading Phase"
        PARSER["YAML Parser<br/>Parses nodes, edges, vars"]
        VAR_RESOLVER["Variable Resolver<br/>Substitutes ${VAR} with .env values"]
        VALIDATOR["Schema Validator<br/>Validates against entity/ definitions"]
    end
    
    subgraph "Construction Phase"
        DAG["DAG Constructor<br/>Builds execution graph from edges"]
        NODE_INIT["Node Initializer<br/>Creates agent instances with roles"]
    end
    
    subgraph "Execution Phase"
        ORCHESTRATOR["Orchestration Loop<br/>Sequences nodes per DAG topology"]
        AGENT_EXEC["Agent Executor<br/>Processes agent_role, calls LLM"]
        TOOL_EXEC["Tool Executor<br/>Invokes functions/ tools"]
        CONTEXT_MGR["Context Manager<br/>Passes data between nodes per carry_data/keep_message"]
    end
    
    subgraph "Output Phase"
        ARTIFACT_GEN["Artifact Generator<br/>Saves domain outputs (PNG, ZIP, etc.)"]
        RESULT_OBJ["Result Object<br/>final_message, artifacts, logs"]
    end
    
    YAML --> PARSER
    ENV --> VAR_RESOLVER
    PARSER --> VAR_RESOLVER
    VAR_RESOLVER --> VALIDATOR
    VALIDATOR --> DAG
    DAG --> NODE_INIT
    NODE_INIT --> ORCHESTRATOR
    
    ORCHESTRATOR --> AGENT_EXEC
    AGENT_EXEC --> TOOL_EXEC
    TOOL_EXEC --> CONTEXT_MGR
    CONTEXT_MGR --> ORCHESTRATOR
    
    ORCHESTRATOR --> ARTIFACT_GEN
    ARTIFACT_GEN --> RESULT_OBJ
```

**Phase Details**:

1. **Loading Phase**:
   - YAML Parser reads workflow file structure (nodes, edges, vars)
   - Variable Resolver substitutes `${VAR}` placeholders with values from `.env`
   - Schema Validator checks that node types, parameters match expected schemas in `entity/`

2. **Construction Phase**:
   - DAG Constructor builds a directed acyclic graph from `edges` definitions
   - Node Initializer creates agent instances, each configured with its `role` and `tooling` list

3. **Execution Phase** (loops until DAG is complete):
   - Orchestration Loop selects next node(s) based on DAG dependencies
   - Agent Executor sends `role` + context to LLM, receives response
   - Tool Executor invokes domain-specific Python functions when LLM calls tools
   - Context Manager extracts output data, applies `carry_data`/`keep_message`, injects into next node's context

4. **Output Phase**:
   - Artifact Generator saves domain-specific outputs (charts, 3D models, code files)
   - Result Object packages final message, artifact paths, execution logs for return to caller

Sources: [README.md:186-191]()

---

## Workflow Collection Summary

The following diagram provides a comprehensive mapping of all production workflows to their domains and key characteristics:

```mermaid
graph TB
    subgraph "Data Domain"
        DATA_BASIC["data_visualization_basic.yaml<br/>Simple chart generation<br/>Agents: Data Analyst, Data Cleaner<br/>Tools: describe_available_files, load_file"]
        DATA_ENH["data_visualization_enhanced.yaml<br/>Advanced visualization<br/>Agents: Data Analyst, Visualization Planner<br/>Tools: pandas, seaborn, plotly"]
    end
    
    subgraph "3D Domain"
        BLEND_SIMPLE["blender_3d_builder_simple.yaml<br/>Basic 3D modeling<br/>Tools: blender_mcp"]
        BLEND_HUB["blender_3d_builder_hub.yaml<br/>Complex scene coordination<br/>Tools: blender_mcp, materials"]
        BLEND_SCI["blender_scientific_illustration.yaml<br/>Scientific visualization<br/>Tools: blender_mcp, rendering"]
    end
    
    subgraph "Game Domain"
        GAME_DEV["GameDev_v1.yaml<br/>Full game development<br/>Tools: code_execution, testing"]
        CHAT_DEV["ChatDev_v1.yaml<br/>Software development<br/>Agents: CEO, Programmer, Tester<br/>Tools: uv_related, apply_text_edits"]
    end
    
    subgraph "Research Domain"
        RESEARCH["deep_research_v1.yaml<br/>Literature review + synthesis<br/>Tools: serper, jina_ai"]
    end
    
    subgraph "Video Domain"
        VIDEO["teach_video.yaml<br/>Educational video generation<br/>Agents: Content Composer, Code Generator, Concluder<br/>Tools: render_manim, concat_videos"]
    end
    
    subgraph "Common Runtime"
        RUNTIME["runtime/<br/>Agent abstraction<br/>Tool execution<br/>Memory management"]
        WORKFLOW_ENG["workflow/<br/>Orchestration logic<br/>Context flow<br/>DAG processing"]
    end
    
    DATA_BASIC --> WORKFLOW_ENG
    DATA_ENH --> WORKFLOW_ENG
    BLEND_SIMPLE --> WORKFLOW_ENG
    BLEND_HUB --> WORKFLOW_ENG
    BLEND_SCI --> WORKFLOW_ENG
    GAME_DEV --> WORKFLOW_ENG
    CHAT_DEV --> WORKFLOW_ENG
    RESEARCH --> WORKFLOW_ENG
    VIDEO --> WORKFLOW_ENG
    
    WORKFLOW_ENG --> RUNTIME
```

**Key Observations**:
- All workflows converge at the same orchestration and runtime layers
- Domain specificity is encoded entirely in YAML configuration
- Tool selection (`Tools:` labels in diagram) determines domain capabilities
- Multiple workflow variants exist for some domains (data, 3D) to support different complexity levels

Sources: [README.md:204-212](), [yaml_instance/data_visualization_basic.yaml:9-122](), [yaml_instance/teach_video.yaml:18-190](), [yaml_instance/ChatDev_v1.yaml:39-153]()

---

## Best Practices for Domain Workflows

### Agent Role Design

**Effective agent roles** are specific, actionable, and domain-appropriate:

| ❌ Poor Role | ✅ Good Role | Reason |
|-------------|-------------|---------|
| "Expert" | "Data Analyst specializing in time-series analysis and trend detection" | Specific expertise |
| "Helper" | "3D Modeler with expertise in hard-surface modeling and UV unwrapping" | Clear capabilities |
| "Agent" | "Game Designer focusing on level progression and player engagement mechanics" | Domain context |

### Tool Selection Strategy

- **Minimize tool count**: Only expose tools relevant to the agent's role
  - Data analysts need `pandas`, not `blender_mcp`
  - 3D modelers need `blender_mcp`, not `matplotlib`
- **Layer tools**: Simple workflows use fewer tools; complex workflows add specialized tools progressively
  - `data_visualization_basic.yaml`: `describe_available_files`, `load_file`
  - `data_visualization_enhanced.yaml`: adds `install_python_packages` for advanced features

### Context Flow Patterns

Common patterns for `edges` configuration:

1. **Linear Pipeline**: Sequential processing (A → B → C)
   - Use for: Data transformation, multi-stage rendering
   - Example: Data cleaning → Analysis → Visualization

2. **Hub-and-Spoke**: Coordinator distributes work to specialists
   - Use for: Complex domains requiring multiple expert agents
   - Example: Game Designer (hub) → Programmer, Artist, Tester (spokes)

3. **Iterative Refinement**: Feedback loops between agents
   - Use for: Quality improvement, debugging, optimization
   - Example: Generator → Critic → Generator (with iteration limit, using `loop_counter` and conditional edges)
   - See `yaml_instance/net_example.yaml` for an example of iterative refinement with a `Human Viewer` and `Editor 2` loop.

Sources: [README.md:137-142](), [yaml_instance/net_example.yaml:97-115]()

### Variable Management

- **Use `.env` for secrets**: Never hardcode API keys in YAML
- **Use workflow variables for configuration**: Domain-specific paths, thresholds, limits
- **Provide sensible defaults**: Allow override but don't require every variable to be set

Sources: [README.md:137-142]()

---

## Troubleshooting Domain Workflows

### Common Issues

| Issue | Likely Cause | Solution |
|-------|--------------|---------|
| "Tool not found" error | Tool not implemented in `functions/` or not listed in `tooling.config.tools` | Implement the tool or add it to the agent's `tooling` configuration |
| "Invalid agent role" | Role string too vague or empty | Provide specific, detailed role description in `config.role` |
| "Edge condition not met" | Incorrect `condition` configuration on an edge | Verify source node output matches `condition.config.any`/`none`/`regex` |
| "Missing environment variable" | `.env` file missing or incomplete | Create `.env` with required keys, ensure `${VAR}` syntax is correct |
| "External tool not accessible" | Blender, Serper, etc. not configured | Install required dependencies, set paths/API keys in `.env` |

### Debugging Workflow Execution

**Web Console**:
- Monitor real-time logs in the Launch tab during execution
- Inspect intermediate node outputs
- Check artifact generation success/failure

**Python SDK**:
```python
result = run_workflow(
    yaml_file="yaml_instance/problematic_workflow.yaml",
    task_prompt="Test task",
    variables={"API_KEY": "sk-xxxx"}
)

# Examine execution log for errors
for log_entry in result.execution_log:
    if log_entry.level == "ERROR":
        print(f"Error at node {log_entry.node_id}: {log_entry.message}")
```

**Validation**:
- Use the Web Console's Workflow tab to visually inspect node connections
- Verify that `edges` form a valid DAG (no cycles, unless explicitly designed with `loop_counter` and conditional edges)
- Check that all `carry_data` and `keep_message` settings are appropriate for data flow

Sources: [README.md:147-176]()

---

## Next Steps

- For detailed guides on specific domains, see the subsections:
  - [Data Visualization](#8.1): CSV analysis and chart generation
  - [3D Generation](#8.2): Blender-based modeling workflows
  - [Game Development](#8.3): Full game creation with agents
  - [Deep Research](#8.4): Literature review and synthesis
  - [Video Generation](#8.5): Educational video creation
  - [Software Development](#8.6): ChatDev 1.0 workflow recreation
  - [Multi-Agent Collaboration Patterns](#8.7): MacNet-style networks, general problem solving teams, ReAct and Reflexion loops, majority voting and human-in-the-loop demos

- To create custom tools for your domain, see [Custom Tools](#7.3)
- To understand workflow YAML structure, see [YAML Configuration Format](#6.1)
- To extend the platform with new node types, see [Custom Nodes](#7.1)

Sources: [README.md:199-212]()

---

