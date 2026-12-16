<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 6 Workflow System · fetched 2026-11-13 -->

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/en/execution_logic.md](docs/user_guide/en/execution_logic.md)
- [docs/user_guide/en/workflow_authoring.md](docs/user_guide/en/workflow_authoring.md)
- [entity/configs/node/loop_timer.py](entity/configs/node/loop_timer.py)
- [runtime/node/builtin_nodes.py](runtime/node/builtin_nodes.py)
- [runtime/node/executor/loop_timer_executor.py](runtime/node/executor/loop_timer_executor.py)
- [yaml_instance/demo_loop_timer.yaml](yaml_instance/demo_loop_timer.yaml)

</details>



The Workflow System is ChatDev 2.0's YAML-based configuration layer that defines multi-agent orchestration logic. This document provides a complete reference for authoring, validating, and executing workflow configurations.

**Scope**: This page covers the YAML configuration format, node definitions, context flow mechanics, variable substitution, and the workflow processing pipeline. For information on executing workflows programmatically, see [Python SDK](#5). For visual workflow design, see [Web Console Interface](#4). For the runtime execution engine, see [Workflow Orchestration](#3.4).

---

## YAML Configuration Format

Every workflow definition in ChatDev 2.0 adheres to a `DesignConfig` root structure, comprising `version`, `vars`, and `graph` keys. This standardized format ensures consistency and enables robust validation. The `graph` section, which is the core of the workflow, contains metadata, node definitions, and edge configurations.

For details, see [YAML Configuration Format](#6.1).

### `DesignConfig` Root Structure

```mermaid
graph TD
    DesignConfig["DesignConfig (Root)"]
    Version[("version: string")]
    Vars["vars: Map<string, string>"]
    Graph["graph: GraphDefinition"]

    DesignConfig --> Version
    DesignConfig --> Vars
    DesignConfig --> Graph

    subgraph GraphDefinition
        Id["id: string"]
        Description["description: string"]
        LogLevel["log_level: INFO | DEBUG | WARNING | ERROR"]
        IsMajorityVoting["is_majority_voting: boolean"]
        InitialInstruction["initial_instruction: string"]
        StartNodes["start: List<string>"]
        EndNodes["end: List<string>"]
        Nodes["nodes: List<NodeDefinition>"]
        Edges["edges: List<EdgeDefinition>"]
    end

    Graph --> Id
    Graph --> Description
    Graph --> LogLevel
    Graph --> IsMajorityVoting
    Graph --> InitialInstruction
    Graph --> StartNodes
    Graph --> EndNodes
    Graph --> Nodes
    Graph --> Edges
```
Sources: [docs/user_guide/en/workflow_authoring.md:10-20](), [docs/user_guide/en/workflow_authoring.md:77-81]()

### Example Workflow Structure

The following snippet illustrates the top-level structure of a workflow YAML file, adapted from `yaml_instance/demo_loop_timer.yaml`:

```yaml
version: 0.0.0
graph:
  start:
    - Writer
  end:
    - Finalizer
  id: loop_timer_demo
  description: LoopTimer demo that releases output after 20 seconds of agent iterations.
  is_majority_voting: false
  log_level: INFO
  nodes:
    # ... node definitions ...
  edges:
    # ... edge definitions ...
vars:
  MODEL_NAME: qwen/qwen3-8b
```
Sources: [yaml_instance/demo_loop_timer.yaml:1-82]()

---

## Nodes and Agents

Nodes are the fundamental building blocks of any workflow, representing individual computational units or agents. ChatDev 2.0 provides a catalog of built-in node types, each designed for specific functionalities, such as `agent` for LLM-backed operations, `human` for user interaction, `python` for script execution, and specialized nodes like `loop_counter` and `loop_timer` for flow control. These nodes are registered within the system and configured via their respective YAML schemas.

For details, see [Nodes and Agents](#6.2).

### Built-in Node Types

The system includes several pre-defined node types, each with a specific purpose:

| Type | Description | Key Configuration Fields |
|---|---|---|
| `agent` | Runs an LLM-backed agent with optional tools, memories, and thinking phases. | `provider`, `name`, `role`, `tooling`, `memories` |
| `python` | Executes Python scripts or commands within the `code_workspace/`. | `entry_script`, `inline_code`, `timeout` |
| `human` | Pauses the workflow in the Web UI, awaiting human input. | `prompt`, `timeout`, `attachments` |
| `subgraph` | Embeds and executes another workflow (child DAG) to reuse complex flows. | `graph_path` or inline `graph` |
| `passthrough` | Forwards messages from its input to its output, optionally filtering. | `only_last_message` |
| `literal` | Emits a fixed text payload whenever triggered, discarding inputs. | `content`, `role` |
| `loop_counter` | A guard node that limits the number of loop iterations before releasing downstream edges. | `max_iterations`, `reset_on_emit`, `message` |
| `loop_timer` | A guard node that limits the duration of a loop before releasing downstream edges. | `max_duration`, `duration_unit`, `reset_on_emit`, `message`, `passthrough` |

Sources: [docs/user_guide/en/workflow_authoring.md:86-95](), [runtime/node/builtin_nodes.py:27-101]()

### Example: `loop_timer` Node Configuration

The `loop_timer` node, for instance, is configured to control the duration of a loop. Its configuration schema, defined by `LoopTimerConfig`, allows specifying `max_duration`, `duration_unit`, and behavior like `reset_on_emit` and `passthrough`.

```yaml
    - id: Loop Gate
      type: loop_timer
      config:
        max_duration: 20
        duration_unit: seconds
        reset_on_emit: true
        message: Time limit reached - loop automatically terminated
        passthrough: false
      description: Tracks elapsed time, only granting passage after 20 seconds.
      context_window: 0
      log_output: true
```
Sources: [yaml_instance/demo_loop_timer.yaml:52-62](), [entity/configs/node/loop_timer.py:18-26]()

### `LoopTimerNodeExecutor` Logic

The `LoopTimerNodeExecutor` manages the state of the timer, deciding whether to suppress inputs or emit a message based on the elapsed time and configuration. It supports both a standard mode (suppressing input until the limit) and a terminal gate mode (passing input through until the limit, then emitting a message).

```mermaid
graph TD
    A[Start LoopTimerNodeExecutor] --> B{Initialize Timer?};
    B -- Yes --> C[Set start_time, emitted=False];
    B -- No --> D[Retrieve start_time, emitted];

    C --> E[Get current_time];
    D --> E;

    E --> F[Calculate elapsed_time];
    F --> G[Convert max_duration to seconds];
    G --> H{elapsed_time >= max_duration_seconds?};

    H -- Yes --> I{config.passthrough?};
    H -- No --> J[Standard Mode: Suppress inputs, return []];

    I -- Yes --> K{timer_state["emitted"]?};
    I -- No --> L[Standard Mode: Emit message, reset if config.reset_on_emit, return [Message]];

    K -- Yes --> M[Passthrough Mode: After limit, pass all subsequent messages, return inputs];
    K -- No --> N[Passthrough Mode: At limit, emit message, reset if config.reset_on_emit, set emitted=True, return [Message]];

    J --> O[End Execution];
    L --> O;
    M --> O;
    N --> O;
```
Sources: [runtime/node/executor/loop_timer_executor.py:12-21](), [runtime/node/executor/loop_timer_executor.py:30-136]()

---

## Context Flow and Data Passing

The `edges` section within the `graph` definition dictates how data and control flow between nodes. This mechanism, combined with `trigger` and `condition` attributes, forms the Directed Acyclic Graph (DAG) or cyclic graph structure of the workflow. Data mapping ensures that relevant information is passed efficiently between connected nodes.

For details, see [Context Flow and Data Passing](#6.3).

### Edge Definition Example

Edges define the connections between nodes, specifying the source, target, and optional conditions or triggers.

```yaml
  edges:
    - from: Writer
      to: Critic
    - from: Critic
      to: Writer
    - from: Critic
      to: Loop Gate
    - from: Loop Gate
      to: Writer
    - from: Loop Gate
      to: Finalizer
    - from: Loop Gate
      to: Writer
      trigger: true
      condition: 'true'
      carry_data: true
      keep_message: false
      process: null
```
Sources: [yaml_instance/demo_loop_timer.yaml:63-80]()

### Graph Execution Logic

The workflow engine automatically detects whether a graph is a DAG or contains cycles. For DAGs, it uses topological sorting. For cyclic graphs, it employs Tarjan's algorithm to identify Strongly Connected Components (SCCs), abstracts them into "Super Nodes," and then applies a recursive execution strategy with exit conditions.

```mermaid
flowchart TB
    A["Workflow Graph"] --> B{Detect Cycles?};
    B -- No --> C["DAG Execution Flow"];
    B -- Yes --> D["Cyclic Graph Execution Flow"];

    subgraph "DAG Execution Flow"
        C --> C1["Build Predecessor/Successor"];
        C1 --> C2["Calculate In-degrees"];
        C2 --> C3["Topological Sort"];
        C3 --> C4["Parallel Layer Execution"];
    end

    subgraph "Cyclic Graph Execution Flow"
        D --> D1["Tarjan's SCC Detection"];
        D1 --> D2["Super Node Construction"];
        D2 --> D3["Recursive Cycle Execution Strategy"];
        D3 --> D4["Exit Condition Check"];
    end
```
Sources: [docs/user_guide/en/execution_logic.md:9-15](), [docs/user_guide/en/execution_logic.md:19-25](), [docs/user_guide/en/execution_logic.md:46-52]()

---

## Variables and Environment Injection

The workflow system supports dynamic configuration through variable substitution. Variables, defined in the `vars` section of the YAML or injected via environment variables, can be referenced using the `${VAR}` syntax throughout the workflow. This allows for flexible and environment-specific configurations, particularly for sensitive information like API keys or model names.

For details, see [Variables and Environment Injection](#6.4).

### Variable Resolution Priority

Variables are resolved based on a clear priority order:
1. Values defined directly in the `vars` section of the YAML file.
2. System/shell environment variables.
3. Values loaded from the `.env` file in the project root.

```mermaid
graph TD
    A["YAML Configuration"] --> B["${VAR} Placeholder"];
    B --> C{"Resolve Variable"};

    subgraph "Resolution Priority"
        P1["1. YAML 'vars' section"]
        P2["2. System/Shell Environment"]
        P3["3. .env File"]
    end

    C -- Highest Priority --> P1;
    C -- Medium Priority --> P2;
    C -- Lowest Priority --> P3;

    P1 --> D["Resolved Value"];
    P2 --> D;
    P3 --> D;

    D --> E["Workflow Execution"];
```
Sources: [docs/user_guide/en/workflow_authoring.md:64-71]()

### Example Variable Usage

```yaml
vars:
  MODEL_NAME: qwen/qwen3-8b
  BASE_URL: https://api.example.com/v1
  API_KEY: ${API_KEY} # This will be resolved from env or .env if not in vars

graph:
  nodes:
    - id: MyAgent
      type: agent
      config:
        name: ${MODEL_NAME}
        provider: openai
        base_url: ${BASE_URL}
        api_key: ${API_KEY}
        role: "You are a helpful assistant."
```
Sources: [yaml_instance/demo_loop_timer.yaml:15-19](), [yaml_instance/demo_loop_timer.yaml:82](), [docs/user_guide/en/workflow_authoring.md:14-17]()

---

## Workflow Templates

The `yaml_instance/` directory serves as a repository for various workflow templates, categorized into feature demonstrations (`demo_*.yaml`) and production-ready implementations. These templates provide practical examples and starting points for building new workflows, showcasing different agent collaboration patterns, tool integrations, and domain-specific applications.

For details, see [Workflow Templates](#6.5).

### Template Categories

The `yaml_instance/` directory contains a rich set of examples:

*   **`demo_*.yaml`**: These files are designed to illustrate specific features or node types, such as `demo_loop_timer.yaml` for demonstrating the `loop_timer` node.
*   **Production Workflows**: These are full-fledged workflows for various domains, like `ChatDev_v1.yaml` (recreating ChatDev 1.0's functionality), `deep_research_v1.yaml`, or `blender_3d_builder_hub.yaml`.

Sources: [docs/user_guide/en/workflow_authoring.md:3-4]()

### Example: `demo_loop_timer.yaml`

This demo workflow showcases the `loop_timer` node, where a `Writer` and `Critic` agent iterate until a specified time limit is reached, after which a `Finalizer` node is triggered.

```yaml
version: 0.0.0
graph:
  start:
    - Writer
  end:
    - Finalizer
  id: loop_timer_demo
  description: LoopTimer demo that releases output after 20 seconds of agent iterations.
  # ... other graph metadata ...
  nodes:
    - id: Critic
      type: agent
      # ... config ...
    - id: Writer
      type: agent
      # ... config ...
    - id: Finalizer
      type: literal
      # ... config ...
    - id: Loop Gate
      type: loop_timer
      config:
        max_duration: 20
        duration_unit: seconds
        reset_on_emit: true
        message: Time limit reached - loop automatically terminated
        passthrough: false
      # ... description ...
  edges:
    - from: Writer
      to: Critic
    - from: Critic
      to: Writer
    - from: Critic
      to: Loop Gate
    - from: Loop Gate
      to: Writer
    - from: Loop Gate
      to: Finalizer
    - from: Loop Gate
      to: Writer
      trigger: true
      condition: 'true'
      carry_data: true
      keep_message: false
      process: null
vars:
  MODEL_NAME: qwen/qwen3-8b
```
Sources: [yaml_instance/demo_loop_timer.yaml:1-82]()

---

