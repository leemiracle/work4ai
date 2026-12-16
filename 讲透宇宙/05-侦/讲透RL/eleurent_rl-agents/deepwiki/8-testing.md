<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 8 Testing · fetched 2026-12-07 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/agents/dqn/test_dqn_pytorch.py](tests/agents/dqn/test_dqn_pytorch.py)
- [tests/agents/tree_search/test_mcts.py](tests/agents/tree_search/test_mcts.py)
- [tests/trainer/test_evaluation.py](tests/trainer/test_evaluation.py)

</details>



The `rl-agents` repository employs a test suite based on `pytest` to ensure the reliability of its training orchestration, reinforcement learning agents, and environment interfaces. The tests verify the lifecycle of the `Evaluation` class and the functional correctness of major algorithms like DQN and MCTS.

## Test Infrastructure & CI

The project uses GitHub Actions for continuous integration, automatically running the test suite on every push and pull request to the `master` branch. The environment is configured with Python 3.8 and includes dependencies for `pygame` and the `[deploy]` extra.

### Continuous Integration Flow
The build process follows a standard linting and testing pipeline:
1.  **Environment Setup**: Installs Python 3.8 and system-level dependencies.
2.  **Linting**: Uses `flake8` to check for syntax errors and complexity.
3.  **Execution**: Runs `pytest` from the root directory to discover and execute all tests in the `tests/` folder.

For details on the CI configuration and test organization, see [Test Coverage & CI](#8.1).

**Sources:**
- [.github/workflows/build.yml:1-39]()

## Trainer Evaluation Tests

The `Evaluation` class is tested to ensure that the training lifecycle—including episode loops, environment interactions, and metadata persistence—functions correctly. 

### Evaluation Lifecycle Verification
Tests in `tests/trainer/test_evaluation.py` verify that:
- An `Evaluation` instance can be initialized with an agent (e.g., `RandomUniformAgent`) and a `gym` environment.
- The `train()` method successfully executes the specified number of episodes.
- The system correctly creates a `run_directory` and persists `metadata` files for reproducibility.

```mermaid
graph TD
    subgraph "Evaluation Test Flow"
    A["gym.make('CartPole-v0')"] --> B["RandomUniformAgent"]
    B --> C["Evaluation(env, agent, ...)"]
    C --> D["evaluation.train()"]
    D --> E["Verify metadata in run_directory"]
    end
```

**Sources:**
- [tests/trainer/test_evaluation.py:8-19]()

## Agent Functional Tests

Individual agents are tested against standard benchmarks, primarily `CartPole-v0`, to verify their internal logic, memory management, and planning capabilities.

### Deep Q-Network (DQN)
DQN tests focus on the PyTorch implementation's ability to record transitions and manage replay memory. The test suite verifies that:
- The `DQNAgent` can interact with the environment using `act()`.
- Transitions are correctly stored in `agent.memory` via `record()`.
- The memory capacity constraints are respected after multiple steps.

### Monte-Carlo Tree Search (MCTS)
MCTS tests verify the planning budget and the agent's ability to solve simple environments. The test suite ensures that:
- The `MCTSAgent` uses its `budget` and `max_depth` configurations to select actions.
- The agent can successfully complete an episode in `CartPole-v0` reaching the maximum allowed steps.

### Agent Testing Logic
| Agent Type | Test File | Key Entities | Verification |
| :--- | :--- | :--- | :--- |
| **DQN** | `tests/agents/dqn/test_dqn_pytorch.py` | `DQNAgent`, `agent.memory` | Memory growth and `batch_size` handling. |
| **MCTS** | `tests/agents/tree_search/test_mcts.py` | `MCTSAgent`, `agent.act` | Planning success and episode completion. |

**Sources:**
- [tests/agents/dqn/test_dqn_pytorch.py:7-29]()
- [tests/agents/tree_search/test_mcts.py:5-20]()

## Code Entity Mapping

The following diagram maps the test files to the core classes they exercise within the library.

```mermaid
graph LR
    subgraph "Tests"
        T1["test_evaluation.py"]
        T2["test_dqn_pytorch.py"]
        T3["test_mcts.py"]
    end

    subgraph "rl_agents Source"
        C1["Evaluation"]
        C2["DQNAgent"]
        C3["MCTSAgent"]
        C4["RandomUniformAgent"]
    end

    T1 -- "exercises" --> C1
    T1 -- "uses" --> C4
    T2 -- "exercises" --> C2
    T3 -- "exercises" --> C3
```

**Sources:**
- [tests/trainer/test_evaluation.py:4-11]()
- [tests/agents/dqn/test_dqn_pytorch.py:8-11]()
- [tests/agents/tree_search/test_mcts.py:2-7]()

---

