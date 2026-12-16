<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · extra page Workflow Builder and Execution Engine · fetched 2026-11-19 -->

# Workflow Builder and Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/web/api/workflow/models.py](kirara_ai/web/api/workflow/models.py)
- [kirara_ai/web/api/workflow/routes.py](kirara_ai/web/api/workflow/routes.py)
- [kirara_ai/workflow/core/block/base.py](kirara_ai/workflow/core/block/base.py)
- [kirara_ai/workflow/core/block/param.py](kirara_ai/workflow/core/block/param.py)
- [kirara_ai/workflow/core/dispatch/dispatcher.py](kirara_ai/workflow/core/dispatch/dispatcher.py)
- [kirara_ai/workflow/core/execution/exceptions.py](kirara_ai/workflow/core/execution/exceptions.py)
- [kirara_ai/workflow/core/execution/executor.py](kirara_ai/workflow/core/execution/executor.py)
- [kirara_ai/workflow/core/workflow/__init__.py](kirara_ai/workflow/core/workflow/__init__.py)
- [kirara_ai/workflow/core/workflow/base.py](kirara_ai/workflow/core/workflow/base.py)
- [kirara_ai/workflow/core/workflow/builder.py](kirara_ai/workflow/core/workflow/builder.py)
- [tests/workflow_executor/test_block.py](tests/workflow_executor/test_block.py)
- [tests/workflow_executor/test_executor.py](tests/workflow_executor/test_executor.py)
- [tests/workflow_executor/test_input_output.py](tests/workflow_executor/test_input_output.py)

</details>



## Purpose and Scope
This document details the workflow building DSL, the wire and node graph model, YAML serialization routines, workflow registries, and the execution engine runtime (`WorkflowExecutor`) within the `kirara-ai` framework. It covers how workflows are constructed, verified, serialized, and asynchronously executed with robust type checking and exception management.

---

## 1. Wire and Node Graph Model

Workflows in `kirara-ai` are modeled as directed graphs consisting of blocks (`Block`), nodes (`Node`), and connecting wires (`Wire`) [kirara_ai/workflow/core/workflow/builder.py:47-84] [kirara_ai/workflow/core/workflow/base.py:11-34]().

- `BlockSpec`: A dataclass defining the execution configuration for a block, referencing its `block_class`, optional `name`, constructor parameters (`kwargs`), and input wire mappings (`wire_from`) [kirara_ai/workflow/core/workflow/builder.py:33-45]().
- `Node`: Represents an instantiation within the graph builder, holding references to its `spec`, `name`, `next_nodes`, `parallel_nodes`, `condition` functions, control-flow flags (`is_parallel`, `is_conditional`, `is_loop`), and structural ancestry (`parent`) [kirara_ai/workflow/core/workflow/builder.py:47-84]().
- `Wire`: Defines the edge between two blocks by mapping a `source_output` from `source_block` to a `target_input` on `target_block` [kirara_ai/workflow/core/workflow/base.py:20-32]().
- `Workflow`: Contains the top-level collection of initialized `blocks`, `wires`, an optional `id`, and a `WorkflowConfig` governing execution limits [kirara_ai/workflow/core/workflow/base.py:8-18]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["WorkflowBuilder"] -->|"creates"| B["Node"]
    B -->|"wraps"| C["BlockSpec"]
    C -->|"instantiates"| D["Block"]
    E["Workflow"] -->|"contains"| D
    E -->|"contains"| F["Wire"]
    F -->|"connects"| D
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `kirara_ai/workflow/core/workflow/builder.py:33-84`, `kirara_ai/workflow/core/workflow/base.py:8-35`

---

## 2. WorkflowBuilder DSL and YAML Serialization

The `WorkflowBuilder` provides a fluent Domain Specific Language (DSL) for programmatic workflow creation, supporting chaining, parallel branching, conditional checks (`if_then`), and loops (`loop`) [kirara_ai/workflow/core/workflow/builder.py:95-174]().

### Fluent DSL Operations

| Method | Description |
| :--- | :--- |
| `use(block_spec, ...)` | Initializes the head node of the workflow graph [kirara_ai/workflow/core/workflow/builder.py:103]() |
| `chain(block_spec, ...)` | Appends a sequential node linked to the current context [kirara_ai/workflow/core/workflow/builder.py:104]() |
| `parallel([...])` | Registers multiple parallel execution branches [kirara_ai/workflow/core/workflow/builder.py:105]() |
| `if_then(condition)` / `else_then()` | Establishes conditional branching blocks [kirara_ai/workflow/core/workflow/builder.py:117-118]() |
| `loop(condition)` / `end_loop()` | Sets up iterative execution nodes [kirara_ai/workflow/core/workflow/builder.py:120-121]() |

### YAML Serialization & REST Mapping

Workflows serialize to and from YAML using `ruamel.yaml` via builder utilities and are exposed over the web management API using Pydantic models (`WorkflowDefinition`, `BlockInstance`, `Wire`) [kirara_ai/web/api/workflow/models.py:8-37]() [kirara_ai/web/api/workflow/routes.py:137-139]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    A["WorkflowBuilder"] -->|"serializes/deserializes"| B["ruamel.yaml"]
    C["WorkflowDefinition"] -->|"maps to"| A
    D["BlockInstance"] -->|"defines"| E["Node"]
    F["Wire"] -->|"maps to"| G["WireSpec"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `kirara_ai/workflow/core/workflow/builder.py:95-174`, `kirara_ai/web/api/workflow/models.py:8-37`, `kirara_ai/web/api/workflow/routes.py:137-139`

---

## 3. Workflow Registry

The `WorkflowRegistry` manages loaded workflow definitions across different group identifiers (`group_id:workflow_id`). It tracks file storage locations, registers `WorkflowBuilder` instances, and serves requests coming from the `WorkflowDispatcher` [kirara_ai/workflow/core/workflow/registry.py]() [kirara_ai/workflow/core/dispatch/dispatcher.py:24]().

- Path Resolution: `registry.get_workflow_path(group_id, workflow_id)` determines the YAML file system path [kirara_ai/web/api/workflow/routes.py:137]()
- Registration: Binds builder instances to full identifiers for execution and editing through Quart endpoints [kirara_ai/web/api/workflow/routes.py:142]()

Sources: `kirara_ai/workflow/core/workflow/registry.py`, `kirara_ai/workflow/core/dispatch/dispatcher.py:24`, `kirara_ai/web/api/workflow/routes.py:137-142`

---

## 4. Execution Engine Runtime and Type Safety

The `WorkflowExecutor` coordinates the asynchronous runtime execution of a `Workflow` [kirara_ai/workflow/core/execution/executor.py:18-40]().

### Execution Graph Construction and Type Compatibility

During initialization, `_build_execution_graph()` maps all workflow wires and validates input/output data types using the `BlockRegistry` type system [kirara_ai/workflow/core/execution/executor.py:41-68](). If a type mismatch occurs between a source output and target input, a `TypeError` is raised immediately:

```python
# Type validation snippet from kirara_ai/workflow/core/execution/executor.py
source_type = self.registry._type_system.get_type_name(source_output.data_type)
target_type = self.registry._type_system.get_type_name(target_input.data_type)

if not self.registry.is_type_compatible(source_type, target_type):
    raise TypeError(error_msg)
```
[kirara_ai/workflow/core/execution/executor.py:55-65]()

### Runtime Flow and Event Hooks

1. **Event Dispatch**: Posts `WorkflowExecutionBegin` on start and `WorkflowExecutionEnd` upon completion via the `EventBus` [kirara_ai/workflow/core/execution/executor.py:76-77, 92, 96]().
2. **Execution Timeout**: Enforces execution limits governed by `WorkflowConfig.max_execution_time` using `asyncio.timeout()` [kirara_ai/workflow/core/execution/executor.py:80-93]().
3. **Block Execution**: Runs blocking block logic inside a `ThreadPoolExecutor` while maintaining asynchronous control flow for special blocks like `ConditionBlock` and `LoopBlock` [kirara_ai/workflow/core/execution/executor.py:84, 105-110, 118, 146]().

Sources: `kirara_ai/workflow/core/execution/executor.py:18-153`

---

## 5. Exception Handling

The execution engine defines custom exceptions within `kirara_ai/workflow/core/execution/exceptions.py` to handle workflow faults cleanly [kirara_ai/workflow/core/execution/exceptions.py:1-5]():

- `BlockExecutionFailedException`: Raised when an individual block's `execute()` method fails during runtime [tests/workflow_executor/test_executor.py:66]() [kirara_ai/workflow/core/execution/exceptions.py:1-2]().
- `WorkflowExecutionTimeoutException`: Raised when execution exceeds `max_execution_time` constraints [kirara_ai/workflow/core/execution/executor.py:93]() [kirara_ai/workflow/core/execution/exceptions.py:4-5]().

These exceptions are caught and logged by the `WorkflowDispatcher`, ensuring messaging pipelines fail gracefully without crashing the core server [kirara_ai/workflow/core/dispatch/dispatcher.py:55-60]().

Sources: `kirara_ai/workflow/core/execution/exceptions.py:1-5`, `kirara_ai/workflow/core/dispatch/dispatcher.py:55-60`, `tests/workflow_executor/test_executor.py:66`

---

