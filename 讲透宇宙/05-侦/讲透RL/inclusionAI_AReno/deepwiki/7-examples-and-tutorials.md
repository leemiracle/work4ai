<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 7 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agentic/duelgrid/README.md](examples/agentic/duelgrid/README.md)
- [examples/agentic/shopping/reward.py](examples/agentic/shopping/reward.py)
- [examples/agentic/shopping/run_agent.py](examples/agentic/shopping/run_agent.py)
- [examples/agentic/tictactoe/reward.py](examples/agentic/tictactoe/reward.py)
- [examples/agentic/tictactoe/reward_no_tool.py](examples/agentic/tictactoe/reward_no_tool.py)
- [examples/agentic/tictactoe/run_agent.py](examples/agentic/tictactoe/run_agent.py)
- [examples/math/math_verify_reward.py](examples/math/math_verify_reward.py)

</details>



AReno provides a suite of bundled examples that demonstrate its capabilities in Reinforcement Learning from Human Feedback (RLHF) and Reinforcement Learning from Verifiable Rewards (RLVR). These examples cover two primary domains: symbolic mathematical reasoning and multi-turn agentic tool-use.

The examples serve as both benchmarks for the included algorithms (GSPO, RLVR, PPO, DPO) and as templates for implementing custom reward functions, dataset loaders, and agentic rollout loops.

## Math Reasoning (RLVR)

The math reasoning examples focus on teaching models to solve symbolic math problems through Reinforcement Learning from Verifiable Rewards. This setup uses a binary reward signal based on whether the model's final answer matches the ground truth.

### Key Components
*   **Dataset Normalization**: A dedicated `dataset_loader.py` handles the conversion of standard math benchmarks (like GSM8K or MATH) into a unified format that AReno's trainer can ingest.
*   **Symbolic Verification**: The `reward_fn` utilizes the `math_verify` library to parse and compare model outputs against ground truth solutions [examples/math/math_verify_reward.py:8-24]().
*   **Algorithm Application**: These tasks are typically used to demonstrate the `GSPO` (Group-Relative Stepwise Policy Optimization) algorithm, which optimizes for verifiable correctness without requiring a separate value model.

For a detailed guide on setup and training, see [Math Reasoning Example (GSPO/RLVR)](#7.1).

## Agentic Game Examples

AReno is "agentic-by-default," meaning its rollout system is designed to handle complex, multi-turn interactions where the model calls external tools or interacts with a simulated environment.

### Game Environments
The repository includes three distinct agentic environments of increasing complexity:

| Example | Complexity | Key Feature |
| :--- | :--- | :--- |
| **Tic-Tac-Toe** | Single-Step | Model selects a square via the `choose_square` tool [examples/agentic/tictactoe/run_agent.py:18-37](). |
| **Shopping** | Multi-Turn | Model must search a catalog, inspect items, and check constraints before submitting [examples/agentic/shopping/run_agent.py:24-83](). |
| **DuelGrid** | Tactical Grid | A turn-based tactics game where the model manages health, energy, and positioning [examples/agentic/duelgrid/README.md:1-13](). |

### Agentic Rollout Logic
The agentic examples utilize the `AgentTrajectory` and `AgentTrajectoryTurn` classes to manage the state of the conversation during the rollout phase [examples/agentic/shopping/run_agent.py:11-12](). This allows for:
1.  **Tool Call Interception**: Capturing model-generated JSON as tool calls.
2.  **Environment Feedback**: Injecting tool results back into the chat history for the next turn [examples/agentic/shopping/run_agent.py:190-194]().
3.  **Complex Reward Shaping**: Rewarding not just the final outcome, but also the adherence to specific tool-use sequences [examples/agentic/shopping/reward.py:14-26]().

For detailed walkthroughs and implementation details, see [Agentic Game Examples (Tic-Tac-Toe, Shopping, DuelGrid)](#7.2).

## From Logic to Code

The following diagram illustrates how the abstract concept of a "Game Environment" in the examples maps to specific Python entities within the AReno structure.

### Environment Mapping Diagram
"Natural Language Space" to "Code Entity Space" mapping for Agentic Examples.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        RuleEngine["Game Rules & Logic"]
        AgentBehavior["Agent Policy Logic"]
        Scoring["Reward Calculation"]
    end

    subgraph "Code Entity Space (examples/agentic/)"
        GE["game.py (Rule Engine)"]
        RA["run_agent.py (Agent Loop)"]
        RF["reward.py (Reward Function)"]
    end

    RuleEngine --> GE
    AgentBehavior --> RA
    Scoring --> RF

    RA -- "Uses" --> GE
    RF -- "Imports" --> GE
    RA -- "Returns" --> AT["areno.api.agentic.AgentTrajectory"]
```
Sources: [examples/agentic/shopping/run_agent.py:11-14](), [examples/agentic/shopping/reward.py:10-11](), [examples/agentic/tictactoe/reward.py:9-11]()

### Rollout Lifecycle in Examples
This diagram shows how the `run_agent` entrypoint interacts with the AReno `RolloutSession` via the OpenAI-compatible proxy.

```mermaid
sequenceDiagram
    participant T as areno.api.Trainer
    participant RS as RolloutSession
    participant RA as run_agent.py
    participant OAI as OpenAI Proxy

    T->>RS: rollout_batch()
    RS->>RA: invoke run_agent(ctx, batch)
    loop For each Turn
        RA->>OAI: client.chat.completions.create()
        OAI-->>RA: ChatCompletionResponse
        RA->>RA: _run_tool(tool_call)
    end
    RA-->>RS: AgentTrajectory
    RS-->>T: data_pack (Tokens + Logprobs)
```
Sources: [examples/agentic/shopping/run_agent.py:95-137](), [examples/agentic/tictactoe/run_agent.py:40-82]()

---

**Next Steps:**
*   To learn about training on math datasets, visit [Math Reasoning Example (GSPO/RLVR)](#7.1).
*   To explore building tool-use agents, visit [Agentic Game Examples (Tic-Tac-Toe, Shopping, DuelGrid)](#7.2).

---

