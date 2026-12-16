<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 13 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/agents/harness_agent.py](envharness/agents/harness_agent.py)
- [envharness/core/actionable_env.py](envharness/core/actionable_env.py)
- [envharness/core/types.py](envharness/core/types.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/infra/llm.py](envharness/infra/llm.py)
- [envharness/orchestration/orchestrator.py](envharness/orchestration/orchestrator.py)
- [envharness/persistence/checkpoint.py](envharness/persistence/checkpoint.py)
- [envharness/reasoning_bank/bank.py](envharness/reasoning_bank/bank.py)

</details>



This page provides a comprehensive reference for the domain-specific terminology, architectural patterns, and code entities used throughout the EnvHarness framework. It is intended to help onboarding engineers map conceptual descriptions from the research paper to concrete implementation details in the codebase.

## Core Architectural Concepts

The framework is built on a "decorator pattern" for environments, where every component (benchmark or harness) adheres to a single universal interface.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ActionableEnv** | The abstract base class (ABC) defining the universal environment interface. Every benchmark (Bridge) and every mutation layer (Harness) implements this. | `[envharness/core/actionable_env.py:72-171]()` |
| **EnvHarness** | A specialized `ActionableEnv` that wraps another "inner" `ActionableEnv`. This allows for arbitrary stacking of behaviors. | `[envharness/core/envharness.py:34-45]()` |
| **Bridge** | A concrete implementation of `ActionableEnv` that adapts a third-party benchmark (e.g., WebArena, ALFWorld) to the EnvHarness interface. | `[envharness/core/actionable_env.py:31-36]()` |
| **Harness Stack** | The recursive composition of an environment and one or more harnesses (e.g., `Rules(Setup(Bridge))`). | `[envharness/persistence/checkpoint.py:45-48]()` |

### System Mapping: Natural Language to Code Entities

The following diagram maps the high-level system roles to the specific classes and files that implement them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Designer Agent"]
        B["Task Executor"]
        C["Environment Layer"]
        D["The 'World'"]
    end

    subgraph "Code Entity Space"
        A --> HarnessAgent["class HarnessAgent (agents/harness_agent.py)"]
        B --> PolicyAgent["class PolicyAgent (agents/policy_agent.py)"]
        C --> EnvHarness["class EnvHarness (core/envharness.py)"]
        D --> ActionableEnv["class ActionableEnv (core/actionable_env.py)"]
    end

    HarnessAgent -.->|emits| Candidate["class Candidate (core/types.py)"]
    EnvHarness --|> ActionableEnv
    Candidate -.->|contains| RulesCode["rules_code: str"]
```
Sources: `[envharness/agents/harness_agent.py:93-104]()`, `[envharness/core/envharness.py:34-45]()`, `[envharness/core/actionable_env.py:72-75]()`, `[envharness/core/types.py:137-142]()`.

---

## The A/T/O/S0 Mutation Axes

EnvHarness categorizes environment mutations into four axes, three of which are handled by the `Rules` harness via per-step hooks, and one by the `Setup` harness via initial replay.

| Axis | Name | Description | Hook / Implementation |
| :--- | :--- | :--- | :--- |
| **A** | Action | Intercepting or modifying the agent's intent. | `Rules.filter_action` `[envharness/harnesses/rules.py:93-95]()` |
| **T** | Transition | Modifying the environment's state transition or response. | `Rules.modify_transition` `[envharness/harnesses/rules.py:97-100]()` |
| **O** | Observation | Modifying what the agent perceives (text/data). | `Rules.filter_observation` `[envharness/harnesses/rules.py:102-104]()` |
| **S0** | Setup | Reshaping the initial state before the agent starts. | `Setup` harness replaying `in_env_actions`. `[envharness/harnesses/rules.py:40-44]()` |

### Data Flow: The Step Loop

The diagram below illustrates how a single action from the `PolicyAgent` flows through the `Rules` harness hooks to the underlying `ActionableEnv`.

**The Rules Step Loop**
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant R as Rules (EnvHarness)
    participant E as Inner ActionableEnv

    P->>R: step(Action)
    Note over R: filter_action(Action, env_state)
    alt Action is Blocked
        R-->>P: EnvResponse(blocked=True)
    else Action is Allowed
        R->>E: step(FilteredAction)
        E-->>R: RawResponse
        Note over R: modify_transition(Action, RawResponse, post_state)
        Note over R: filter_observation(Observation, post_state)
        R-->>P: TransformedResponse
    end
```
Sources: `[envharness/harnesses/rules.py:124-161]()`, `[envharness/core/types.py:71-99]()`.

---

## Domain Concepts and Terminology

### 1. The Diagnostic Loop
*   **Candidate**: A proposed mutation bundle containing `rules_code` (Python source for a `Rules` subclass) and `in_env_actions` (S0 setup). `[envharness/core/types.py:137-142]()`
*   **K-Rollout**: Running $K$ independent episodes (with different seeds) on the same `Candidate` to obtain a statistically stable Success Rate (SR). `[envharness/orchestration/orchestrator.py:34-36]()`
*   **Baseline**: $K$ unmutated rollouts performed before the `HarnessAgent` proposes a mutation, used to calibrate task difficulty. `[envharness/agents/harness_agent.py:73-84]()`
*   **Failure Analysis**: A structured diagnosis emitted by the `HarnessAgent` (e.g., identifying "lost_localization" on the "O" axis). `[envharness/core/types.py:154-159]()`

### 2. Reasoning Bank and Skill Induction
*   **Reasoning Bank**: A persistent store of `MemoryItem` objects retrieved via cosine similarity to augment agent prompts. `[envharness/reasoning_bank/bank.py:64-66]()`
*   **MemoryItem**: A single unit of knowledge containing a `title`, `description` (when to use), and `content` (the skill itself). `[envharness/reasoning_bank/bank.py:45-50]()`
*   **MMR (Maximal Marginal Relevance)**: A retrieval mode in the `Bank` that balances similarity to the query with diversity among retrieved items to avoid redundancy. `[envharness/reasoning_bank/bank.py:113-119]()`
*   **Skill Induction**: The process of using an LLM to "distill" successful or failed `Trace` data into new `MemoryItem` entries.

### 3. Infrastructure and Persistence
*   **Checkpoint**: A JSON-serializable representation of an entire environment stack state. It includes the `env_type`, `env_state`, and a list of `harnesses` with their respective states. `[envharness/persistence/checkpoint.py:72-86]()`
*   **Trace**: A complete record of an episode, including the `Candidate` used, every `Step` taken, and the final `EvaluationResult`. `[envharness/core/types.py:172-185]()`
*   **LiteLLMClient**: The default `LLMClient` implementation that provides provider-agnostic access to models (OpenAI, Anthropic, Gemini) with built-in exponential backoff for transient errors. `[envharness/infra/llm.py:128-143]()`

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **ABC** | Abstract Base Class | Used for `ActionableEnv`, `HarnessAgent`, etc. |
| **SR** | Success Rate | The primary metric ($won / K$) used by the Orchestrator. |
| **TPM** | Tokens Per Minute | Rate limiting concept handled by `LiteLLMClient` retries. `[envharness/infra/llm.py:139-142]()` |
| **PID** | Process Identifier | Used in `LoggingLLMClient` to ensure thread/process-safe logging. `[envharness/orchestration/orchestrator.py:119-121]()` |
| **JSONL** | JSON Lines | The format used for `TraceStore` and `Bank` persistence. `[envharness/reasoning_bank/bank.py:31-33]()` |

Sources: `[envharness/core/actionable_env.py:72]()`, `[envharness/orchestration/orchestrator.py:104-145]()`, `[envharness/infra/llm.py:128-143]()`, `[envharness/reasoning_bank/bank.py:31-33]()`.