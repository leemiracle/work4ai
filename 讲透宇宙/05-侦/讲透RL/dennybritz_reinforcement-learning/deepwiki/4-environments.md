<!-- source: DeepWiki mcp.deepwiki.com · repo dennybritz/reinforcement-learning · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/Breakout Playground.ipynb](DQN/Breakout Playground.ipynb)
- [MC/Blackjack Playground.ipynb](MC/Blackjack Playground.ipynb)
- [README.md](README.md)
- [lib/atari/helpers.py](lib/atari/helpers.py)
- [lib/atari/state_processor.py](lib/atari/state_processor.py)
- [lib/envs/blackjack.py](lib/envs/blackjack.py)
- [lib/envs/discrete.py](lib/envs/discrete.py)
- [lib/envs/gridworld.py](lib/envs/gridworld.py)

</details>



This page provides a technical overview of the reinforcement learning environments used throughout the repository. Environments define the problem space for RL algorithms, specifying states, actions, transition dynamics, and rewards. For information about the algorithms that use these environments, see [Algorithms](#3).

## Environment Interface

All environments in this repository follow the OpenAI Gym interface, which provides a standardized way for agents to interact with environments. This interface consists of several key methods and properties:

```mermaid
flowchart TD
    subgraph "Environment Interface"
        RESET["env.reset()"] -->|"returns"| STATE["Initial State"]
        STATE -->|"input to"| AGENT["Agent Policy"]
        AGENT -->|"selects"| ACTION["Action"]
        ACTION -->|"input to"| STEP["env.step(action)"]
        STEP -->|"returns"| NEXT["State, Reward, Done, Info"]
        NEXT -->|"updates"| AGENT
        RENDER["env.render()"] -->|"visualizes"| ENV["Current Environment State"]
    end
```

Key components:
- `reset()`: Initializes the environment and returns the initial state
- `step(action)`: Takes an action and returns (next_state, reward, done, info)
- `render()`: Creates a visual representation of the current state
- `observation_space`: Defines the structure of observations/states
- `action_space`: Defines the structure of possible actions

Sources: [README.md:10-10]()

## Discrete Environments

The repository includes a base class for environments with discrete state and action spaces in `lib/envs/discrete.py`.

```mermaid
flowchart TD
    subgraph "DiscreteEnv Class"
        INIT["__init__(nS, nA, P, isd)"] --> SEED["seed()"]
        SEED --> RESET["reset()"]
        RESET --> STEP["step(a)"]
    end
    
    subgraph "Key Properties"
        NS["nS: number of states"]
        NA["nA: number of actions"]
        P["P: transition probabilities"]
        ISD["isd: initial state distribution"]
    end
    
    NS --> INIT
    NA --> INIT
    P --> INIT
    ISD --> INIT
```

The `DiscreteEnv` class implements:
- `P[s][a]`: A nested dictionary where `P[s][a]` contains a list of tuples `(probability, nextstate, reward, done)`
- `isd`: Initial state distribution as a vector of probabilities
- Methods for sampling from distributions and transitioning between states

Sources: [lib/envs/discrete.py:1-51]()

## GridWorld Environment

GridWorld is a classic tabular environment from Sutton's RL book where an agent navigates a grid to reach a terminal state.

```mermaid
flowchart TD
    subgraph "GridworldEnv Class Structure"
        INIT["__init__(shape=[4,4])"] -->|"initializes"| P["P[s][a] transition matrix"]
        INIT -->|"initializes"| ISD["isd (initial state distribution)"]
        RENDER["_render(mode='human')"] -->|"displays"| GRID["Grid visualization"]
    end
    
    subgraph "Grid Rendering Example"
        T1["T (Terminal)"] --- O1["o (Empty)"]
        O1 --- O2["o (Empty)"]
        O2 --- X["x (Agent)"]
        X --- O3["o (Empty)"]
        O3 --- T2["T (Terminal)"]
    end
    
    subgraph "Action Constants"
        UP["UP = 0"]
        RIGHT["RIGHT = 1"]
        DOWN["DOWN = 2"]
        LEFT["LEFT = 3"]
    end
    
    DiscreteEnv -->|"parent class"| GridworldEnv
```

Key features:
- Configurable grid dimensions (default 4x4)
- Two terminal states at the top-left and bottom-right corners
- Actions in four directions (UP, RIGHT, DOWN, LEFT)
- Reward of -1 for each step until reaching a terminal state
- Actions that would move off the grid leave the agent in place
- Used primarily for demonstrating Dynamic Programming algorithms that require a known model

Sources: [lib/envs/gridworld.py:12-126]()

## Blackjack Environment

The Blackjack environment simulates the card game blackjack, based on Example 5.1 from Sutton & Barto's book.

```mermaid
flowchart TD
    subgraph "BlackjackEnv Class Structure"
        INIT["__init__(natural=False)"] -->|"defines"| SPACES["observation_space & action_space"]
        STEP["_step(action)"] -->|"processes"| HIT["hit: add card to player"]
        STEP -->|"processes"| STICK["stick: play out dealer's hand"]
        GETOBS["_get_obs()"] -->|"returns"| TUPLE["(player_sum, dealer_card, usable_ace)"]
        RESET["_reset()"] -->|"initializes"| DEAL["player & dealer hands"]
    end
    
    subgraph "Helper Functions"
        DRAWCARD["draw_card(np_random)"] -->|"returns"| CARD["random card (1-10)"]
        SUMHAND["sum_hand(hand)"] -->|"calculates"| TOTAL["hand total (with ace rules)"]
        ISBUST["is_bust(hand)"] -->|"checks if"| OVER["sum > 21"]
    end
    
    subgraph "Actions"
        STICK["STICK = 0"]
        HIT["HIT = 1"]
    end
    
    gym.Env -->|"parent class"| BlackjackEnv
```

Key features:
- Infinite deck (cards drawn with replacement)
- State represented as (player sum, dealer showing card, usable ace flag)
- Two actions: hit (draw a card) or stick (end turn)
- Rewards: +1 for winning, 0 for draw, -1 for losing
- Optional 1.5x reward for natural blackjack
- Used primarily for demonstrating Monte Carlo methods

Sources: [lib/envs/blackjack.py:1-122](), [MC/Blackjack Playground.ipynb:1-218]()

## Atari Environments

The repository uses Atari game environments from OpenAI Gym, with Breakout being the primary example for deep RL implementations.

```mermaid
flowchart TD
    subgraph "Atari Environment Pipeline"
        ENV["gym.make('Breakout-v0')"] -->|"wrapped by"| WRAP["AtariEnvWrapper"]
        WRAP -->|"processed by"| PROC["StateProcessor"]
        PROC -->|"stacked with"| STACK["Frame Stacking Functions"]
    end
    
    subgraph "StateProcessor"
        RGB["input_state (210x160x3)"] -->|"rgb_to_grayscale"| GRAY["grayscale"]
        GRAY -->|"crop_to_bounding_box"| CROP["crop (160x160x1)"]
        CROP -->|"resize_images"| RESIZE["resize (84x84x1)"]
        RESIZE -->|"squeeze"| FINAL["final (84x84)"]
    end
    
    subgraph "Frame Stacking"
        INITIAL["atari_make_initial_state()"] -->|"stacks same frame 4x"| INITSTATE["Initial state (84x84x4)"]
        NEXT["atari_make_next_state()"] -->|"slides window, adds new frame"| NEXTSTATE["Next state (84x84x4)"]
    end
    
    subgraph "AtariEnvWrapper"
        STEPWRAP["step() override"] -->|"implements"| LIFE["End episode on life loss"]
        STEPWRAP -->|"implements"| CLIP["Clip rewards to [-1,1]"]
    end
```

Key components:
- Raw observations are RGB images (210x160x3)
- `StateProcessor` (in `lib/atari/state_processor.py`): TensorFlow-based image preprocessing
- `AtariEnvWrapper` (in `lib/atari/helpers.py`): Modifies environment behavior
- Frame stacking functions to create a history of observations
- Action space for Breakout consists of 6 actions: 'NOOP', 'FIRE', 'RIGHT', 'LEFT', 'RIGHTFIRE', 'LEFTFIRE'
- Used for Deep Q-Network (DQN) and Double DQN implementations

Sources: [lib/atari/state_processor.py:1-28](), [lib/atari/helpers.py:1-31](), [DQN/Breakout Playground.ipynb:1-146]()

## Environment-Algorithm Mapping

The repository demonstrates a progression of algorithms matched to appropriate environments based on their complexity.

```mermaid
flowchart LR
    subgraph "Environments"
        GRID["GridworldEnv"]
        BJ["BlackjackEnv"]
        CLIFF["CliffWalking"]
        MC["MountainCar"]
        ATARI["Atari Games"]
    end
    
    subgraph "Algorithms"
        DP["Dynamic Programming"]
        MCMETHOD["Monte Carlo Methods"]
        TD["Temporal Difference Learning"]
        FA["Function Approximation"]
        DQN["Deep Q-Network"]
        PG["Policy Gradient Methods"]
        A3C["Asynchronous Advantage Actor-Critic"]
    end
    
    GRID -->|"used with"| DP
    BJ -->|"used with"| MCMETHOD
    CLIFF -->|"used with"| TD
    MC -->|"used with"| FA
    MC -->|"used with"| PG
    ATARI -->|"used with"| DQN
    ATARI -->|"used with"| A3C
```

Environment requirements increase with algorithm complexity:
- Tabular methods (Dynamic Programming, basic Monte Carlo) use small, discrete environments
- Function approximation methods use environments with larger or continuous state spaces
- Deep RL methods use environments with high-dimensional observations (images)

This progression provides a structured approach to learning reinforcement learning concepts from basic to advanced.

Sources: [README.md:13-46]()

## Environment Properties

| Environment | State Space | Action Space | Rewards | Terminal Conditions | Model Known? | Primary Algorithm Use |
|-------------|-------------|--------------|---------|---------------------|--------------|----------------------|
| GridWorld | Discrete (position) | Discrete (4 directions) | -1 per step | Reaching terminal state | Yes | Dynamic Programming |
| Blackjack | Discrete (player sum, dealer card, usable ace) | Discrete (hit/stick) | +1 win, 0 draw, -1 lose | Game end | No | Monte Carlo Methods |
| CliffWalking | Discrete (position) | Discrete (4 directions) | -1 per step, -100 for cliff | Reaching goal or cliff | No | SARSA, Q-Learning |
| MountainCar | Continuous (position, velocity) | Discrete/Continuous | -1 per step | Reaching goal | No | Function Approximation, Policy Gradient |
| Atari Games | Image pixels (high-dimensional) | Discrete (game controls) | Game score | Game over, life loss | No | DQN, Double DQN, A3C |

Sources: [README.md:27-46]()

## Environment Wrappers

The repository includes environment wrappers that modify the behavior of standard environments for specific algorithm needs.

```mermaid
flowchart TD
    subgraph "Wrapper Structure"
        BASE["Base Environment"] -->|"wrapped by"| WRAPPER["Environment Wrapper"]
        WRAPPER -->|"modified interface"| AGENT["RL Agent"]
    end
    
    subgraph "AtariEnvWrapper"
        ATARIENV["Atari Environment"] -->|"wrapped by"| AEW["AtariEnvWrapper"]
        AEW -->|"modifies"| STEP["step() method"]
        STEP -->|"implements"| LIFETTERM["Episode termination on life loss"]
        STEP -->|"implements"| CLIPR["Reward clipping to [-1,1]"]
    end
```

Key wrappers:
- `AtariEnvWrapper` in `lib/atari/helpers.py`: Modifies Atari environments to:
  - End episodes when a life is lost (converting to episodic tasks)
  - Clip rewards to [-1,1] range (stabilizing learning)
  - Act as a proxy for all other methods of the wrapped environment

Wrappers are an important tool for standardizing environments across different algorithms and implementing common modifications required for stable learning.

Sources: [lib/atari/helpers.py:3-25]()

---

