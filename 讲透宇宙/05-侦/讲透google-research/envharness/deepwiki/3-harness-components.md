<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 3 Harness Components · fetched 2026-11-24 -->

# Harness Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/harnesses/__init__.py](envharness/harnesses/__init__.py)
- [envharness/harnesses/link.py](envharness/harnesses/link.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/harnesses/setup.py](envharness/harnesses/setup.py)

</details>



Harnesses are the primary mechanism in EnvHarness for reshaping environment behavior without modifying the underlying benchmark code. By wrapping an `ActionableEnv` in one or more `EnvHarness` layers, the system can inject new rules, mutate the starting state, or compose multiple tasks into a single episode [envharness/harnesses/__init__.py:29-39]().

The library provides three built-in harness types, each targeting a specific axis of environment mutation: **Rules** (A/T/O axes), **Setup** ($S_0$ axis), and **Link** (Task Composition) [envharness/harnesses/__init__.py:41-43]().

### The Harness Taxonomy

The following diagram maps the conceptual mutation axes to the specific classes and methods that implement them.

**Mutation Axes to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S0["Initial State (S0)"]
        A["Action Filter (A)"]
        T["Transition Logic (T)"]
        O["Observation Filter (O)"]
        Linkage["Task Composition"]
    end

    subgraph "Code Entity Space (envharness/harnesses/)"
        SetupClass["class Setup"]
        RulesClass["class Rules"]
        LinkClass["class Link"]

        SetupClass -->|"replays"| ActionList["self.actions: list[Action]"]
        RulesClass -->|"overrides"| filter_action["filter_action()"]
        RulesClass -->|"overrides"| modify_transition["modify_transition()"]
        RulesClass -->|"overrides"| filter_observation["filter_observation()"]
        LinkClass -->|"manages"| env_a["self.inner (env_a)"]
        LinkClass -->|"manages"| env_b["self._env_b"]
    end

    S0 -.-> SetupClass
    A -.-> filter_action
    T -.-> modify_transition
    O -.-> filter_observation
    Linkage -.-> LinkClass
```
**Sources:** [envharness/harnesses/rules.py:29-47](), [envharness/harnesses/setup.py:41-66](), [envharness/harnesses/link.py:29-38]()

---

### Rules Harness (A/T/O Axes)
The `Rules` harness is a code-driven wrapper that applies pure-function hooks to every step of an episode. It is designed to be subclassed, typically by an LLM-based `HarnessAgent`, to implement specific constraints or environmental changes [envharness/harnesses/rules.py:49-53]().

*   **Action Filter (A):** `filter_action` can transform or reject actions using the `Blocked` mechanism [envharness/harnesses/rules.py:93-95]().
*   **Transition Logic (T):** `modify_transition` allows altering the `EnvResponse` (reward, termination status) after the inner environment steps [envharness/harnesses/rules.py:97-100]().
*   **Observation Filter (O):** `filter_observation` modifies what the agent sees, both after steps and during the initial `reset()` [envharness/harnesses/rules.py:102-104]().

For detailed implementation details, hook execution order, and the `rules_code` serialization lifecycle, see **[Rules Harness (#3.1)](#)**.

**Sources:** [envharness/harnesses/rules.py:77-104]()

---

### Setup Harness ($S_0$ Axis)
The `Setup` harness handles initial state mutation by replaying a sequence of actions immediately after the environment's `reset()` call [envharness/harnesses/setup.py:41-43](). This allows the system to place the agent in a specific scenario (e.g., a room with a locked door) using the environment's own toolset rather than low-level state manipulation [envharness/harnesses/setup.py:54-59]().

Key behaviors include:
*   **Action Replay:** Iteratively calls `inner.step(action)` for every action in `self.actions` [envharness/harnesses/setup.py:79-83]().
*   **Budget Protection:** Calls `inner.notify_replay_complete()` to ensure setup actions do not count against the policy agent's step limit or trigger repetition guards [envharness/harnesses/setup.py:84-88]().

For details on replay determinism and serialization, see **[Setup and Link Harnesses (#3.2)](#)**.

**Sources:** [envharness/harnesses/setup.py:29-93]()

---

### Link Harness (Task Composition)
The `Link` harness enables long-horizon episodes by serially composing two different environments (or two instances of the same environment) [envharness/harnesses/link.py:29-32](). The agent must successfully complete the task in `env_a` before being transitioned to `env_b` [envharness/harnesses/link.py:33-34]().

**Composition Logic**
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant L as Link Harness
    participant A as inner (Env A)
    participant B as _env_b (Env B)

    P->>L: step(action)
    L->>A: step(action)
    A-->>L: EnvResponse (terminated=True)
    Note over L: Handoff Triggered
    L->>B: reset(options_b)
    B-->>L: EnvResetResponse
    L-->>P: Observation (Context Spliced)
```
**Sources:** [envharness/harnesses/link.py:117-157](), [envharness/harnesses/link.py:218-245]()

The `Link` harness manages the handoff, including optional "context carrying" where a portion of the final observation from `env_a` is prepended to the first observation of `env_b` to maintain continuity for the agent [envharness/harnesses/link.py:68-75]().

For details on routing reset options and handoff triggers, see **[Setup and Link Harnesses (#3.2)](#)**.

**Sources:** [envharness/harnesses/link.py:29-53](), [envharness/harnesses/link.py:126-140]()

---

