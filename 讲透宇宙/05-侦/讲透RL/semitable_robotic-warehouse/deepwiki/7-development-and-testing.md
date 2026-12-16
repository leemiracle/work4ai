<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 7 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_movement.py](tests/test_movement.py)

</details>



This page provides an overview of the testing framework and development practices for the RWARE (Robotic Warehouse) environment. It covers how to run existing tests, explains the test structure, and provides guidance for extending the test suite when adding new features.

For information about basic usage of the environment, see [Usage Examples](#6). For details about the core environment components, see [Core Environment](#3).

## Testing Framework

The RWARE environment uses pytest as its primary testing framework. Tests are organized in the `tests/` directory, with separate modules focusing on specific aspects of the environment's functionality.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        pytest["pytest"]
        fixtures["Test Fixtures"]
        assertions["Assertions"]
    end
    
    subgraph "Test Categories"
        movement["Movement Tests"]
        env["Environment Tests"]
        goals["Goals Tests"]
        wrappers["Wrappers Tests"]
    end
    
    subgraph "Test Fixtures"
        single["Single Agent"]
        two["Two Agents"]
        three["Three Agents"]
        four["Four Agents"]
        five["Five Agents"]
    end
    
    pytest --> fixtures
    pytest --> assertions
    
    fixtures --> single
    fixtures --> two
    fixtures --> three
    fixtures --> four
    fixtures --> five
    
    pytest --> movement
    pytest --> env
    pytest --> goals
    pytest --> wrappers
```

Sources: [tests/test_movement.py:14-47](), [tests/test_env.py:16-39]()

### Test Organization

The test suite is organized into several key modules:

| Test Module | Primary Focus | Key Components Tested |
|-------------|---------------|----------------------|
| `test_movement.py` | Agent movement | Movement in all directions, collisions, shelf interactions |
| `test_env.py` | Environment functionality | Observation spaces, action spaces, time limits, reproducibility |
| `test_goals.py` | Goal-oriented behavior | Request handling, reward calculation, goal completion |
| `test_wrappers.py` | Observation/action wrappers | Wrapper functionality, compatibility |

### Test Fixtures

The tests use pytest fixtures to create standardized environment configurations for testing. These fixtures range from single-agent to multi-agent setups:

```python
@pytest.fixture
def env_single_agent():
    env = Warehouse(3, 8, 3, 1, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env

@pytest.fixture
def env_two_agents():
    env = Warehouse(3, 8, 3, 2, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env
```

Sources: [tests/test_movement.py:14-26]()

## Running Tests

To run the full test suite, use the following command from the project root:

```bash
python -m pytest
```

To run specific test modules:

```bash
python -m pytest tests/test_movement.py
python -m pytest tests/test_env.py
```

To run a specific test:

```bash
python -m pytest tests/test_movement.py::test_simple_movement_down
```

## Movement Testing

Movement tests verify the core mechanics of agent movement and interactions in the warehouse environment. 

```mermaid
classDiagram
    class MovementTests {
        test_simple_movement_*()
        test_movement_under_shelf()
        test_wall_collision_*()
        test_head_collision_*()
        test_chain_movement_*()
        test_circle_chain_movement_*()
        test_turn_*()
        test_pickup_and_carry_*()
    }
    
    class CollisionTests {
        test_simple_wall_collision_*()
        test_head_collision_*()
    }
    
    class ShelfInteractionTests {
        test_simple_carrying()
        test_simple_carrying_collision()
        test_simple_carrying_chain()
        test_pickup_and_carry_*()
    }
    
    MovementTests <|-- CollisionTests
    MovementTests <|-- ShelfInteractionTests
```

Sources: [tests/test_movement.py:50-621]()

### Agent Movement Tests

Basic movement tests verify that agents move correctly in all four directions (up, down, left, right) and that turning left and right changes the agent's direction as expected.

```python
def test_simple_movement_down(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 4  # should place it in the middle (empty space)
    env.agents[0].y = 25
    env.agents[0].dir = Direction.DOWN
    env._recalc_grid()
    env.step([Action.FORWARD])
    assert env.agents[0].x == 4
    assert env.agents[0].y == 26
```

Each direction (UP, DOWN, LEFT, RIGHT) is tested to ensure agents move correctly.

Sources: [tests/test_movement.py:50-99]()

### Collision Tests

Collision tests verify that:

1. Agents cannot move through walls:

```python
def test_simple_wall_collision_up(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 4  # should place it in the middle (empty space)
    env.agents[0].y = 0
    env.agents[0].dir = Direction.UP
    env._recalc_grid()
    env.step([Action.FORWARD])
    assert env.agents[0].x == 4
    assert env.agents[0].y == 0  # Position unchanged due to wall collision
```

2. Agents cannot move through each other (head-on collisions):

```python
def test_head_collision_0(env_two_agents):
    env = env_two_agents
    env.agents[0].x = 4
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 5  # should place it next to the other
    env.agents[1].y = 25
    env.agents[1].dir = Direction.LEFT
    env._recalc_grid()
    env.step([Action.FORWARD, Action.FORWARD])
    # Both agents stay in place due to head-on collision
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.agents[1].x == 5
    assert env.agents[1].y == 25
```

Sources: [tests/test_movement.py:116-245]()

### Chain and Circle Movement Tests

More complex movement scenarios are tested, including:

1. Chain movements, where one agent pushes another:

```python
def test_chain_movement_1(env_two_agents):
    env = env_two_agents
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 4
    env.agents[1].y = 25
    env.agents[1].dir = Direction.RIGHT
    env._recalc_grid()
    env.step([Action.FORWARD, Action.FORWARD])
    # First agent moves and pushes the second agent
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.agents[1].x == 5
    assert env.agents[1].y == 25
```

2. Circle chain movements, where agents form a loop:

```python
def test_circle_chain_movement_0(env_four_agents):
    env = env_four_agents
    # Position agents in a circle, each facing clockwise
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 4
    env.agents[1].y = 25
    env.agents[1].dir = Direction.UP
    env.agents[2].x = 4
    env.agents[2].y = 24
    env.agents[2].dir = Direction.LEFT
    env.agents[3].x = 3
    env.agents[3].y = 24
    env.agents[3].dir = Direction.DOWN
    env._recalc_grid()
    env.step(4 * [Action.FORWARD])
    # All agents move in a circular pattern
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.agents[1].x == 4
    assert env.agents[1].y == 24
    assert env.agents[2].x == 3
    assert env.agents[2].y == 24
    assert env.agents[3].x == 3
    assert env.agents[3].y == 25
```

Sources: [tests/test_movement.py:248-386]()

### Shelf Interaction Tests

Tests for shelf interactions verify:

1. Picking up and carrying shelves:

```python
def test_simple_carrying(env_single_agent):
    env = env_single_agent
    env.agents[0].x = env.shelfs[0].x = 4
    env.agents[0].y = env.shelfs[0].y = 25
    env.agents[0].dir = Direction.DOWN
    env.agents[0].carrying_shelf = env.shelfs[0]
    env._recalc_grid()
    env.step([Action.FORWARD])
    # Agent moves and brings the shelf with it
    assert env.agents[0].x == 4
    assert env.agents[0].y == 26
    assert env.shelfs[0].x == 4
    assert env.shelfs[0].y == 26
```

2. Multiple agents carrying shelves and moving in sequence:

```python
def test_simple_carrying_chain(env_two_agents):
    env = env_two_agents
    env.agents[0].x = env.shelfs[0].x = 3
    env.agents[0].y = env.shelfs[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = env.shelfs[1].x = 4
    env.agents[1].y = env.shelfs[1].y = 25
    env.agents[1].dir = Direction.RIGHT
    env.agents[0].carrying_shelf = env.shelfs[0]
    env.agents[1].carrying_shelf = env.shelfs[1]
    env._recalc_grid()
    env.step(2 * [Action.FORWARD])
    # Both agents move with their shelves
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.shelfs[0].x == 4
    assert env.shelfs[0].y == 25
    assert env.agents[1].x == 5
    assert env.agents[1].y == 25
    assert env.shelfs[1].x == 5
    assert env.shelfs[1].y == 25
```

3. The `TOGGLE_LOAD` action for picking up and setting down shelves:

```python
def test_pickup_and_carry_0(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.LEFT
    env._recalc_grid()
    env.step([Action.FORWARD])
    env.step([Action.TOGGLE_LOAD])  # Pick up shelf
    assert env.agents[0].carrying_shelf is not None
    shelf = env.agents[0].carrying_shelf
    assert shelf.x == 2
    assert shelf.y == 25
    # Move with the shelf
    env.step([Action.LEFT])
    env.step([Action.LEFT])
    env.step([Action.FORWARD])
    assert env.agents[0].x == 3
    assert env.agents[0].y == 25
    assert shelf.x == 3
    assert shelf.y == 25
```

Sources: [tests/test_movement.py:501-621]()

## Environment Testing

The environment tests verify the correctness of the Warehouse environment configuration, observation spaces, action spaces, and deterministic behavior.

```mermaid
flowchart TD
    subgraph "Environment Tests"
        grid["Grid Configuration"]
        action["Action Space"]
        obs["Observation Space"]
        inactivity["Inactivity/Time Limits"]
        fast["Fast Observations"]
        repro["Reproducibility"]
    end
    
    subgraph "Grid Tests"
        grid --> grid_size["test_grid_size()"]
    end
    
    subgraph "Action Space Tests"
        action --> action_space0["test_action_space_0()"]
        action --> action_space1["test_action_space_1()"]
        action --> action_space2["test_action_space_2()"]
        action --> action_space3["test_action_space_3()"]
    end
    
    subgraph "Observation Space Tests"
        obs --> obs_space0["test_obs_space_0()"]
        obs --> obs_space1["test_obs_space_1()"]
        obs --> obs_space2["test_obs_space_2()"]
        obs --> obs_space3["test_obs_space_3()"]
        obs --> obs_space4["test_obs_space_4()"]
    end
    
    subgraph "Inactivity Tests"
        inactivity --> inactivity0["test_inactivity_0()"]
        inactivity --> inactivity1["test_inactivity_1()"]
        inactivity --> inactivity2["test_inactivity_2()"]
        inactivity --> time_limit["test_time_limit()"]
    end
    
    subgraph "Fast Observation Tests"
        fast --> fast_obs0["test_fast_obs_0()"]
        fast --> fast_obs1["test_fast_obs_1()"]
        fast --> fast_obs2["test_fast_obs_2()"]
    end
    
    subgraph "Reproducibility Tests"
        repro --> reproducibility["test_reproducibility()"]
    end
```

Sources: [tests/test_env.py:42-600]()

### Grid Configuration Tests

Tests verify that the environment's grid is correctly sized based on configuration parameters:

```python
def test_grid_size():
    env = Warehouse(
        shelf_columns=1,
        column_height=3,
        shelf_rows=3,
        n_agents=1,
        msg_bits=0,
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    assert env.grid_size == (14, 4)
    env = Warehouse(
        shelf_columns=3,
        column_height=3,
        shelf_rows=3,
        n_agents=1,
        msg_bits=0,
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    assert env.grid_size == (14, 10)
```

Sources: [tests/test_env.py:42-68]()

### Action Space Tests

Tests verify that action spaces are correctly configured, especially with varying parameters:

1. Action spaces with different numbers of agents:

```python
def test_action_space_0():
    env = Warehouse(
        shelf_columns=1,
        column_height=3,
        shelf_rows=3,
        n_agents=2,
        msg_bits=0,
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    env.reset()
    assert env.action_space == gym.spaces.Tuple(2 * (gym.spaces.Discrete(len(Action)),))
    env.step(env.action_space.sample())
```

2. Action spaces with message bits:

```python
def test_action_space_1():
    env = Warehouse(
        shelf_columns=1,
        column_height=3,
        shelf_rows=3,
        n_agents=2,
        msg_bits=1,  # Add 1 message bit
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    env.reset()
    assert env.action_space == gym.spaces.Tuple(
        2 * (gym.spaces.MultiDiscrete([len(Action), 2]),)
    )
    env.step(env.action_space.sample())
```

Sources: [tests/test_env.py:71-146]()

### Observation Space Tests

Tests verify observation spaces for different configurations:

1. Dictionary observation spaces:

```python
def test_obs_space_0():
    env = Warehouse(
        # ... parameters ...
        observation_type=ObservationType.DICT,
    )
    obs, _ = env.reset()
    for i in range(env.unwrapped.n_agents):
        for key in env.observation_space[i]["self"].keys():
            if key == "direction":
                # direction is not considered 'contained' by gym if onehot
                continue
            else:
                assert env.observation_space[i]["self"][key].contains(obs[i]["self"][key])
```

2. Flattened observation spaces:

```python
def test_obs_space_1():
    env = Warehouse(
        # ... parameters ...
    )
    obs, _ = env.reset()
    for _ in range(200):
        obs, _, _, _, _ = env.step(env.action_space.sample())
        assert env.observation_space.contains(obs)
```

3. Image and image dictionary observation spaces:

```python
def test_obs_space_3():
    env = Warehouse(
        # ... parameters ...
        observation_type=ObservationType.IMAGE,
    )
    obs, _ = env.reset()
    for _ in range(200):
        obs, _, _, _, _ = env.step(env.action_space.sample())
        assert env.observation_space.contains(obs)
```

Sources: [tests/test_env.py:149-333]()

### Inactivity and Time Limit Tests

Tests verify that the environment correctly terminates when:

1. Agents are inactive for too long:

```python
def test_inactivity_0(env_0):
    env = env_0
    for i in range(9):
        _, _, done, _, _ = env.step([Action.NOOP])
        assert not done
    _, _, done, _, _ = env.step([Action.NOOP])
    assert done
```

2. The environment reaches its maximum number of steps:

```python
@pytest.mark.parametrize("time_limit,", [1, 100, 200])
def test_time_limit(time_limit):
    env = Warehouse(
        # ... parameters ...
        max_steps=time_limit,
    )
    env.reset()
    for _ in range(time_limit - 1):
        _, _, done, _, _ = env.step(env.action_space.sample())
        assert not done
    _, _, done, _, _ = env.step(env.action_space.sample())
    assert done
```

Sources: [tests/test_env.py:336-403]()

### Fast Observation Tests

Tests verify that the fast observation optimization produces the same results as the standard observation method:

```python
def test_fast_obs_0():
    env = Warehouse(
        # ... parameters ...
        observation_type=ObservationType.DICT,
    )
    env.reset()
    slow_obs_space = env.observation_space
    for _ in range(10):
        slow_obs = [env._make_obs(agent) for agent in env.agents]
        env._use_fast_obs()
        fast_obs = [env._make_obs(agent) for agent in env.agents]
        assert len(fast_obs) == 2
        assert len(slow_obs) == 2
        flattened_slow = [
            gym.spaces.flatten(osp, obs) for osp, obs in zip(slow_obs_space, slow_obs)
        ]
        for i in range(len(fast_obs)):
            assert list(fast_obs[i]) == list(flattened_slow[i])
        env._use_slow_obs()
        env.step(env.action_space.sample())
```

Sources: [tests/test_env.py:406-512]()

### Reproducibility Tests

Tests verify that the environment produces consistent results when using the same random seed:

```python
def test_reproducibility(env_0):
    env = env_0
    episodes_per_seed = 5
    for seed in range(5):
        # First run
        obss1, grid1, highways1, request_queue1 = [], [], [], []
        player_x1, player_y1, player_carrying1, player_has_delivered1 = [], [], [], []
        env.seed(seed)
        # Collect data from multiple episodes
        # ... (data collection code)
        
        # Second run with same seed
        obss2, grid2, highways2, request_queue2 = [], [], [], []
        player_x2, player_y2, player_carrying2, player_has_delivered2 = [], [], [], []
        env.seed(seed)
        # Collect data again
        # ... (data collection code)
        
        # Compare the two runs to verify they are identical
        for i, (obs1, obs2) in enumerate(zip(obss1, obss2)):
            assert np.array_equal(
                obs1, obs2
            ), f"Observations of env not identical for episode {i} with seed {seed}"
        # ... (additional comparisons)
```

Sources: [tests/test_env.py:515-600]()

## Development Guidelines

When contributing to the RWARE codebase, follow these guidelines to maintain code quality and consistency.

### Code Style

The project uses EditorConfig to maintain consistent code style:

- Use 4-space indentation for Python files
- Use UTF-8 encoding
- Use Unix-style line endings (LF)

Sources: [.editorconfig:1-29]()

### Writing New Tests

When adding new features to the environment, follow these steps to write effective tests:

1. Identify the component or behavior to test
2. Create a test fixture if needed (or use existing fixtures)
3. Write test cases that verify expected behavior
4. Include assertions to check results
5. Run tests to verify they pass

Example test structure:

```python
def test_new_feature(env_fixture):
    # 1. Set up the test conditions
    env = env_fixture
    env.agents[0].x = 5
    env.agents[0].y = 10
    env._recalc_grid()
    
    # 2. Perform the action being tested
    env.step([Action.SOME_ACTION])
    
    # 3. Assert expected outcomes
    assert env.agents[0].x == expected_x
    assert env.agents[0].y == expected_y
```

### Continuous Integration

The repository includes configuration for continuous integration, which automatically runs tests when changes are pushed. Make sure your changes pass all tests before submitting a pull request.

## Extending the Test Suite

When adding new functionality to the warehouse environment, you should extend the test suite accordingly. Key areas to test include:

1. **Agent Behavior**: Tests for new agent actions or capabilities
2. **Environment Configuration**: Tests for new environment parameters or settings
3. **Observation Types**: Tests for new observation representations
4. **Reward Functions**: Tests for new reward mechanisms
5. **Edge Cases**: Tests for boundary conditions and potential failure modes

---

