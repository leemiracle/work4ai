<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 6 Examples and Tutorials · fetched 2026-12-07 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst](docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst)
- [examples/__init__.py](examples/__init__.py)
- [examples/custom_anm6.py](examples/custom_anm6.py)
- [examples/new_env_template.py](examples/new_env_template.py)
- [examples/random_agent.py](examples/random_agent.py)
- [examples/simple_env.py](examples/simple_env.py)
- [gym_anm/envs/anm6_env/network.py](gym_anm/envs/anm6_env/network.py)
- [gym_anm/errors.py](gym_anm/errors.py)
- [gym_anm/simulator/solve_load_flow.py](gym_anm/simulator/solve_load_flow.py)

</details>



This page provides practical examples and tutorials for using the gym-anm library, demonstrating how to interact with existing environments and create custom ones for Active Network Management tasks in electricity distribution networks.

For information on the system architecture, see [System Architecture](#2). For details on available environments, see [Environments](#3). For information about agents, see [Agents](#4).

## Basic Usage with Random Agent

The simplest way to interact with a gym-anm environment is to use a random agent that samples actions from the environment's action space. The following example demonstrates this basic interaction pattern.

```python
# Create an ANM6Easy-v0 environment
env = gym.make("gym_anm:ANM6Easy-v0")
o, _ = env.reset()

for i in range(10):
    # Sample a random action from the action space
    a = env.action_space.sample()
    # Take a step in the environment
    o, r, terminated, _, _ = env.step(a)
    # Render the current state
    env.render()
    time.sleep(0.5)  # slow down rendering for visualization
    
    # Reset if a terminal state is reached
    if terminated:
        o, _ = env.reset()
env.close()
```

This code creates an environment, samples random actions, and steps through the environment for 10 timesteps. The environment is rendered after each step, and reset if a terminal state is reached.

Sources: [examples/random_agent.py:12-24]()

## Agent-Environment Interaction Flow

To understand how agents interact with gym-anm environments, let's look at the interaction flow:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "Environment (ANMEnv)" as Env
    participant "Simulator" as Sim
    
    Agent->>Env: reset()
    Env->>Env: init_state()
    Env->>Sim: reset(init_state)
    Sim-->>Env: initial state
    Env-->>Agent: initial observation, info
    
    loop Episode
        Agent->>Agent: compute action
        Agent->>Env: step(action)
        Env->>Env: next_vars(state)
        Env->>Sim: transition(P_load, P_potential, P_set_points, Q_set_points)
        Sim->>Sim: solve_pfe_newton_raphson()
        Sim-->>Env: new state, stability info
        Env->>Env: compute reward
        Env-->>Agent: observation, reward, terminated, truncated, info
        
        alt If terminated or truncated
            Agent->>Env: reset()
            Env->>Env: init_state()
            Env->>Sim: reset(init_state)
            Sim-->>Env: initial state
            Env-->>Agent: initial observation, info
        end
    end
```

The interaction follows these steps:
1. The agent resets the environment, which initializes its state and returns an observation
2. For each timestep:
   - The agent computes an action and passes it to the environment
   - The environment updates stochastic variables through `next_vars()`
   - The simulator computes the power flow solution using the Newton-Raphson method
   - The environment computes rewards and returns observation, reward, and other information to the agent
3. If a terminal state is reached, the environment is reset

Sources: [examples/random_agent.py:12-24](), [gym_anm/simulator/solve_load_flow.py:7-81]()

## Creating Custom Environments

gym-anm allows you to create custom environments by extending the `ANMEnv` base class. There are several approaches:

1. Start from scratch with a new network topology
2. Customize an existing environment like ANM6

### Environment Structure

When creating a custom environment, you need to implement the following key components:

```mermaid
classDiagram
    class ANMEnv {
        +__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)
        +init_state()
        +next_vars(s_t)
        +reset()
        +step(action)
        +observation_bounds()
        +render(mode)
        +close()
    }
    
    class "CustomEnvironment" {
        +__init__()
        +init_state()
        +next_vars(s_t)
    }
    
    ANMEnv <|-- "CustomEnvironment" : extends
    
    note for "CustomEnvironment" "Must implement:\n- init_state()\n- next_vars(s_t)"
```

The mandatory methods to implement are:

1. `__init__()`: Define the network topology and environment parameters
2. `init_state()`: Define how the environment is initialized
3. `next_vars(s_t)`: Define how stochastic variables evolve

Sources: [examples/new_env_template.py:9-36]()

### Using the Environment Template

When creating a new environment, you can use the provided template:

```python
class CustomEnvironment(ANMEnv):
    def __init__(self):
        network = {...}  # power grid specs
        observation = ...  # observation space
        K = ...  # number of auxiliary variables
        delta_t = ...  # time interval between timesteps
        gamma = ...  # discount factor
        lamb = ...  # penalty weighting hyperparameter
        aux_bounds = ...  # bounds on auxiliary variable (optional)
        costs_clipping = ...  # reward clipping parameters (optional)
        seed = ...  # random seed (optional)

        super().__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)

    def init_state(self):
        # Define initial state
        ...

    def next_vars(self, s_t):
        # Define how stochastic variables evolve
        ...
```

Sources: [examples/new_env_template.py:9-36]()

### Simple 2-Bus Environment Example

Let's look at a minimal example of a custom environment with just two buses:

```mermaid
graph LR
    B0["Bus 0 (Slack Generator)"] --- B1["Bus 1 (Load)"]
```

The network topology is defined with a dictionary containing bus, device, and branch information:

```python
network = {
    "baseMVA": 100,
    "bus": np.array([[0, 0, 132, 1.0, 1.0], [1, 1, 33, 1.1, 0.9]]),
    "device": np.array([
        [0, 0, 0, None, 200, -200, 200, -200, None, None, None, None, None, None, None],
        [1, 1, -1, 0.2, 0, -10, None, None, None, None, None, None, None, None, None],
    ]),
    "branch": np.array([[0, 1, 0.01, 0.1, 0.0, 3, 1, 0]]),
}
```

The environment implementation includes methods for initializing the state and generating stochastic variables:

```python
class SimpleEnvironment(ANMEnv):
    def __init__(self):
        observation = "state"  # fully observable environment
        K = 1  # 1 auxiliary variable
        delta_t = 0.25  # 15min intervals
        gamma = 0.9  # discount factor
        lamb = 100  # penalty weighting hyperparameter
        aux_bounds = np.array([[0, 10]])  # bounds on auxiliary variable
        costs_clipping = (1, 100)  # reward clipping parameters
        seed = 1  # random seed

        super().__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)

    def init_state(self):
        """Return a state vector with random values in [0, 1]."""
        n_dev = self.simulator.N_device  # number of devices
        n_des = self.simulator.N_des  # number of DES units
        n_gen = self.simulator.N_non_slack_gen  # number of non-slack generators
        N_vars = 2 * n_dev + n_des + n_gen + self.K  # size of state vectors

        return np.random.rand(N_vars)  # random state vector

    def next_vars(self, s_t):
        """Return a random load injection in [-10, 0] and a random aux variable in [0,10]."""
        P_load = -10 * np.random.rand(1)[0]  # Random demand in [-10, 0]
        aux = np.random.randint(0, 10)  # Random auxiliary variable in [0, 10]

        return np.array([P_load, aux])
```

Sources: [examples/simple_env.py:20-62]()

### Custom ANM6 Environment

You can also customize existing environments by inheriting from them. Here's an example extending the ANM6 environment:

```mermaid
graph TD
    subgraph "ANM6 Network Topology"
        B0["Bus 0 (Slack)"] --- B1["Bus 1"]
        B1 --- B2["Bus 2"]
        B1 --- B3["Bus 3"]
        B2 --- B4["Bus 4"]
        B2 --- B5["Bus 5"]
        
        B0 --- D0["Device 0: Slack Generator"]
        B3 --- D1["Device 1: Residential Load"]
        B3 --- D2["Device 2: Solar PV"]
        B4 --- D3["Device 3: Industrial Load"]
        B4 --- D4["Device 4: Wind Farm"]
        B5 --- D5["Device 5: EV Charging Station"]
        B5 --- D6["Device 6: Battery Storage"]
    end
```

Here's how to extend the ANM6 environment:

```python
class CustomANM6Environment(ANM6):
    """A gym-anm task built on top of the ANM6 grid."""

    def __init__(self):
        observation = "state"  # fully observable environment
        K = 1  # 1 auxiliary variable
        delta_t = 0.25  # 15min intervals
        gamma = 0.9  # discount factor
        lamb = 100  # penalty weighting hyperparameter
        aux_bounds = np.array([[0, 10]])  # bounds on auxiliary variable
        costs_clipping = (1, 100)  # reward clipping parameters
        seed = 1  # random seed

        super().__init__(observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)

    def init_state(self):
        """Return a state vector with random values in [0, 1]."""
        n_dev = self.simulator.N_device  # number of devices
        n_des = self.simulator.N_des  # number of DES units
        n_gen = self.simulator.N_non_slack_gen  # number of non-slack generators
        s = np.random.rand(2 * n_dev + n_des + n_gen)  # random state vector

        # Let the auxiliary variable be a time of day index
        aux = 0

        return np.hstack((s, aux))  # initial state vector s0

    def next_vars(self, s_t):
        """Generate the next stochastic variables and auxiliary variables."""
        next_var = []

        # Random demand for residential area in [-10, 0] MW.
        next_var.append(-10 * np.random.rand(1)[0])

        # Random PV max generation in [0, 30] MW.
        next_var.append(30 * np.random.rand(1)[0])

        # Random demand for industrial complex in [-30, 0] MW.
        next_var.append(-30 * np.random.rand(1)[0])

        # Random wind farm max generation in [0, 50] MW.
        next_var.append(50 * np.random.rand(1)[0])

        # Random load from EV charging station in [-30, 0] MW.
        next_var.append(-30 * np.random.rand(1)[0])

        # Auxiliary variable is the time of day index in [0, 96].
        aux = int((s_t[-1] + 1) % (24 / self.delta_t))
        next_var.append(aux)

        return np.array(next_var)
```

This custom environment:
- Uses the same 6-bus power grid as ANM6
- Customizes the initial state to be random
- Generates random values for loads and maximum generation capacities
- Uses an auxiliary variable to track the time of day

Sources: [examples/custom_anm6.py:20-72](), [gym_anm/envs/anm6_env/network.py:48-82]()

## Running the Examples

To run any of the examples, you can execute the Python scripts directly:

```bash
# Run the random agent example
python examples/random_agent.py

# Run the simple environment example
python examples/simple_env.py

# Run the custom ANM6 environment example
python examples/custom_anm6.py
```

Each example will create an environment, run for a few timesteps, and print rewards or other information.

Sources: [examples/random_agent.py:27-28](), [examples/simple_env.py:65-72](), [examples/custom_anm6.py:74-82]()

## Common Errors and Troubleshooting

When working with custom environments, you might encounter some common errors:

| Error Type | Description | Prevention |
|------------|-------------|------------|
| `ANMEnvConfigurationError` | Base class for environment configuration exceptions | Ensure proper environment setup |
| `ArgsError` | Invalid environment argument | Verify argument types and values |
| `ObsSpaceError` | Improperly specified observation space | Check observation space definition |
| `EnvNextVarsError` | Issue with the `next_vars()` function | Ensure correct return format and values |

To avoid these errors:
- Ensure network specifications follow the correct format
- Verify that observation spaces are properly defined
- Make sure `next_vars()` returns the correct number of variables
- Check that auxiliary variables stay within their defined bounds

Sources: [gym_anm/errors.py:1-46]()

## Power Flow Solution Process

Understanding how the power flow equations are solved can help you debug custom environments. The simulator uses the Newton-Raphson method to solve the AC power flow equations:

```mermaid
flowchart TD
    A["Environment step(action)"] --> B["next_vars(state)"]
    B --> C["Simulator.transition()"]
    C --> D["solve_pfe_newton_raphson()"]
    D --> E["_newton_raphson_sparse()"]
    E --> F["Construct V vector"]
    F --> G["Update bus values"]
    G --> H["Update device values"]
    H --> I["Compute branch flows"]
    I --> J["Return new state and stability info"]
    J --> K["Environment computes reward"]
    K --> L["Return observation, reward, etc."]
```

The process involves:
1. Constructing initial guesses for voltage magnitudes and angles
2. Iteratively solving the power flow equations
3. Updating bus voltages, device injections, and branch flows
4. Checking for convergence and stability

Sources: [gym_anm/simulator/solve_load_flow.py:7-226]()

## Next Steps

Now that you've learned how to use existing environments and create custom ones, you might want to:

1. Implement reinforcement learning agents to solve the ANM tasks
2. Experiment with different network topologies
3. Create more complex environment dynamics by customizing `next_vars()`
4. Explore the MPC agents provided in the library (see [MPC Agents](#4.1))

---

