<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 13 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [docs/user_guide/en/execution_logic.md](docs/user_guide/en/execution_logic.md)
- [docs/user_guide/en/modules/memory.md](docs/user_guide/en/modules/memory.md)
- [docs/user_guide/en/workflow_authoring.md](docs/user_guide/en/workflow_authoring.md)
- [docs/user_guide/zh/modules/memory.md](docs/user_guide/zh/modules/memory.md)
- [entity/configs/__init__.py](entity/configs/__init__.py)
- [entity/configs/node/loop_timer.py](entity/configs/node/loop_timer.py)
- [entity/configs/node/memory.py](entity/configs/node/memory.py)
- [frontend/src/pages/LaunchView.vue](frontend/src/pages/LaunchView.vue)
- [runtime/node/agent/memory/builtin_stores.py](runtime/node/agent/memory/builtin_stores.py)
- [runtime/node/agent/memory/mem0_memory.py](runtime/node/agent/memory/mem0_memory.py)
- [runtime/node/agent/providers/gemini_provider.py](runtime/node/agent/providers/gemini_provider.py)
- [runtime/node/agent/providers/openai_provider.py](runtime/node/agent/providers/openai_provider.py)
- [runtime/node/builtin_nodes.py](runtime/node/builtin_nodes.py)
- [runtime/node/executor/agent_executor.py](runtime/node/executor/agent_executor.py)
- [runtime/node/executor/loop_timer_executor.py](runtime/node/executor/loop_timer_executor.py)
- [tests/test_mem0_memory.py](tests/test_mem0_memory.py)
- [yaml_instance/demo_loop_timer.yaml](yaml_instance/demo_loop_timer.yaml)
- [yaml_instance/demo_mem0_memory.yaml](yaml_instance/demo_mem0_memory.yaml)

</details>



This page defines key terms and jargon used within the ChatDev 2.0 codebase, providing context, implementation details, and code pointers for better understanding.

## DevAll

**DevAll** is the official name for ChatDev 2.0, signifying its evolution from a specialized software development multi-agent system into a comprehensive, zero-code multi-agent orchestration platform capable of "Developing Everything." It allows users to build and execute customized multi-agent systems through configuration, without requiring coding.

*   **Purpose**: To enable rapid construction and execution of multi-agent systems for diverse scenarios like data visualization, 3D generation, and deep research.
*   **Contrast with ChatDev 1.0**: ChatDev 1.0 (Legacy) focused solely on software development using a "Virtual Software Company" model [README.md:22-24](). DevAll expands this to a general-purpose orchestration platform [README.md:20-22]().

Sources:
- [README.md:1-24]()
- [README-zh.md:1-24]()

## DesignConfig

`DesignConfig` is the root configuration object for a ChatDev workflow, typically defined in a YAML file. It encapsulates the entire workflow definition, including global variables, graph structure, nodes, and edges.

*   **Structure**: It contains `version`, `vars` (for environment variables), and `graph` (which holds the `GraphDefinition`) [entity/configs/__init__.py:7]().
*   **Validation**: Workflow YAML files are validated against this schema.

Sources:
- [entity/configs/__init__.py:7]()
- [yaml_instance/demo_loop_timer.yaml:1-3]()

## GraphDefinition

`GraphDefinition` is a core component of `DesignConfig` that describes the directed acyclic graph (DAG) structure of a workflow. It defines the nodes, edges, and overall flow of execution.

*   **Components**: It includes `start` and `end` nodes, a unique `id`, a `description`, a flag for `is_majority_voting`, and lists of `nodes` and `edges` [yaml_instance/demo_loop_timer.yaml:3-10]().
*   **Role**: It's the blueprint for how agents and other nodes interact and how data flows through the system.

Sources:
- [entity/configs/__init__.py:7]()
- [yaml_instance/demo_loop_timer.yaml:3-10]()

## Node/Edge

**Nodes** and **Edges** are the fundamental building blocks of a ChatDev workflow graph.

*   **Node**: Represents an atomic unit of work or an agent in the workflow. Each node has a unique `id`, a `type` (e.g., `agent`, `literal`, `human`, `passthrough`, `python`, `loop_timer`, `subgraph`), and a `config` specific to its type [yaml_instance/demo_loop_timer.yaml:11-62]().
    *   **Implementation**: Node configurations are defined as dataclasses in `entity/configs/node/` (e.g., `AgentConfig`, `HumanConfig`, `LoopTimerConfig`) [entity/configs/__init__.py:18-21]().
    *   **Execution**: `NodeExecutor` implementations handle the logic for each node type [runtime/node/executor/agent_executor.py:28]().
*   **Edge**: Represents the connection and data flow between two nodes. An edge specifies `from` and `to` nodes, and can include `trigger`, `condition`, `carry_data`, `keep_message`, and `process` attributes to control data transfer and execution flow [yaml_instance/demo_loop_timer.yaml:64-80]().
    *   **Implementation**: Edge configurations are defined by `EdgeConfig` in `entity/configs/edge/edge.py` [entity/configs/__init__.py:4]().

Sources:
- [entity/configs/__init__.py:4-21]()
- [yaml_instance/demo_loop_timer.yaml:11-80]()
- [runtime/node/executor/agent_executor.py:28]()

## loop_timer

The `loop_timer` is a special type of node designed to control the duration of a loop in a workflow. It acts as a gate, allowing messages to pass through only after a specified time duration has elapsed.

*   **Configuration**: Defined by `LoopTimerConfig`, it includes `max_duration`, `duration_unit` (seconds, minutes, hours), `reset_on_emit`, an optional `message` to send when the limit is reached, and a `passthrough` flag [entity/configs/node/loop_timer.py:21-25]().
*   **Behavior**: It tracks elapsed time and, once `max_duration` is reached, it emits an output. If `reset_on_emit` is true, the timer resets. If `passthrough` is true, subsequent inputs pass through unchanged after the limit is reached [entity/configs/node/loop_timer.py:111-132]().
*   **Example**: Used in `demo_loop_timer.yaml` to terminate an agent iteration loop after 20 seconds [yaml_instance/demo_loop_timer.yaml:53-62]().

Sources:
- [entity/configs/node/loop_timer.py:21-25]()
- [entity/configs/node/loop_timer.py:111-132]()
- [yaml_instance/demo_loop_timer.yaml:53-62]()

## passthrough

The `passthrough` property is a configuration option for certain nodes, notably the `loop_timer` node. When set to `true`, it dictates that after a specific condition is met (e.g., the `loop_timer`'s duration limit is reached), all subsequent inputs to that node will be passed directly to its outputs without further processing by the node itself.

*   **Context**: Primarily seen in loop control nodes like `loop_timer` [entity/configs/node/loop_timer.py:25]().
*   **Functionality**: It allows a node to effectively "turn off" its primary logic and simply forward messages once its purpose is fulfilled, preventing unnecessary computation or infinite loops.

Sources:
- [entity/configs/node/loop_timer.py:25]()
- [entity/configs/node/loop_timer.py:124-132]()

## carry_data

`carry_data` is an attribute of an `Edge` that determines whether the data (messages) from the source node should be forwarded to the target node.

*   **Usage**: When `carry_data: true` is specified on an edge, the messages produced by the `from` node are passed as inputs to the `to` node [yaml_instance/demo_loop_timer.yaml:78]().
*   **Control Flow**: It's crucial for defining how information propagates through the workflow graph.

Sources:
- [yaml_instance/demo_loop_timer.yaml:78]()

## context_flow

`context_flow` refers to the mechanism by which data and state are passed between nodes in a workflow. This includes messages, variables, and other contextual information that influences subsequent node executions.

*   **Mechanism**: Data primarily flows through `Message` objects passed along `Edges`. The `carry_data` and `keep_message` properties on edges, along with `EdgeProcessorConfig` and `EdgeConditionConfig`, define how this context is transformed and filtered [entity/configs/__init__.py:5-6]().
*   **Impact**: It ensures that each node receives the necessary information to perform its task, maintaining the coherence of the multi-agent collaboration.

Sources:
- [entity/configs/__init__.py:5-6]()

## vuegraph

`vuegraph` refers to the visual representation and interaction layer of the workflow graph within the frontend. It's built using VueFlow, a library for creating interactive node-based editors.

*   **Frontend Component**: The `WorkflowView.vue` component is responsible for rendering and managing the `vuegraph`, including `WorkflowNode`, `StartNode`, and `WorkflowEdge` components.
*   **Synchronization**: The `vuegraph` in the UI is synchronized with the backend's YAML-based `GraphDefinition`.

Sources:
- frontend/src/pages/WorkflowView.vue (not provided in full, but implied by context)

## modal stack

The `modal stack` is a UI pattern used in the frontend where multiple modal dialogs can be opened on top of each other. This allows for complex configuration flows where a user might need to configure an item, then configure a sub-item, and so on, without losing the context of the previous modal.

*   **Implementation**: The `FormGenerator` component likely manages this stack, allowing dynamic forms for various configurations to be presented in a layered manner.
*   **Navigation**: `breadcrumbs` are often used in conjunction with a modal stack to show the user their current position within the layered configuration.

Sources:
- frontend/src/components/FormGenerator.vue (not provided in full, but implied by context)

## breadcrumbs

**Breadcrumbs** in the ChatDev frontend refer to a navigation aid that indicates the user's current location within a hierarchical structure, particularly within nested configuration forms or modal dialogs.

*   **Purpose**: They help users understand their position in a complex configuration flow, especially when dealing with a `modal stack`.
*   **Functionality**: They typically display a path of clickable links, allowing users to easily navigate back to previous levels of configuration.

Sources:
- frontend/src/components/FormGenerator.vue (not provided in full, but implied by context)

## MemoryBase

`MemoryBase` is an abstract base class that defines the interface for all memory store implementations in ChatDev. It provides the fundamental methods for loading, saving, retrieving, and updating memories.

*   **Inheritance**: All concrete memory store implementations (e.g., `SimpleMemory`, `FileMemory`, `BlackboardMemory`, `Mem0Memory`) inherit from `MemoryBase` [runtime/node/agent/memory/mem0_memory.py:41]().
*   **Core Methods**: Key methods include `load()`, `save()`, `retrieve()`, and `update()` [runtime/node/agent/memory/mem0_memory.py:67-71]().
*   **Unified Structure**: All stores persist a unified `MemoryItem` structure [docs/user_guide/en/modules/memory.md:90-94]().

Sources:
- [runtime/node/agent/memory/mem0_memory.py:41]()
- [runtime/node/agent/memory/mem0_memory.py:67-71]()
- [docs/user_guide/en/modules/memory.md:90-94]()

## Mem0

**Mem0** refers to a cloud-managed memory service integrated into ChatDev. It provides semantic search and graph relationships for agent memories, eliminating the need for local embeddings or persistence.

*   **Implementation**: The `Mem0Memory` class implements the `MemoryBase` interface for Mem0 [runtime/node/agent/memory/mem0_memory.py:41]().
*   **Configuration**: Requires an `api_key` and can be scoped by `user_id`, `agent_id`, `org_id`, and `project_id` [entity/configs/node/memory.py:20]().
*   **Features**: Offers server-side semantic search, cross-session persistence, and multi-agent memory sharing [docs/user_guide/en/modules/memory.md:51]().
*   **Data Flow**: Only user input is sent to Mem0 for memory extraction, excluding assistant output to prevent noise [runtime/node/agent/memory/mem0_memory.py:155-158]().

Sources:
- [runtime/node/agent/memory/mem0_memory.py:41]()
- [runtime/node/agent/memory/mem0_memory.py:155-158]()
- [entity/configs/node/memory.py:20]()
- [docs/user_guide/en/modules/memory.md:51]()

## MemoryItem

`MemoryItem` is a standardized data structure used by all memory stores to represent a single piece of memory. It encapsulates the content, metadata, and timestamps of a memory entry.

*   **Structure**: It contains `content_summary` (trimmed text for embedding search), `input_snapshot` / `output_snapshot` (serialized message blocks with base64 attachments), and `metadata` (store-specific telemetry) [docs/user_guide/en/modules/memory.md:90-94]().
*   **Purpose**: Ensures a consistent schema for multimodal outputs to flow into Memory and Thinking modules.

Sources:
- [docs/user_guide/en/modules/memory.md:90-94]()
- [runtime/node/agent/memory/mem0_memory.py:138-147]()

## ToolSpec

`ToolSpec` is a data structure that defines the specification of a tool available to an agent. This includes its name, description, and the parameters it accepts, enabling agents to understand and invoke external functions.

*   **Role**: Used by `ModelProvider` implementations (e.g., `OpenAIProvider`) to inform the LLM about available tools for function calling [runtime/node/agent/providers/openai_provider.py:24]().
*   **Integration**: Tools are managed by the `tool_manager` and can be external (defined in `tooling` config) or internal (from agent skills) [runtime/node/executor/agent_executor.py:74-75]().

Sources:
- [runtime/node/agent/providers/openai_provider.py:24]()
- [runtime/node/executor/agent_executor.py:74-75]()

## Message/MessageBlock

`Message` and `MessageBlock` are fundamental data structures for communication within ChatDev workflows.

*   **Message**: Represents a complete communication unit, typically from an agent or a system. It contains a `role` (e.g., `ASSISTANT`, `USER`), `content`, and potentially `MessageBlock`s for structured or multimodal data [entity/messages.py (not provided in full)].
*   **MessageBlock**: A component within a `Message` that allows for structured content, such as text, images, or tool call payloads. `MessageBlockType` defines the type of content (e.g., `TEXT`, `IMAGE`, `TOOL_CALL`) [entity/messages.py (not provided in full), runtime/node/agent/providers/openai_provider.py:19-20]().
*   **Data Flow**: Messages are passed between nodes via edges, forming the `conversation` history for agents [runtime/node/executor/agent_executor.py:108]().

Sources:
- [runtime/node/agent/providers/openai_provider.py:19-20]()
- [runtime/node/executor/agent_executor.py:108]()

## timeline

The `timeline` is a chronological list of events and messages that occur during an agent's interaction with a model. It's used by `ModelProvider` implementations to construct the payload sent to the LLM and to record the model's responses.

*   **Purpose**: It provides a detailed history of the conversation and tool interactions, which is crucial for the model to maintain context and for debugging.
*   **Usage**: The `OpenAIProvider` uses the `timeline` to build the request payload for the OpenAI API and appends the model's output to it [runtime/node/agent/providers/openai_provider.py:58-59]().

Sources:
- [runtime/node/agent/providers/openai_provider.py:58-59]()
- [runtime/node/agent/providers/openai_provider.py:181-185]()

## tool loop limit

The `tool loop limit` refers to a safeguard mechanism within an agent's execution to prevent infinite loops during tool calling. When an agent repeatedly calls tools without making progress or generating a final response, this limit intervenes.

*   **Context**: Implemented within the `AgentNodeExecutor`'s `_handle_tool_calls` method (not fully shown, but implied by `AgentExecFlowStage.TOOL_LOOP_STAGE`).
*   **Mechanism**: It typically involves a maximum number of consecutive tool calls an agent can make before the execution is halted or an error is raised, ensuring the agent eventually produces a textual response or fails gracefully.

Sources:
- [runtime/node/executor/agent_executor.py:125]() (Implied by `_handle_tool_calls` and `AgentExecFlowStage`)

## AgentExecFlowStage

`AgentExecFlowStage` is an enumeration that defines distinct stages within an agent's execution flow. These stages are used to control when certain actions, such as memory retrieval or thinking processes, should occur.

*   **Stages**: Examples include `PRE_GEN_THINKING_STAGE`, `GEN_STAGE` (generation stage), `POST_GEN_THINKING_STAGE`, and `TOOL_LOOP_STAGE` [runtime/node/executor/agent_executor.py:18]().
*   **Control**: Memory attachments can specify `retrieve_stage` to limit retrieval to specific `AgentExecFlowStage` values [docs/user_guide/en/modules/memory.md:59]().

Sources:
- [runtime/node/executor/agent_executor.py:18]()
- [docs/user_guide/en/modules/memory.md:59]()

## ProviderRegistry

The `ProviderRegistry` is a central component responsible for managing and providing access to different Large Language Model (LLM) providers. It allows the system to dynamically select and instantiate the correct model provider based on the configuration.

*   **Functionality**: It registers various `ModelProvider` implementations (e.g., `OpenAIProvider`, `GeminiProvider`) and allows retrieval by name [runtime/node/executor/agent_executor.py:62]().
*   **Extensibility**: New LLM providers can be integrated by implementing the `ModelProvider` interface and registering them with the `ProviderRegistry`.

Sources:
- [runtime/node/executor/agent_executor.py:62]()
- [runtime/node/agent/providers/openai_provider.py:30]()

## TokenUsage

`TokenUsage` is a data class used to track the number of tokens consumed during interactions with LLMs. This is crucial for cost management, performance monitoring, and understanding the efficiency of agent prompts.

*   **Attributes**: It typically includes `input_tokens`, `output_tokens`, `total_tokens`, and `metadata` for more detailed information [runtime/node/agent/providers/openai_provider.py:143-147]().
*   **Tracking**: `ModelProvider` implementations (like `OpenAIProvider`) extract token usage from model responses and record it via a `token_tracker` [runtime/node/agent/providers/openai_provider.py:102-103, 151-166]().

Sources:
- [runtime/node/agent/providers/openai_provider.py:27]()
- [runtime/node/agent/providers/openai_provider.py:102-103]()
- [runtime/node/agent/providers/openai_provider.py:143-147]()
- [runtime/node/agent/providers/openai_provider.py:151-166]()

## session_id

The `session_id` is a unique identifier associated with a specific execution run of a workflow. It helps in isolating and managing the state, logs, and artifacts related to a particular workflow instance.

*   **Purpose**: Used for tracking, logging, and retrieving run-specific data, especially in the context of real-time log streaming and human-in-the-loop interactions.
*   **Frontend**: The `LaunchView` in the frontend uses `session_id` to manage the display of chat messages, artifacts, and attachments for a given run [frontend/src/pages/LaunchView.vue:32-36]().

Sources:
- [frontend/src/pages/LaunchView.vue:32-36]()

## artifact/attachment

**Artifacts** and **Attachments** refer to files or data generated or used during a workflow execution.

*   **Attachment**: A file or piece of data that is part of a `MessageBlock`, often representing multimodal input or output (e.g., images, code files). `AttachmentRef` is used to reference these [entity/messages.py (not provided in full), runtime/node/agent/providers/openai_provider.py:16]().
*   **Artifact**: A broader term for any significant output produced by the workflow, such as generated code, images, reports, or logs. These are typically stored and made available for download or display in the UI.
*   **Frontend Display**: The `LaunchView` component handles the display of image artifacts, including loading states and error messages [frontend/src/pages/LaunchView.vue:101-137]().

Sources:
- [runtime/node/agent/providers/openai_provider.py:16]()
- [frontend/src/pages/LaunchView.vue:101-137]()

## human_input_required

`human_input_required` is a flag or state that indicates when a workflow execution needs direct intervention or input from a human user. This is a key feature for human-in-the-loop scenarios.

*   **Mechanism**: When a node (e.g., a `human` node type) requires input, the workflow pauses, and the frontend prompts the user for their response.
*   **Frontend**: The `LaunchView` would typically display an input field or a modal for the user to provide the required input, and the backend would wait for this input to resume execution.

Sources:
- `entity/configs/node/human.py` (not provided in full, but implied by `HumanConfig` in [entity/configs/__init__.py:19]())

## subgraph

A **subgraph** is a reusable, encapsulated workflow defined within a larger workflow. It allows for modularity and abstraction, enabling complex logic to be defined once and reused across multiple parts of a workflow or in different workflows.

*   **Configuration**: Defined by `SubgraphConfig` [entity/configs/__init__.py:20]().
*   **Execution**: The `subgraph_executor` is responsible for loading and executing these nested workflows.
*   **Templates**: ChatDev provides `yaml_instance/subgraphs` templates (e.g., `react_agent`, `reflexion_loop`) for common patterns.

Sources:
- [entity/configs/__init__.py:20]()
- `runtime/node/executor/subgraph_executor.py` (not provided in full)
- `yaml_instance/subgraphs/` (not provided in full)

## majority voting

**Majority voting** is a decision-making mechanism that can be applied to a group of agents in a workflow. When enabled, multiple agents might produce outputs for the same task, and the system then selects the most common or "voted" output as the final result.

*   **Purpose**: To improve the robustness and reliability of agent outputs, especially in tasks where there might be ambiguity or a need for consensus.
*   **Configuration**: The `GraphDefinition` includes an `is_majority_voting` flag to enable this feature for a workflow [yaml_instance/demo_loop_timer.yaml:9]().

Sources:
- [yaml_instance/demo_loop_timer.yaml:9]()

## MacNet

**MacNet** (Multi-Agent Collaboration Networks) is a research-backed multi-agent architecture that utilizes directed acyclic graphs (DAGs) to facilitate task-oriented collaboration among agents through linguistic interactions.

*   **Key Feature**: Supports cooperation across various topologies and among a large number of agents (1000+) without exceeding context limits [README.md:43]().
*   **Evolution**: Considered a more advanced and scalable version of ChatDev's earlier chain-shaped topology [README.md:43]().
*   **Application**: Enhances support for diverse organizational structures and offers solutions beyond software development, such as logical reasoning, data analysis, and story generation [README.md:46]().

Sources:
- [README.md:43-46]()
- [README-zh.md:43-46]()

## Puppeteer

**Puppeteer** refers to a novel paradigm for multi-agent collaboration that employs a learnable central orchestrator optimized with reinforcement learning.

*   **Mechanism**: This orchestrator dynamically activates and sequences agents to construct efficient, context-aware reasoning paths [README.md:33]().
*   **Benefits**: Improves reasoning quality and reduces computational costs, enabling scalable and adaptable multi-agent cooperation in complex tasks [README.md:33]().
*   **Research**: The concept is detailed in the paper "Multi-Agent Collaboration via Evolving Orchestration" [README.md:31, 33]().

Sources:
- [README.md:31-33]()
- [README-zh.md:31-33]()

## IER

**IER** stands for "Iterative Experience Refinement." It is a novel method where instructor and assistant agents enhance shortcut-oriented experiences to efficiently adapt to new tasks.

*   **Process**: Encompasses experience acquisition, utilization, propagation, and elimination across a series of tasks, making the process shorter and more efficient [README.md:49]().
*   **Research**: Introduced in a preprint paper available at `https://arxiv.org/abs/2405.04219` [README.md:49]().

Sources:
- [README.md:49]()
- [README-zh.md:48]()

## ECL

**ECL** stands for "Experiential Co-Learning." It is an innovative approach where instructor and assistant agents accumulate shortcut-oriented experiences to effectively solve new tasks, reducing repetitive errors and enhancing efficiency.

*   **Research**: Detailed in a preprint paper at `https://arxiv.org/abs/2312.17025` [README.md:56]().
*   **Integration**: Integrated into ChatDev, with a guide available in the wiki [README.md:54-55]().

Sources:
- [README.md:54-56]()
- [README-zh.md:53-55]()

## uv/uvx

`uv` is a fast Python package installer and resolver, used as the primary package manager for ChatDev's backend dependencies. `uvx` is its execution command.

*   **Installation**: Backend dependencies are managed by `uv sync` [README-zh.md:113]().
*   **Execution**: `uv run python server_main.py` is used to start the backend server [README-zh.md:137]().
*   **Benefits**: Offers significant speed improvements over traditional Python package managers like `pip`.

Sources:
- [README-zh.md:113]()
- [README-zh.md:137]()

## ruff

`ruff` is an extremely fast Python linter and formatter. It is used in the ChatDev project to enforce code style and identify potential issues, contributing to code quality and maintainability.

*   **Purpose**: Ensures consistent code formatting and adherence to best practices across the codebase.
*   **Integration**: Likely part of the developer workflow and CI/CD pipelines for automated code quality checks.

Sources:
- `pyproject.toml` (not provided in full, but implied by common Python project tooling)