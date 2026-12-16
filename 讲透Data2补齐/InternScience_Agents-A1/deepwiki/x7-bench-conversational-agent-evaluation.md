<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page τ²-Bench (Conversational Agent Evaluation) · fetched 2026-11-22 -->

# τ²-Bench (Conversational Agent Evaluation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



τ²-Bench is a comprehensive benchmark designed to evaluate conversational agents in realistic, multi-turn, tool-use scenarios. It employs a dual-control simulation framework where a **Service Agent** (the model under test) interacts with a **User Simulator** across three distinct domains: airline, retail, and telecom. Unlike static datasets, τ²-Bench requires agents to manage long-horizon goals, handle complex tool constraints, and maintain state across extended dialogues.

### Purpose and Scope
The framework evaluates the "reliability" and "helpfulness" of agents by measuring their ability to complete tasks using domain-specific APIs while adhering to business logic and user preferences. The repository provides the core simulation logic, task definitions, and evaluation scripts, while excluding large synthetic-task and SFT-generation files to maintain a lightweight footprint [evaluation/Tools/README.md:13-13]().

---

## 1. System Architecture & Data Flow

The τ²-Bench architecture is centered around a **Dual-Agent Simulation**. The `Service Agent` uses the model being evaluated (e.g., `Agents-A1`), while the `User Simulator` typically uses a strong baseline model (e.g., `deepseek-v3.2`) to provide consistent and challenging user behaviors [evaluation/Tools/README.md:51-51](), [evaluation/Tools/README.md:85-86]().

### Orchestration Sequence
The simulation follows a synchronous loop where the User Simulator initiates a request, and the Service Agent responds by either calling a tool or providing a natural language response.

1.  **Initialization**: The orchestrator loads a task from the domain-specific JSON file.
2.  **Environment Setup**: A Gymnasium-based environment is initialized with the target domain's API definitions and state.
3.  **Interaction Loop**:
    *   **User Turn**: The User Simulator generates a prompt based on the task goal.
    *   **Agent Turn**: The Service Agent processes the prompt. It may perform multiple tool calls (e.g., `search_flights`, `book_ticket`) before replying.
    *   **Observation**: The environment returns the results of tool executions to the Service Agent.
4.  **Termination**: The loop ends when the task is completed or the maximum turn limit is reached.
5.  **Evaluation**: The final state of the environment and the conversation logs are analyzed to determine task success.

### Code-to-Entity Mapping (Simulation Flow)

The following diagram maps the logical simulation steps to the code-level orchestration handled by the wrapper scripts and the underlying `tau2` package.

**Simulation Orchestration Diagram**
```mermaid
sequenceDiagram
    participant W as "run_tau2.sh (Wrapper)"
    participant O as "tau2.evaluator (Orchestrator)"
    participant A as "Service Agent (Agents-A1)"
    participant E as "Gymnasium Env (tau2.envs)"
    participant U as "User Simulator (deepseek-v3.2)"

    W->>O: "Launch with TAU2_DOMAIN and TAU2_AGENT_LLM"
    O->>E: "reset(domain_tasks.json)"
    loop Task Execution
        O->>U: "generate_user_prompt(goal)"
        U-->>O: "User Message"
        O->>A: "forward(User Message + Context)"
        loop Tool Use
            A->>E: "step(tool_call)"
            E-->>A: "observation (JSON)"
        end
        A-->>O: "Final Agent Response"
    end
    O->>O: "calculate_metrics(state, logs)"
    O->>W: "Write results to tau2/data/simulations/"
```
**Sources:** [evaluation/Tools/README.md:93-110]()

---

## 2. Evaluation Domains

τ²-Bench covers three domains, each with its own set of tools and business logic constraints:

| Domain | Description | Key Tools/APIs |
| :--- | :--- | :--- |
| **Airline** | Flight booking, cancellations, and upgrades. | `search_flights`, `get_ticket_info`, `update_seat` |
| **Retail** | Order tracking, returns, and inventory queries. | `check_order_status`, `list_products`, `initiate_return` |
| **Telecom** | Plan management, data top-ups, and billing. | `get_usage_details`, `change_plan`, `pay_bill` |

**Sources:** [evaluation/Tools/README.md:13-13](), [evaluation/Tools/README.md:93-93]()

---

## 3. Implementation Details

### Gymnasium Interface
The benchmark utilizes the OpenAI Gymnasium interface to standardize interactions between the agent and the domain APIs. Each domain is treated as an environment where:
*   **Action Space**: The set of available API calls for that domain.
*   **Observation Space**: The text-based results of API calls and the current conversation history.
*   **State**: The underlying database (e.g., user account info, flight schedules) that persists throughout the session.

### Configuration and CLI
The framework is highly configurable via environment variables, allowing for fine-grained control over the evaluation run.

**Key Configuration Variables:**
*   `TAU2_DOMAIN`: Sets the evaluation domain (`airline`, `retail`, or `telecom`) [evaluation/Tools/README.md:93-93]().
*   `TAU2_NUM_TASKS`: Number of tasks to run from the dataset [evaluation/Tools/README.md:94-94]().
*   `TAU2_AGENT_LLM`: The model ID for the Service Agent [evaluation/Tools/README.md:97-97]().
*   `TAU2_AGENT_LLM_ARGS`: JSON string containing LiteLLM arguments like `temperature`, `api_key`, and `api_base` [evaluation/Tools/README.md:105-105]().

**Command Structure:**
```bash
# Execute a retail domain evaluation with 10 tasks
TAU2_DOMAIN=retail \
TAU2_NUM_TASKS=10 \
TAU2_NUM_TRIALS=1 \
TAU2_MAX_CONCURRENCY=2 \
TAU2_AGENT_LLM="Agents-A1" \
../scripts/run_tau2.sh
```
**Sources:** [evaluation/Tools/README.md:92-100]()

---

## 4. Code Structure & Components

The following diagram bridges the high-level concepts to the specific file structure and code entities within the `evaluation/Tools/tau2` directory.

**τ²-Bench Entity Relationship Diagram**
```mermaid
classDiagram
    class WrapperScript {
        "scripts/run_tau2.sh"
        +run_inference()
        +check_data()
    }
    class Orchestrator {
        "tau2.evaluator"
        +run_task_loop()
        +aggregate_results()
    }
    class DomainEnv {
        "tau2.envs.Tau2Env"
        +step(action)
        +reset()
        +get_api_specs()
    }
    class AgentWrapper {
        "tau2.agents.LLMAgent"
        +call_llm()
        +parse_tool_calls()
    }

    WrapperScript --> Orchestrator : "invokes"
    Orchestrator --> DomainEnv : "manages state"
    Orchestrator --> AgentWrapper : "queries agent"
    DomainEnv --> TaskJSON : "loads from tau2/data/"
    AgentWrapper --> LiteLLM : "uses for API calls"
```
**Sources:** [evaluation/Tools/README.md:13-13](), [evaluation/Tools/README.md:102-108](), [evaluation/Tools/README.md:110-110]()

### Key Functions and Classes
*   **`run_tau2.sh`**: The primary entry point for evaluation. It resolves paths, sets environment defaults, and calls the native τ²-Bench runner [evaluation/Tools/README.md:17-17](), [evaluation/Tools/README.md:87-88]().
*   **`tau2/` Package**: Contains the core logic for the environments, including API implementations for airline, retail, and telecom [evaluation/Tools/README.md:13-13]().
*   **Data Handling**: Tasks are loaded from JSON files. Results and logs are written to `tau2/data/simulations/`, which are excluded from version control to prevent bloat [evaluation/Tools/README.md:110-110]().

---

## 5. Submission and Leaderboard
The output of the simulation is a set of JSON logs containing the full interaction history and final environment state. These logs are used to calculate:
1.  **Task Success Rate**: The percentage of tasks where the agent successfully achieved the user's goal.
2.  **API Reliability**: The frequency of valid vs. invalid tool calls.
3.  **Efficiency**: The number of turns taken to complete the task.

For leaderboard submission, the aggregated results from `tau2/data/simulations/` are formatted into the standard τ²-Bench submission schema.

**Sources:** [evaluation/Tools/README.md:110-110]()

---

