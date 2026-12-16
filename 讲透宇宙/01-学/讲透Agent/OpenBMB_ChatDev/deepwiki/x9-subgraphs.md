<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Subgraphs · fetched 2026-11-13 -->

# Subgraphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yaml_instance/demo_sub_graph.yaml](yaml_instance/demo_sub_graph.yaml)
- [yaml_instance/demo_sub_graph_path.yaml](yaml_instance/demo_sub_graph_path.yaml)
- [yaml_instance/subgraphs/article_discuss.yaml](yaml_instance/subgraphs/article_discuss.yaml)
- [yaml_instance/subgraphs/react_agent.yaml](yaml_instance/subgraphs/react_agent.yaml)
- [yaml_instance/subgraphs/reflexion_loop.yaml](yaml_instance/subgraphs/reflexion_loop.yaml)

</details>



Subgraphs in ChatDev 2.0 provide a powerful mechanism for encapsulating and reusing complex workflow logic. They allow developers to define a self-contained graph of nodes and edges within a larger workflow, promoting modularity and readability. This page details the `subgraph_loader` and `subgraph_executor`, explains how subgraph templates like `react_agent`, `reflexion_loop`, and `article_discuss` are structured, and covers the resolution of subgraph paths.

## Subgraph Definition and Usage

A subgraph is essentially a complete workflow defined within a `subgraph` node's configuration. It can be defined inline or loaded from a separate YAML file. This allows for the creation of reusable components that can be integrated into various parent workflows.

### Inline Subgraphs

An inline subgraph is defined directly within the `config` block of a `subgraph` node. The `type` field within the subgraph's config is set to `config`, and the nested `config` field contains the full graph definition, including `id`, `description`, `nodes`, and `edges`.

For example, `yaml_instance/demo_sub_graph.yaml` demonstrates an inline subgraph named `paper_critique` [yaml_instance/demo_sub_graph.yaml:27-53](). This subgraph contains a single agent node (`B1`) responsible for providing article revision suggestions.

```yaml
  - id: B
    type: subgraph
    config:
      type: config
      config:
        id: paper_critique
        description: Article revision suggestions
        is_majority_voting: false
        nodes:
        - id: B1
          type: agent
          config:
            provider: openai
            base_url: ${BASE_URL}
            api_key: ${API_KEY}
            name: gpt-4o
            role: 'You are an editor, skilled at providing article revision suggestions.
              Please provide specific revision suggestions based on the article provided by the user, covering content, structure, and language.
              The main requirement is that the writing should be beautiful.
              '
            params:
              temperature: 0.1
              max_tokens: 4000
        edges: []
```
Sources: [yaml_instance/demo_sub_graph.yaml:27-53]()

### File-based Subgraphs

Subgraphs can also be loaded from external YAML files, promoting better organization and reuse across multiple parent workflows. In this case, the `type` field within the subgraph's config is set to `file`, and the `config` field specifies the `path` to the subgraph's YAML file.

The `yaml_instance/demo_sub_graph_path.yaml` workflow illustrates this by loading the `article_discuss.yaml` subgraph [yaml_instance/demo_sub_graph_path.yaml:27-31]().

```yaml
  - id: B
    type: subgraph
    config:
      type: file
      config:
        path: "subgraphs/article_discuss.yaml"
```
Sources: [yaml_instance/demo_sub_graph_path.yaml:27-31]()

The `path` is resolved relative to the current working directory or a predefined subgraph directory.

## Subgraph Templates

ChatDev 2.0 includes several pre-defined subgraph templates in the `yaml_instance/subgraphs/` directory, showcasing common multi-agent patterns.

### `react_agent.yaml`

The `react_agent.yaml` subgraph implements a ReAct (Reasoning and Acting) control loop [yaml_instance/subgraphs/react_agent.yaml:4-5](). This pattern is crucial for agents that need to dynamically decide whether to use tools or provide a final answer.

**Diagram: ReAct Agent Subgraph Flow**
```mermaid
graph TD
    subgraph "ReAct Agent Subgraph"
        A["ReAct Brain (agent)"] -->|Action, ActionInput| B["Tool Executor (agent)"]
        B -->|Observation| A
        A -->|Final Answer| C["ReAct Answer Synthesizer (agent)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [yaml_instance/subgraphs/react_agent.yaml:90-115]()

*   **ReAct Brain (`ReAct Brain`)**: This agent acts as the controller. It generates thoughts, decides whether to call a tool (`Action: <tool_name>`), or provides a final answer (`Action: FINAL`). It uses a specific output format including `Thought`, `Action`, `ActionInput`, and `Control` [yaml_instance/subgraphs/react_agent.yaml:29-33]().
*   **Tool Executor (`Tool Executor`)**: This agent receives instructions from the `ReAct Brain`. If an `Action` corresponds to a defined tool (e.g., `web_search`, `execute_code`), it executes the tool and returns an `Observation` [yaml_instance/subgraphs/react_agent.yaml:48-56](). Otherwise, it indicates "No tool needed".
*   **ReAct Answer Synthesizer (`ReAct Answer Synthesizer`)**: This agent processes the `Final Answer` from the `ReAct Brain` and any relevant `Observation` to produce a clean, user-friendly response [yaml_instance/subgraphs/react_agent.yaml:83-85]().

The edges define the control flow:
*   `ReAct Brain` to `Tool Executor`: Triggered when the `ReAct Brain` decides to call a tool (condition: `none: [FINAL]`) [yaml_instance/subgraphs/react_agent.yaml:90-101]().
*   `Tool Executor` to `ReAct Brain`: Always triggered after tool execution, returning the `Observation` to the `ReAct Brain` [yaml_instance/subgraphs/react_agent.yaml:102-104]().
*   `ReAct Brain` to `ReAct Answer Synthesizer`: Triggered when the `ReAct Brain` determines it has a `FINAL` answer [yaml_instance/subgraphs/react_agent.yaml:106-115]().

Sources: [yaml_instance/subgraphs/react_agent.yaml]()

### `reflexion_loop.yaml`

The `reflexion_loop.yaml` subgraph implements a Reflexion pattern, enabling agents to learn from past experiences and refine their strategies [yaml_instance/subgraphs/reflexion_loop.yaml:4-5](). It involves an actor, an evaluator, and a self-reflection mechanism.

**Diagram: Reflexion Loop Subgraph Flow**
```mermaid
graph TD
    subgraph "Reflexion Loop Subgraph"
        A[Task (passthrough)] --> B[Reflexion Actor (agent)]
        A --> C[Reflexion Evaluator (agent)]
        B --> C
        C --> D[Self Reflection Writer (agent)]
        D --> B
        B --> E[Final Synthesizer (agent)]
        C --> E
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [yaml_instance/subgraphs/reflexion_loop.yaml:104-128]()

*   **Task (`Task`)**: A `passthrough` node that initiates the loop, carrying the initial task [yaml_instance/subgraphs/reflexion_loop.yaml:104-109]().
*   **Reflexion Actor (`Reflexion Actor`)**: Generates a strategy draft based on the task and relevant memories from the `reflexion_blackboard` [yaml_instance/subgraphs/reflexion_loop.yaml:21-43]().
*   **Reflexion Evaluator (`Reflexion Evaluator`)**: Evaluates the Actor's draft against the task objectives, provides a score, reasons for failure/highlights, and a `Verdict` (CONTINUE or STOP) [yaml_instance/subgraphs/reflexion_loop.yaml:45-65]().
*   **Self Reflection Writer (`Self Reflection Writer`)**: Converts the Evaluator's results and Actor's draft into a structured JSON experience, which is then written back to the `reflexion_blackboard` memory [yaml_instance/subgraphs/reflexion_loop.yaml:67-86]().
*   **Final Synthesizer (`Final Synthesizer`)**: Consolidates the final answer once the `Reflexion Evaluator` issues a `STOP` verdict [yaml_instance/subgraphs/reflexion_loop.yaml:89-102]().

The loop continues as long as the `Reflexion Evaluator` returns `Verdict: CONTINUE`. When `Verdict: STOP` is returned, the process moves to the `Final Synthesizer`.

Sources: [yaml_instance/subgraphs/reflexion_loop.yaml]()

### `article_discuss.yaml`

The `article_discuss.yaml` subgraph demonstrates a multi-agent discussion pattern for generating revision suggestions for an article [yaml_instance/subgraphs/article_discuss.yaml:4-5](). It involves multiple specialized "writer" agents and a central "editor" agent.

**Diagram: Article Discuss Subgraph Flow**
```mermaid
graph TD
    subgraph "Article Discuss Subgraph"
        A["Romanticism Writer (agent)"] --> D["Editor (agent)"]
        B["Realism Writer (agent)"] --> D
        C["Magical Realism Writer (agent)"] --> D
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [yaml_instance/subgraphs/article_discuss.yaml:73-78]()

*   **Romanticism Writer (`Romanticism Writer`)**: Provides revision suggestions from a Romanticism perspective [yaml_instance/subgraphs/article_discuss.yaml:12-26]().
*   **Realism Writer (`Realism Writer`)**: Provides revision suggestions from a Realism perspective [yaml_instance/subgraphs/article_discuss.yaml:27-41]().
*   **Magical Realism Writer (`Magical Realism Writer`)**: Provides revision suggestions from a Magical Realism perspective [yaml_instance/subgraphs/article_discuss.yaml:42-56]().
*   **Editor (`Editor`)**: Synthesizes suggestions from the different writers and proposes practical revision plans [yaml_instance/subgraphs/article_discuss.yaml:57-71]().

All specialized writers feed their suggestions to the `Editor` for consolidation.

Sources: [yaml_instance/subgraphs/article_discuss.yaml]()

## Subgraph Path Resolution

When a subgraph is loaded from a file (e.g., `type: file`, `path: "subgraphs/article_discuss.yaml"`), the system needs to resolve the `path` to the actual file. This resolution typically involves looking in a predefined directory for subgraphs, such as `yaml_instance/subgraphs/`. The `subgraph_loader` component is responsible for this process, ensuring that the correct YAML file is found and parsed into a `GraphDefinition` object.

The `subgraph_executor` then takes this `GraphDefinition` and executes it as a nested workflow within the context of the parent graph. This allows for seamless integration of modular workflow components.

Sources: [yaml_instance/demo_sub_graph_path.yaml:27-31]()

---

