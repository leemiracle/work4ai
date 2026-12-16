<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · extra page Avalon Task Implementation · fetched 2026-11-19 -->

# Avalon Task Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/assignments/test_avalon.yaml](configs/assignments/test_avalon.yaml)
- [configs/tasks/avalon.yaml](configs/tasks/avalon.yaml)

</details>



This document provides a detailed explanation of how the Avalon task is implemented in AgentBench and how it interacts with agents. The Avalon task is a social deduction game environment designed to evaluate agent capabilities in reasoning about hidden information, deception, and cooperation.

For information about the underlying game rules and mechanics, see [3.1.1 Avalon Game Engine]().

## AvalonBench Class Overview

The `AvalonBench` class is the main implementation of the Avalon task, defined as a subclass of the AgentBench `Task` interface. This class orchestrates the game flow, agent interactions, and evaluation metrics.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +get_indices()
        +start_sample()
        +calculate_overall()
    }
    
    class AvalonBench {
        -num_players: int
        -agent_list: List[str]
        -discussion: bool
        -data_file: str
        -data: List[Tuple[dict, set]]
        +get_indices()
        +start_sample()
        +calculate_overall()
    }

    Task <|-- AvalonBench
    AvalonBench --> "AvalonGameEnvironment" : "manages game state"
    AvalonBench --> "AvalonScoring" : "calculates metrics"
    AvalonBench --> "AGENT_FINDER" : "instantiates agents"
    AvalonBench --> "SessionWrapper" : "proxies interactions"
```

Sources: [src/server/tasks/avalon/task.py:28-45](), [src/server/tasks/avalon/task.py:23-26]()

## Core Components and Data Flow

The Avalon task implementation integrates multiple components that work together to create the game environment and evaluate agent performance.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        AB["AvalonBench"]
        AGE["AvalonGameEnvironment"]
        SW["SessionWrapper"]
        AF["AGENT_FINDER"]
        AS["AvalonScoring"]
    end

    subgraph "Natural Language / Logic Space"
        GameRules["Game Rules & Turn Logic"]
        AgentLogic["Agent Decision Making"]
        Metrics["Win Rate & Deduction Accuracy"]
    end

    AB -- "instantiates" --> AGE
    AB -- "uses" --> AF
    AF -- "returns" --> Naive["find_naive_agent"]
    AF -- "returns" --> LLM["LLMAgentWithDiscussion"]
    
    AB -- "wraps" --> SW
    SW -- "interacts with" --> AgentLogic
    
    AGE -- "enforces" --> GameRules
    AB -- "evaluates via" --> AS
    AS -- "outputs" --> Metrics
```

Sources: [src/server/tasks/avalon/task.py:10-18](), [src/server/tasks/avalon/task.py:23-26]()

## Task Initialization and Configuration

The `AvalonBench` class is initialized with several key parameters typically defined in YAML configuration files such as `configs/tasks/avalon.yaml`.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `num_players` | `int` | Total players in the session (default: 5) |
| `agent_list` | `List[str]` | Types of agents per slot (e.g., `["llm", "naive", "naive"...]`) |
| `discussion` | `bool` | Whether to allow multi-agent discussion phases |
| `data_file` | `str` | Path to the JSON data file containing game presets |

The `data_file` is loaded during `__init__`, and `get_indices` returns the range of samples available in that file.

Sources: [src/server/tasks/avalon/task.py:29-44](), [src/server/tasks/avalon/task.py:46-47](), [configs/tasks/avalon.yaml:1-18]()

## Game Execution Flow

The `start_sample` method drives the execution of each game scenario. It initializes the `AvalonGameEnvironment` from presets and manages the transition between game phases.

```mermaid
sequenceDiagram
    participant AB as AvalonBench
    participant GE as AvalonGameEnvironment
    participant P as Player Agents (LLM/Naive)
    
    AB->>GE: from_presets(data)
    Note over AB, P: Initialize Agents via AGENT_FINDER
    
    loop Until Game Over
        AB->>GE: get_phase()
        alt Phase 0: Team Selection
            AB->>P: propose_team()
            P-->>AB: team_list
            AB->>GE: choose_quest_team(team)
        else Phase 1: Team Voting
            AB->>P: vote_on_team()
            P-->>AB: votes
            AB->>GE: gather_team_votes(votes)
        else Phase 2: Quest Voting
            AB->>P: vote_on_mission()
            P-->>AB: mission_votes
            AB->>GE: gather_quest_votes(mission_votes)
        else Phase 3: Assassination
            AB->>P: assassinate()
            P-->>AB: target_id
            AB->>GE: choose_assassination_target(target_id)
        end
    end
    
    AB->>P: get_believed_sides()
    AB->>AB: calculate_overall()
```

Sources: [src/server/tasks/avalon/task.py:73-287]()

## Agent Integration and Session Management

The Avalon task supports a mix of LLM and Naive (rule-based) agents. 

### Agent Mapping
The `AGENT_FINDER` dictionary maps string identifiers to agent classes:
- `naive`: Maps to `find_naive_agent`, which returns rule-based logic.
- `llm`: Maps to `LLMAgentWithDiscussion`, which uses the LLM via the session.

### Session Wrapper
To maintain a consistent interface, the task uses a `SessionWrapper`.
- For the LLM agent, the actual `Session` provided by the framework is wrapped.
- For Naive agents, a `FakeSession` is used to satisfy the interface without making external calls.

The task enforces a constraint: **Only at most one LLM agent is allowed** per game instance in the current implementation.

Sources: [src/server/tasks/avalon/task.py:23-26](), [src/server/tasks/avalon/task.py:84-91](), [src/server/tasks/avalon/task.py:104-122]()

## Scoring and Evaluation

The task evaluates agent performance using two primary metrics calculated in `calculate_overall`:

1.  **Win Rate**: Percentage of games where the LLM agent's side (Good or Evil) successfully achieved their victory condition.
2.  **Deduction Accuracy**: A metric provided by `AvalonScoring.deduction_acc` that measures how well the agent identified the hidden roles of other players at the end of the game.

```python
# Metric calculation logic in calculate_overall
for result in results:
    if result.status == SampleStatus.COMPLETED:
        llm_idx = result.result['llm_idx']
        if result.result[f'Player_{llm_idx}_wins']:
            win_counter += 1
        deduc_acc += result.result[f'Player_{llm_idx}_deduc_acc']
        valid_games += 1
```

Sources: [src/server/tasks/avalon/task.py:48-68](), [src/server/tasks/avalon/task.py:280-287]()

## YAML Configuration Examples

Tasks are configured in `configs/tasks/avalon.yaml`. These configurations define the environment parameters and the composition of the player group.

### Single LLM Agent Configuration
This configuration sets up one LLM agent against four naive rule-based agents.
```yaml
avalon-dev-single:
  parameters:
    name: "AvalonBench-dev-single"
    data_file: "data/avalon/dev.json"
    agent_list: ["llm", "naive", "naive", "naive", "naive"]
```

### Assignment Configuration
To run the task, an assignment file (e.g., `configs/assignments/test_avalon.yaml`) links a specific model to the task definition.
```yaml
assignments:
  - agent:
      - gpt-3.5-turbo-0613
    task:
      - avalon-dev-single
```

Sources: [configs/tasks/avalon.yaml:14-18](), [configs/assignments/test_avalon.yaml:9-13]()

---

