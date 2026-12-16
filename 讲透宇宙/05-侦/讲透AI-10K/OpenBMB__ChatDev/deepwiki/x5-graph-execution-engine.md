<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Graph Execution Engine · fetched 2026-11-19 -->

# Graph Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/en/execution_logic.md](docs/user_guide/en/execution_logic.md)
- [docs/user_guide/en/workflow_authoring.md](docs/user_guide/en/workflow_authoring.md)
- [entity/configs/node/loop_timer.py](entity/configs/node/loop_timer.py)
- [runtime/node/builtin_nodes.py](runtime/node/builtin_nodes.py)
- [runtime/node/executor/loop_timer_executor.py](runtime/node/executor/loop_timer_executor.py)
- [yaml_instance/demo_dynamic.yaml](yaml_instance/demo_dynamic.yaml)
- [yaml_instance/demo_dynamic_tree.yaml](yaml_instance/demo_dynamic_tree.yaml)
- [yaml_instance/demo_loop_timer.yaml](yaml_instance/demo_loop_timer.yaml)
- [yaml_instance/demo_majority_voting.yaml](yaml_instance/demo_majority_voting.yaml)

</details>



The Graph Execution Engine is responsible for orchestrating the execution of workflows defined as directed graphs. It handles topology building, manages the flow of messages between nodes, detects and executes loops, and supports advanced features like majority voting and dynamic execution. This engine ensures that complex multi-agent interactions are executed efficiently and correctly according to the workflow definition.

## Topology Building and Execution Flow

The execution engine supports two primary graph structures: Directed Acyclic Graphs (DAGs) and Cyclic Directed Graphs. It automatically detects the graph type and applies the appropriate execution strategy [docs/user_guide/en/execution_logic.md:9-14]().

### DAG Execution
For workflows without cycles, the engine uses a standard DAG scheduling approach:
1.  **Build predecessor/successor relationships**: Edge definitions are parsed to establish `predecessors` and `successors` lists for each node [docs/user_guide/en/execution_logic.md:21]().
2.  **Calculate in-degrees**: The number of predecessors for each node is counted [docs/user_guide/en/execution_logic.md:22]().
3.  **Topological sort**: Nodes with an in-degree of 0 are placed in the first layer. After execution, the in-degrees of their successors are decremented. Nodes whose in-degree becomes 0 then enter the next layer [docs/user_guide/en/execution_logic.md:23-24]().
4.  **Parallel layer execution**: Nodes within the same layer have no dependencies and can execute concurrently [docs/user_guide/en/execution_logic.md:25]().

#### DAG Execution Flow Diagram
```mermaid
flowchart LR
    subgraph Layer1["Execution Layer 1"]
        A["Node A"]
        B["Node B"]
    end
    subgraph Layer2["Execution Layer 2"]
        C["Node C"]
    end
    subgraph Layer3["Execution Layer 3"]
        D["Node D"]
    end
    A --> C
    B --> C
    C --> D
```
Sources: [docs/user_guide/en/execution_logic.md:28-42]()

### Cyclic Graph Execution
When cycles are present, the engine employs a more sophisticated strategy:

#### Tarjan's Strongly Connected Components Detection
The engine first uses **Tarjan's algorithm** to detect all Strongly Connected Components (SCCs) in the graph. This algorithm identifies cycles in O(|V|+|E|) time complexity using depth-first search. An SCC with more than one node indicates a cycle [docs/user_guide/en/execution_logic.md:46-50]().

#### Super Node Construction
Each detected cycle is abstracted into a "Super Node". All nodes within the cycle are encapsulated, and dependencies between super nodes are derived from cross-cycle edges. The resulting graph of super nodes is guaranteed to be a DAG, allowing for topological sorting [docs/user_guide/en/execution_logic.md:54-60]().

#### Super Node Abstraction Diagram
```mermaid
flowchart TB
    subgraph Original["Original Graph"]
        direction TB
        A1["A"] --> B1["B"]
        B1 --> C1["C"]
        C1 --> B1
        C1 --> D1["D"]
    end
    
    subgraph Abstracted["Super Node Graph"]
        direction TB
        A2["Node A"] --> S1["Super Node<br/>(B, C cycle)"]
        S1 --> D2["Node D"]
    end
    
    Original -.->|"Abstract"| Abstracted
```
Sources: [docs/user_guide/en/execution_logic.md:61-77]()

#### Recursive Cycle Execution Strategy
For cycle super nodes, a recursive execution strategy is used [docs/user_guide/en/execution_logic.md:80]():
1.  **Unique Initial Node Identification**: The uniquely triggered entry node within the cycle is identified. This node must be triggered by an external predecessor via a condition-satisfying edge, and exactly one such node must exist [docs/user_guide/en/execution_logic.md:83-86]().
2.  **Build Scoped Subgraph**: All incoming edges to the initial node are logically removed within the cycle's scope. This breaks the outer cycle boundary, allowing detection of only nested cycles [docs/user_guide/en/execution_logic.md:89-92]().
3.  **Nested Cycle Detection**: Tarjan's algorithm is reapplied to the subgraph to find nested cycles [docs/user_guide/en/execution_logic.md:95-96]().
4.  **Inner Super Node Construction and Topological Sort**: If nested cycles are found, they are abstracted into super nodes, and a topological sort is performed on this inner super node graph. If no nested cycles, a direct DAG topological sort is done [docs/user_guide/en/execution_logic.md:99-104]().
5.  **Layered Execution**: Execution proceeds according to the topological order. Regular nodes execute after trigger checks, while inner cycle super nodes recursively invoke steps 1-6 [docs/user_guide/en/execution_logic.md:107-111]().
6.  **Exit Condition Check**: After each round of in-cycle execution, the system checks for exit conditions:
    *   An exit edge to an out-of-cycle node is triggered [docs/user_guide/en/execution_logic.md:115]().
    *   A maximum iteration limit (default 100) is reached [docs/user_guide/en/execution_logic.md:116]().
    *   A `loop_timer` node within the cycle reaches its configured time limit [docs/user_guide/en/execution_logic.md:117]().
    *   The initial node is not re-triggered by in-cycle predecessors, leading to natural termination [docs/user_guide/en/execution_logic.md:118]().
    If no conditions are met, the cycle continues to the next iteration [docs/user_guide/en/execution_logic.md:120]().

#### Cycle Execution Flowchart
```mermaid
flowchart TB
    A["Cycle super node scheduled"] --> B["Identify uniquely triggered initial node"]
    B --> C{"Valid initial node?"}
    C -->|"None"| D["Skip this cycle"]
    C -->|"Multiple"| E["Report configuration error"]
    C -->|"Unique"| F["Build scoped subgraph<br/>Remove initial node's incoming edges"]
    
    F --> G["Tarjan algorithm: detect nested cycles"]
    G --> H{"Inner nested cycles exist?"}
    
    H -->|"No"| I["DAG topological sort"]
    H -->|"Yes"| J["Build inner super nodes<br/>Topological sort"]
    
    I --> K["Layered execution"]
    J --> K
    
    K --> L["Execute regular nodes"]
    K --> M["Recursively execute inner cycles"]
    
    L --> N{"Check exit conditions"}
    M --> N
    
    N -->|"Exit edge triggered"| O["Exit cycle"]
    N -->|"Max iterations reached"| O
    N -->|"Initial node not re-triggered"| O
    N -->|"Continue iteration"| F
```
Sources: [docs/user_guide/en/execution_logic.md:124-151]()

## Start and End Nodes

Workflows define `start` and `end` nodes within the `graph` configuration [docs/user_guide/en/workflow_authoring.md:24-27](). The system initiates execution with nodes listed in `start`. The `end` nodes signify the completion points of the workflow.

## Message Passing

Messages are passed between nodes via edges. Each edge can have a `trigger` attribute and a `condition` [docs/user_guide/en/execution_logic.md:156-157]().
*   **Trigger**: If `true` (default), the edge participates in topological sort, and the target node waits for the source node's completion. If `false`, it's only for data transfer [docs/user_guide/en/execution_logic.md:159-162]().
*   **Condition**: Determines if data flows along the edge. Conditions can be `true` (always transfer), `keyword` (check for keywords in upstream output), or `function` (invoke a custom function) [docs/user_guide/en/execution_logic.md:165-171](). The target node is triggered only when the condition is met [docs/user_guide/en/execution_logic.md:173-174]().

## Cycle Detection and Loop Execution

As detailed in the "Cyclic Graph Execution Flow" section, the engine uses Tarjan's algorithm to detect cycles and abstracts them into super nodes for recursive execution.

A specific node type, `loop_timer`, is designed to manage loop duration. The `LoopTimerNodeExecutor` [runtime/node/executor/loop_timer_executor.py:12]() tracks elapsed time and emits an output only after a configured `max_duration` is reached [runtime/node/executor/loop_timer_executor.py:26-27](). It supports two modes:
1.  **Standard Mode (`passthrough=False`)**: Suppresses input until the time limit, then emits a message [runtime/node/executor/loop_timer_executor.py:16]().
2.  **Terminal Gate Mode (`passthrough=True`)**: Passes input through until the limit, then emits a configured message, and subsequently passes all messages through [runtime/node/executor/loop_timer_executor.py:17-20]().

The `LoopTimerConfig` [entity/configs/node/loop_timer.py:18]() defines parameters like `max_duration`, `duration_unit` (seconds, minutes, hours), `reset_on_emit`, `message`, and `passthrough` [entity/configs/node/loop_timer.py:21-26]().

An example of `loop_timer` usage can be seen in `yaml_instance/demo_loop_timer.yaml` [yaml_instance/demo_loop_timer.yaml:52-62]().

### Loop Timer Node Diagram
```mermaid
graph TD
    subgraph LoopTimerNode["LoopTimerNodeExecutor"]
        direction LR
        Input[("Input Messages")] --> CheckTimeLimit{"Check Time Limit Reached?"}
        CheckTimeLimit -- "No (elapsed < max_duration)" --> Suppress[("Suppress Output")]
        CheckTimeLimit -- "Yes (elapsed >= max_duration)" --> EmitOutput[("Emit Configured Message")]
        EmitOutput --> ResetTimer{{"Reset Timer (if reset_on_emit)"}}
        ResetTimer --> Output[("Output Messages")]
    end

    subgraph PassthroughMode["Passthrough Mode (passthrough=True)"]
        direction LR
        InputP[("Input Messages")] --> CheckTimeLimitP{"Check Time Limit Reached?"}
        CheckTimeLimitP -- "No" --> PassThrough[("Pass Input Through")]
        CheckTimeLimitP -- "Yes, first time" --> EmitMessageP[("Emit Configured Message")]
        CheckTimeLimitP -- "Yes, subsequent" --> PassThroughAfter[("Pass Input Through")]
        PassThrough --> OutputP[("Output Messages")]
        EmitMessageP --> OutputP
        PassThroughAfter --> OutputP
    end

    style Input fill:#fff,stroke:#333,stroke-width:2px
    style Output fill:#fff,stroke:#333,stroke-width:2px
    style InputP fill:#fff,stroke:#333,stroke-width:2px
    style OutputP fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [runtime/node/executor/loop_timer_executor.py:12-148](), [entity/configs/node/loop_timer.py:18-26]()

## Majority Voting

Workflows can be configured to use majority voting by setting `is_majority_voting: true` in the graph definition [yaml_instance/demo_majority_voting.yaml:6](). This feature allows multiple agents to provide responses, and the system then determines a consensus or majority opinion.

An example of majority voting is demonstrated in `yaml_instance/demo_majority_voting.yaml`, where three agents (`A1`, `A2`, `A3`) are configured to respond, and the graph is set to use majority voting [yaml_instance/demo_majority_voting.yaml:6-45]().

## Dynamic Execution

The engine supports dynamic execution patterns, such as `map` and `tree` splits, which allow for parallel processing of messages. This is configured via the `dynamic` field within a node's definition.

For example, `yaml_instance/demo_dynamic.yaml` showcases a dynamic workflow where:
*   Node `Z` (an agent) has `dynamic: type: map` configured, splitting messages for parallel processing [yaml_instance/demo_dynamic.yaml:52-57]().
*   Node `Y` (an agent) has `dynamic: type: tree` configured, allowing for hierarchical aggregation of results [yaml_instance/demo_dynamic.yaml:99-104]().
*   Edges can also specify dynamic behavior, such as the edge from `P` to `Z` with `dynamic: type: map` [yaml_instance/demo_dynamic.yaml:198-202]().

The `demo_dynamic_tree.yaml` further illustrates dynamic tree splitting for processing long texts into chunks for parallel summarization [yaml_instance/demo_dynamic_tree.yaml:1-5]().

### Dynamic Execution Flow Diagram
```mermaid
graph TD
    InputMessage[("Initial Input Message")] --> Splitter{"Dynamic Split (Map/Tree)"}
    
    subgraph MapSplit["Map Split (e.g., Node Z)"]
        direction LR
        Splitter -- "Split into N independent messages" --> ParallelTask1[("Task 1")]
        Splitter --> ParallelTask2[("Task 2")]
        Splitter --> ...
        Splitter --> ParallelTaskN[("Task N")]
        ParallelTask1 --> Aggregator[("Aggregate Results")]
        ParallelTask2 --> Aggregator
        ParallelTaskN --> Aggregator
    end

    subgraph TreeSplit["Tree Split (e.g., Node Y)"]
        direction LR
        Splitter -- "Split into chunks" --> Chunk1[("Chunk 1")]
        Splitter --> Chunk2[("Chunk 2")]
        Splitter --> ...
        Splitter --> ChunkM[("Chunk M")]
        Chunk1 --> SubAgg1[("Sub-Aggregate 1")]
        Chunk2 --> SubAgg1
        ChunkM --> SubAgg2[("Sub-Aggregate 2")]
        SubAgg1 --> FinalAgg[("Final Aggregation")]
        SubAgg2 --> FinalAgg
    end

    Aggregator --> OutputMessage[("Final Output Message")]
    FinalAgg --> OutputMessage

    style InputMessage fill:#fff,stroke:#333,stroke-width:2px
    style OutputMessage fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [yaml_instance/demo_dynamic.yaml:52-57](), [yaml_instance/demo_dynamic.yaml:99-104](), [yaml_instance/demo_dynamic_tree.yaml:1-5]()

---

