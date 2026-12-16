<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/mini-swe-agent · extra page DefaultAgent · fetched 2026-12-02 -->

# DefaultAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/control_flow.md](docs/advanced/control_flow.md)
- [docs/advanced/cookbook.md](docs/advanced/cookbook.md)
- [docs/reference/agents/default.md](docs/reference/agents/default.md)
- [docs/usage/python_bindings.md](docs/usage/python_bindings.md)
- [src/minisweagent/agents/default.py](src/minisweagent/agents/default.py)
- [tests/agents/test_default.py](tests/agents/test_default.py)
- [tests/models/test_test_models.py](tests/models/test_test_models.py)

</details>



This page documents `DefaultAgent`, which implements the core autonomous control loop for `mini-swe-agent` (`[src/minisweagent/agents/default.py:38]`). `DefaultAgent` orchestrates the iterative cycle of querying a `Model`, executing actions via an `Environment`, and feeding observations back into a linear message history until task completion or resource limits are reached.

Sources: `[src/minisweagent/agents/default.py:1-3]`, `[src/minisweagent/agents/default.py:38-46]`, `[src/minisweagent/agents/default.py:88-122]`

---

## Class Overview and Initialization

The `DefaultAgent` class is initialized with a `Model` and `Environment` instance, taking configuration options via `AgentConfig` (`[src/minisweagent/agents/default.py:39-41]`).

```python
def __init__(self, model: Model, env: Environment, *, config_class: type = AgentConfig, **kwargs):
    """See the `AgentConfig` class for permitted keyword arguments."""
    self.config = config_class(**kwargs)
    self.messages: list[dict] = []
    self.model = model
    self.env = env
    self.extra_template_vars = {}
    self.logger = logging.getLogger("agent")
    self.cost = 0.0
    self.n_calls = 0
    self.n_consecutive_format_errors = 0
    self._start_time = time.time()
```

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `config` | `AgentConfig` | Configuration Pydantic model with templates and limits `[src/minisweagent/agents/default.py:19-35]` |
| `messages` | `list[dict]` | Linear message history (system, user, assistant, tool roles) `[src/minisweagent/agents/default.py:42-42]` |
| `model` | `Model` | LLM implementation for generating responses and formatting messages `[src/minisweagent/agents/default.py:43-43]` |
| `env` | `Environment` | Execution environment for running actions `[src/minisweagent/agents/default.py:44-44]` |
| `cost` | `float` | Cumulative cost of API calls for the current run `[src/minisweagent/agents/default.py:47-47]` |
| `n_calls` | `int` | Total number of model queries made in the current run `[src/minisweagent/agents/default.py:48-48]` |
| `n_consecutive_format_errors` | `int` | Tracks consecutive parsing failures to prevent infinite loops `[src/minisweagent/agents/default.py:49-49]` |

Sources: `[src/minisweagent/agents/default.py:38-51]`

---

## Control Loop Architecture

The `DefaultAgent` implements an iterative execution loop where each step queries the LLM and executes returned actions.

### Main Execution Flow Diagram

```mermaid
flowchart TD
    subgraph run[""DefaultAgent.run(task)""]
        direction TB
        A[""Initialize messages<br/>Render system & instance templates""] --> B
        B[""DefaultAgent.step()""] --> C{""Exception?""}
        C -->|InterruptAgentFlow| D[""Add exception messages""]
        C -->|Uncaught Exception| E[""handle_uncaught_exception<br/>Format exit message & re-raise""]
        C -->|No| F{""messages[-1].role == 'exit'?""}
        D --> F
        F -->|No| B
        F -->|Yes| G[""Return extra data<br/>(exit_status, submission)""]
        
        subgraph save_logic["Always Save"]
            direction TB
            S[""DefaultAgent.save()""]
        end
        B -.-> S
        D -.-> S
        E -.-> S
    end

    subgraph step[""DefaultAgent.step()""]
        direction TB
        S1[""DefaultAgent.query()""] --> S2[""DefaultAgent.execute_actions(message)""]
    end

    B -.-> step
```

Sources: `[src/minisweagent/agents/default.py:88-122]`, `[docs/advanced/control_flow.md:14-46]`

---

## Core Execution Methods

### run Method
The `run` method initializes conversation templates and runs the `while True` loop calling `step()` (`[src/minisweagent/agents/default.py:88-123]`).

*   **Initialization:** Renders `system_template` and `instance_template` using Jinja2 and adds them to `self.messages` via `model.format_message` (`[src/minisweagent/agents/default.py:92-95]`).
*   **Format Error Handling:** Tracks `n_consecutive_format_errors`. If errors exceed `max_consecutive_format_errors`, forces an exit with `RepeatedFormatError` (`[src/minisweagent/agents/default.py:100-112]`).
*   **Termination:** Breaks when the last message has the role `"exit"` (`[src/minisweagent/agents/default.py:122-123]`).
*   **Persistence:** Calls `self.save()` in a `finally` block after every step (`[src/minisweagent/agents/default.py:120-121]`).

Sources: `[src/minisweagent/agents/default.py:88-125]`

### step Method
The `step` method represents a single iteration of the think-act-observe cycle (`[src/minisweagent/agents/default.py:126-128]`):
```python
def step(self) -> list[dict]:
    """Query the LM, execute actions."""
    return self.execute_actions(self.query())
```
Sources: `[src/minisweagent/agents/default.py:126-128]`

### query Method
The `query` method handles communication with the `Model` provider (`[src/minisweagent/agents/default.py:130-152]`):
1.  **Limit Checks:** Verifies `n_calls`, `cost`, and `wall_time_limit_seconds` against configured thresholds, raising `LimitsExceeded` or `TimeExceeded` (`[src/minisweagent/agents/default.py:132-147]`).
2.  **Model Call:** Passes message history to `self.model.query(self.messages)` (`[src/minisweagent/agents/default.py:149]`).
3.  **Accounting:** Increments `n_calls` and updates `self.cost` (`[src/minisweagent/agents/default.py:148-150]`).

Sources: `[src/minisweagent/agents/default.py:130-152]`

### execute_actions Method
Processes the model's response (`[src/minisweagent/agents/default.py:154-158]`):
1.  **Action Execution:** Extracts actions from `message["extra"]["actions"]` and runs them via `self.env.execute(action)` (`[src/minisweagent/agents/default.py:156]`).
2.  **Observation Generation:** Converts outputs into messages via `self.model.format_observation_messages` (`[src/minisweagent/agents/default.py:157]`).

Sources: `[src/minisweagent/agents/default.py:154-157]`

---

## Message Handling and Serialization

### Template System
Prompts are rendered using Jinja2 (`[src/minisweagent/agents/default.py:66-67]`). Variables are merged hierarchically via `get_template_vars()` (`[src/minisweagent/agents/default.py:52-64]`):
1. Agent config fields (`self.config.model_dump()`).
2. Environment template variables (`self.env.get_template_vars()`).
3. Model template variables (`self.model.get_template_vars()`).
4. Run-time metrics (`n_model_calls`, `model_cost`, `elapsed_seconds`).
5. Task-specific variables and `extra_template_vars`.

### Serialization and Saving
The `serialize` method produces a JSON-compatible nested dictionary containing the agent state and history (`[src/minisweagent/agents/default.py:159-174]`).

```mermaid
graph LR
    subgraph "serialize() Data Structure"
        INFO[""info object""] --> STATS[""model_stats<br/>(instance_cost, api_calls)""]
        INFO --> CONF[""config<br/>(agent type, params)""]
        INFO --> EXIT[""exit_status & submission""]
        MSGS[""messages list""]
        TRAJ[""trajectory_format: 'mini-swe-agent-1.1'""]
    end
    
    DA[""DefaultAgent""] -- serialize() --> INFO
    DA -- serialize() --> MSGS
    M[""Model""] -- serialize() --> INFO
    E[""Environment""] -- serialize() --> INFO
```

Sources: `[src/minisweagent/agents/default.py:159-174]`

---

## Exception Handling and Flow Control

The agent uses exceptions inheriting from `InterruptAgentFlow` to manage control flow (`[docs/advanced/control_flow.md:93-110]`):

| Exception | Role | Handling in `run()` |
|-----------|------|---------------------|
| `Submitted` | Terminal success | Raised when completion magic string is detected. Adds exit message, breaks loop `[docs/advanced/control_flow.md:96-104]` |
| `LimitsExceeded` | Terminal failure | Raised when step or cost limits are hit `[docs/advanced/control_flow.md:106]` |
| `TimeExceeded` | Terminal failure | Subclass of `LimitsExceeded` for wall-clock time limits `[src/minisweagent/agents/default.py:140-147]` |
| `FormatError` | Recoverable error | Raised when LM output cannot be parsed. Increments `n_consecutive_format_errors` `[src/minisweagent/agents/default.py:100-112]` |
| `UserInterruption`| Terminal/Manual | Triggered by user interaction `[docs/advanced/control_flow.md:109]` |

Uncaught exceptions are handled by `handle_uncaught_exception`, which records traces and status in an exit message before re-raising (`[src/minisweagent/agents/default.py:74-86]`).

Sources: `[src/minisweagent/agents/default.py:74-123]`, `[docs/advanced/control_flow.md:93-121]`

---

## Code Entity Association

This diagram maps conceptual architecture terms to their corresponding symbols in `DefaultAgent`.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        C1[""The Agent Loop""]
        C2[""Prompting""]
        C3[""Accounting""]
        C4[""Saving Progress""]
        C5[""Linear History""]
    end

    subgraph "Code Entity Space"
        E1[""DefaultAgent.run()""]
        E2[""DefaultAgent._render_template()""]
        E3[""DefaultAgent.cost & DefaultAgent.n_calls""]
        E4[""DefaultAgent.save()""]
        E5[""DefaultAgent.messages""]
    end

    C1 <---> E1
    C2 <---> E2
    C3 <---> E3
    C4 <---> E4
    C5 <---> E5
```

Sources: `[src/minisweagent/agents/default.py:38-174]`

---

