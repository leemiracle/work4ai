<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Edges, Conditions and Processors · fetched 2026-11-19 -->

# Edges, Conditions and Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/en/execution_logic.md](docs/user_guide/en/execution_logic.md)
- [docs/user_guide/en/workflow_authoring.md](docs/user_guide/en/workflow_authoring.md)
- [entity/configs/__init__.py](entity/configs/__init__.py)
- [entity/configs/node/loop_timer.py](entity/configs/node/loop_timer.py)
- [entity/configs/node/memory.py](entity/configs/node/memory.py)
- [runtime/node/agent/memory/builtin_stores.py](runtime/node/agent/memory/builtin_stores.py)
- [runtime/node/builtin_nodes.py](runtime/node/builtin_nodes.py)
- [runtime/node/executor/loop_timer_executor.py](runtime/node/executor/loop_timer_executor.py)
- [yaml_instance/demo_loop_timer.yaml](yaml_instance/demo_loop_timer.yaml)

</details>



This page details the configuration and runtime behavior of edges in ChatDev workflows, focusing on how conditions and processors influence message flow and execution. It covers the `EdgeConfig` schema, the semantics of `carry_data` and `keep_message`, and the extensibility for custom edge functions.

## Edge Configuration Schema

Edges define the connections and data flow between nodes in a workflow graph. Their behavior is configured using the `EdgeConfig` dataclass [entity/configs/edge/edge.py]().

### Edge Properties

The `EdgeConfig` includes several key properties:

*   `from`: The ID of the source node.
*   `to`: The ID of the target node.
*   `trigger`: A boolean indicating if the edge participates in topological sort. If `true` (default), the target node waits for the source node's completion. If `false`, the edge is only used for data transfer and does not enforce execution order [docs/user_guide/en/execution_logic.md:157-163]().
*   `condition`: Specifies a condition that must be met for messages to traverse the edge.
*   `carry_data`: A boolean indicating whether the messages from the source node should be carried over to the target node.
*   `keep_message`: A boolean indicating whether the original message from the source node should be kept when a processor is applied.
*   `process`: Specifies a processor function to modify messages as they traverse the edge.

An example of an edge definition can be seen in `yaml_instance/demo_loop_timer.yaml`:
```yaml
    - from: Loop Gate
      to: Writer
      trigger: true
      condition: 'true'
      carry_data: true
      keep_message: false
      process: null
```
This edge from `Loop Gate` to `Writer` is a `trigger` edge, always active (`condition: 'true'`), carries data, but does not keep the original message if a processor were applied (though `process` is `null` here).

Sources:
* [yaml_instance/demo_loop_timer.yaml:63-80]()
* [entity/configs/__init__.py:35]()
* [docs/user_guide/en/execution_logic.md:157-163]()

## Edge Conditions

Edge conditions determine whether messages are allowed to flow along an edge. If a condition is not met, the messages are blocked, and the target node may not be triggered.

### Built-in Condition Types

The system supports several built-in condition types, defined by `EdgeConditionConfig` [entity/configs/edge/edge_condition.py]() and its subclasses:

*   **`true` (default)**: Always allows messages to pass. This is the default behavior if no condition is specified [docs/user_guide/en/execution_logic.md:168-169]().
*   **`keyword`**: Checks if the upstream output contains or excludes specific keywords [docs/user_guide/en/execution_logic.md:170](). This is configured via `KeywordEdgeConditionConfig` [entity/configs/edge/edge_condition.py:20-49]().
    *   `contains`: A list of keywords, all of which must be present for the condition to be true.
    *   `none`: A list of keywords, none of which must be present for the condition to be true.
    *   `case_sensitive`: A boolean indicating whether keyword matching should be case-sensitive.
*   **`function`**: Invokes a custom Python function to evaluate the condition [docs/user_guide/en/execution_logic.md:171](). This is configured via `FunctionEdgeConditionConfig` [entity/configs/edge/edge_condition.py:52-66]().
    *   `name`: The name of the function to call.
    *   `args`: A dictionary of arguments to pass to the function.

### Example: Keyword Condition

A common use case for keyword conditions is to control loops based on agent responses, as seen in `docs/user_guide/en/workflow_authoring.md`:
```yaml
    - from: Human Reviewer
      to: Article Writer
      condition:
        type: keyword
        config:
          none:
            - ACCEPT
          case_sensitive: false
```
This edge will only activate if the `Human Reviewer`'s output does *not* contain the word "ACCEPT" (case-insensitive), allowing the `Article Writer` to continue refining the article.

Sources:
* [entity/configs/__init__.py:5]()
* [entity/configs/edge/edge_condition.py]()
* [docs/user_guide/en/workflow_authoring.md:45-52]()
* [docs/user_guide/en/execution_logic.md:168-171]()

## Edge Processors

Edge processors allow for modification of messages as they pass through an edge. This can be used for filtering, transforming, or enriching the data before it reaches the target node.

### Built-in Processor Types

The system supports several built-in processor types, defined by `EdgeProcessorConfig` [entity/configs/edge/edge_processor.py]() and its subclasses:

*   **`regex`**: Applies a regular expression to the message content. Configured via `RegexEdgeProcessorConfig` [entity/configs/edge/edge_processor.py:20-34]().
    *   `pattern`: The regular expression pattern to match.
    *   `replace`: The string to replace matched patterns with.
*   **`function`**: Invokes a custom Python function to process the message. Configured via `FunctionEdgeProcessorConfig` [entity/configs/edge/edge_processor.py:37-51]().
    *   `name`: The name of the function to call.
    *   `args`: A dictionary of arguments to pass to the function.

Sources:
* [entity/configs/__init__.py:6]()
* [entity/configs/edge/edge_processor.py]()

## `carry_data` and `keep_message` Semantics

These two boolean flags control how messages are handled when traversing an edge, especially in conjunction with processors.

*   **`carry_data`**: If `true`, the messages from the source node are passed to the target node. If `false`, no messages are passed, regardless of conditions or processors. This is useful for trigger-only edges where the content of the message is not relevant to the downstream node.
*   **`keep_message`**: This flag is relevant when a `process` is defined on the edge.
    *   If `true`, the original message from the source node is kept *in addition to* any output generated by the processor.
    *   If `false`, only the output of the processor (if any) is passed to the target node, and the original message is discarded.

In `yaml_instance/demo_loop_timer.yaml`, the edge from `Loop Gate` to `Writer` has `carry_data: true` and `keep_message: false` [yaml_instance/demo_loop_timer.yaml:78-79](). This means that if a processor were defined, only the processed output would be sent to the `Writer`, not the original message from `Loop Gate`.

Sources:
* [yaml_instance/demo_loop_timer.yaml:78-79]()

## Custom Edge Functions

For more complex logic, custom Python functions can be used for both conditions and processors. These functions are typically defined in the `functions/edge` directory (though the specific path is not provided in the given files, it's a common pattern for extensibility).

### Custom Condition Function

A custom condition function would receive the message content and potentially other context, returning a boolean indicating whether the condition is met.

```python
# Example of a custom condition function (conceptual)
# functions/edge/my_conditions.py
def check_sentiment(message_content: str, threshold: float) -> bool:
    # Placeholder: integrate with a sentiment analysis library
    sentiment_score = analyze_sentiment(message_content)
    return sentiment_score > threshold
```

This function would then be referenced in the workflow YAML:
```yaml
      condition:
        type: function
        config:
          name: check_sentiment
          args:
            threshold: 0.7
```

### Custom Processor Function

A custom processor function would receive the message content and return the modified content or a new message.

```python
# Example of a custom processor function (conceptual)
# functions/edge/my_processors.py
def summarize_message(message_content: str, max_length: int) -> str:
    # Placeholder: integrate with a summarization model
    summary = generate_summary(message_content, max_length)
    return summary
```

This function would then be referenced in the workflow YAML:
```yaml
      process:
        type: function
        config:
          name: summarize_message
          args:
            max_length: 100
```

## Loop Timer Node Example

The `loop_timer` node type [entity/configs/node/loop_timer.py]() is a specialized node that leverages edge conditions and internal state to control workflow loops based on time.

### `LoopTimerConfig`

The configuration for a `loop_timer` node is defined by `LoopTimerConfig` [entity/configs/node/loop_timer.py:18-21]():

*   `max_duration`: The maximum duration for the loop.
*   `duration_unit`: The unit of time (`seconds`, `minutes`, `hours`).
*   `reset_on_emit`: If `true`, the timer resets after emitting an output.
*   `message`: An optional message to emit when the time limit is reached.
*   `passthrough`: If `true`, the node acts as a "terminal gate," passing inputs through until the limit is reached, then emitting its message, and finally becoming transparent. If `false` (standard mode), it suppresses input until the limit, then emits its message [runtime/node/executor/loop_timer_executor.py:15-21]().

### `LoopTimerNodeExecutor`

The `LoopTimerNodeExecutor` [runtime/node/executor/loop_timer_executor.py:12-148]() manages the timer state and determines when to release messages.

**Title: LoopTimer Node Execution Flow**
```mermaid
graph TD
    A[Start LoopTimerNodeExecutor.execute] --> B{Node Config Valid?}
    B -- No --> C[Raise ValueError]
    B -- Yes --> D[Get/Initialize Timer State]
    D --> E[Calculate Elapsed Time]
    E --> F[Convert max_duration to seconds]
    F --> G{Time Limit Reached?}

    G -- No --> H{Passthrough Mode?}
    H -- Yes --> I[Log: Forwarding Input]
    I --> J[Return Inputs]
    H -- No --> K[Log: Suppress Downstream]
    K --> L[Return Empty List]

    G -- Yes --> M{Passthrough Mode?}
    M -- Yes --> N{Already Emitted?}
    N -- Yes --> O[Log: Transparent Gate]
    O --> J
    N -- No --> P[Set Emitted=True]
    P --> Q{Reset on Emit?}
    Q -- Yes --> R[Reset Start Time]
    Q -- No --> S[Continue]
    S --> T[Construct Release Message]
    T --> U[Log: Emitting Limit Message]
    U --> V[Return Release Message]

    M -- No --> W{Reset on Emit AND Not Emitted?}
    W -- Yes --> X[Reset Start Time]
    W -- No --> Y[Continue]
    Y --> Z[Set Emitted=True]
    Z --> AA[Construct Release Message]
    AA --> BB[Log: Reached Limit, Releasing Output]
    BB --> V
```

Sources:
* [entity/configs/node/loop_timer.py:18-21]()
* [runtime/node/executor/loop_timer_executor.py:12-148]()
* [runtime/node/executor/loop_timer_executor.py:15-21]()

### Example: `demo_loop_timer.yaml`

The `yaml_instance/demo_loop_timer.yaml` workflow demonstrates a `loop_timer` node named "Loop Gate" [yaml_instance/demo_loop_timer.yaml:52-62]().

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
```
This `loop_timer` node is configured to block messages for 20 seconds. Once the `max_duration` is reached, it emits a message "Time limit reached - loop automatically terminated" and resets its timer. The `passthrough: false` ensures that inputs are suppressed until the limit is reached.

The workflow uses edges to create a loop between `Writer` and `Critic`, with `Loop Gate` acting as a guard:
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
The `Loop Gate` receives input from `Critic`. If the time limit is not reached, it suppresses the message, effectively keeping the `Writer` and `Critic` in a loop. Once the limit is reached, `Loop Gate` emits its message, which can then trigger `Finalizer` and potentially `Writer` again (depending on the specific logic and `carry_data`/`keep_message` settings).

Sources:
* [yaml_instance/demo_loop_timer.yaml:52-62]()
* [yaml_instance/demo_loop_timer.yaml:63-80]()

---

