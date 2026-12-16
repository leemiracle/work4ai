<!-- source: DeepWiki mcp.deepwiki.com · repo vojtamolda/reinforcement-learning-an-introduction · page 6 Exercise Solutions and Demonstrations · fetched 2026-12-07 -->

# Exercise Solutions and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/exercise06-09.ipynb](chapter06/exercise06-09.ipynb)
- [chapter07/exercise07-02.ipynb](chapter07/exercise07-02.ipynb)
- [chapter07/exercise07-10.ipynb](chapter07/exercise07-10.ipynb)
- [chapter08/exercise08-04.ipynb](chapter08/exercise08-04.ipynb)

</details>



This document covers the Jupyter notebook exercises that demonstrate practical applications of reinforcement learning algorithms through hands-on implementations. These exercises provide empirical comparisons between different algorithmic approaches, analyze data efficiency characteristics, and showcase real-world problem-solving techniques using the core RL algorithms implemented in the repository.

For information about the underlying algorithm implementations, see [Algorithm Implementations](#5.2). For details about custom environments used in these exercises, see [Environment Catalog](#5.1).

## Exercise Notebook Architecture

The exercise solutions are implemented as interactive Jupyter notebooks that combine theoretical concepts with practical demonstrations. Each notebook follows a structured approach to algorithm comparison and empirical analysis.

```mermaid
graph TB
    subgraph "Exercise Categories"
        EX1["TD Learning Experiments"]
        EX2["Planning vs Model-Free"]
        EX3["Off-Policy Efficiency"]
    end
    
    subgraph "Core Components"
        ENV["Gym Environments"]
        ALG["Algorithm Modules"] 
        VIZ["Visualization Tools"]
        POL["Policy Implementations"]
    end
    
    subgraph "Specific Implementations"
        DYNA["dyna.py"]
        TD["td.py"]
        WALK["walk.py"]
        MAZE["maze.py"]
    end
    
    EX1 --> TD
    EX1 --> WALK
    EX2 --> DYNA
    EX2 --> MAZE
    EX3 --> TD
    
    TD --> ALG
    DYNA --> ALG
    WALK --> ENV
    MAZE --> ENV
    
    ALG --> VIZ
    ENV --> POL
```

**Exercise Workflow Architecture**
Sources: [chapter07/exercise07-02.ipynb:36-44](), [chapter08/exercise08-04.ipynb:36-45](), [chapter07/exercise07-10.ipynb:35-42]()

## Temporal Difference Learning Experiments

### TD Error Sum vs Online TD Methods

The TD learning experiments demonstrate the effectiveness of different update strategies for n-step temporal difference learning. The comparison focuses on online updates versus accumulated error sum approaches.

```mermaid
graph LR
    subgraph "Algorithm Variants"
        TD_ONLINE["td_on_policy_prediction<br/>(online=True)"]
        TD_SUM["td_on_policy_prediction<br/>(tderr=True)"]
    end
    
    subgraph "Environment Setup"
        RW["RandomWalk-v0"]
        POL["policy[32,2]"]
        VSTAR["v_star = [1/(size+1)...size/(size+1)]"]
    end
    
    subgraph "Evaluation Metrics"
        RMS["RMS Error Calculation"]
        CONV["Learning Curves"]
    end
    
    TD_ONLINE --> RW
    TD_SUM --> RW
    RW --> POL
    POL --> RMS
    RMS --> CONV
    VSTAR --> RMS
```

**TD Learning Comparison Framework**
Sources: [chapter07/exercise07-02.ipynb:86-96](), [chapter07/exercise07-02.ipynb:110-112]()

The key finding demonstrates that online TD methods significantly outperform TD error sum variants due to the staleness of accumulated errors when states are frequently revisited, as occurs in the Random Walk environment.

### Off-Policy Data Efficiency Analysis

The off-policy experiments evaluate data efficiency between simple importance sampling and more sophisticated off-policy methods using Blackjack value estimation.

```mermaid
graph TB
    subgraph "Policy Definitions"
        TARGET["target[32,11,2,2]<br/>hits_on_20_21"]
        BEHAVIOR["behavior[32,11,2,2]<br/>equal_probable"]
    end
    
    subgraph "Environment Configuration"
        BJ["Blackjack-v0"]
        FRW["FixedResetWrapper"]
        STATE["state_star = (13,2,1)"]
        VSTAR["v_star = -0.27726"]
    end
    
    subgraph "Algorithm Comparison"
        SIMPLE["td_off_policy_prediction<br/>(simpler=True)"]
        COMPLEX["td_off_policy_prediction<br/>(simpler=False)"]
    end
    
    TARGET --> SIMPLE
    TARGET --> COMPLEX
    BEHAVIOR --> SIMPLE
    BEHAVIOR --> COMPLEX
    
    BJ --> FRW
    FRW --> STATE
    STATE --> VSTAR
    
    SIMPLE --> CONV1["Learning Curve 1"]
    COMPLEX --> CONV2["Learning Curve 2"]
```

**Off-Policy Comparison Architecture**
Sources: [chapter07/exercise07-10.ipynb:97-108](), [chapter07/exercise07-10.ipynb:131-139](), [chapter07/exercise07-10.ipynb:153-158]()

## Planning and Model-Based Learning

### Dyna-Q Exploration Bonus Experiments

The planning experiments compare different exploration strategies in Dyna-Q algorithms, specifically examining action-selection versus value-update exploration bonuses.

```mermaid
graph LR
    subgraph "Dyna Algorithms"
        DQ["dyna_q(env, n=50)"]
        DQP["dyna_q_plus(env, n=50, kappa=5e-4)"]
    end
    
    subgraph "Environment"
        SM["ShortcutMaze-v0"]
        SEED["env.seed(3)"]
    end
    
    subgraph "Exploration Strategies"
        VANILLA["Standard Q-Learning Updates"]
        BONUS["Exploration Bonus κ√τ"]
        ACTION["Action-Selection Only"]
        UPDATE["Value-Update Integration"]
    end
    
    subgraph "Performance Metrics"
        CUMREW["Cumulative Reward"]
        POLICY["Policy Visualization"]
        VALUE["Value Function Heatmap"]
    end
    
    DQ --> VANILLA
    DQP --> BONUS
    
    SM --> SEED
    SEED --> DQ
    SEED --> DQP
    
    BONUS --> ACTION
    BONUS --> UPDATE
    
    DQ --> CUMREW
    DQP --> CUMREW
    DQ --> POLICY
    DQP --> POLICY
    DQ --> VALUE
    DQP --> VALUE
```

**Dyna-Q Exploration Framework**
Sources: [chapter08/exercise08-04.ipynb:67-75](), [chapter08/exercise08-04.ipynb:110-141]()

## Implementation Details

### Algorithm Integration Patterns

The exercises demonstrate consistent patterns for algorithm integration and evaluation:

1. **Environment Initialization**: Standardized setup with fixed seeds for reproducible comparisons
2. **Policy Definition**: Structured representation using numpy arrays with shape `[states, actions]`
3. **Performance Tracking**: Systematic collection of learning curves and state value estimates
4. **Visualization**: Consistent plotting frameworks for comparative analysis

The `td_on_policy_prediction` function accepts parameters `(env, policy, n, num_episodes, alpha, tderr)` where the `tderr` flag switches between online updates and TD error sum accumulation.

Sources: [chapter07/exercise07-02.ipynb:91-95]()

### Environment Wrapper Implementations

Custom environment wrappers provide controlled experimental conditions. The `FixedResetWrapper` ensures consistent initial states for Blackjack experiments:

```python
class FixedResetWrapper(gym.ObservationWrapper):
    def reset(self):
        self.env.dealer = [2]  # Deuce
        self.env.player = [1, 2]  # Ace and deuce
        return self.observation(self.env._get_obs())
```

Sources: [chapter07/exercise07-10.ipynb:97-108]()

### Policy Representation Strategies

Target and behavioral policies are represented as 4-dimensional numpy arrays with explicit probability distributions. The target policy for Blackjack implements a deterministic strategy (hit on scores below 20), while the behavioral policy uses equal-probable random action selection.

Sources: [chapter07/exercise07-10.ipynb:131-139]()

## Experimental Results and Analysis

The exercises consistently demonstrate key reinforcement learning principles through empirical validation:

- **Online TD Learning**: Superior stability and convergence compared to batch error accumulation
- **Off-Policy Efficiency**: Advanced importance sampling methods achieve better data utilization
- **Exploration Strategies**: Action-selection bonuses provide more robust exploration than value-update bonuses

Each experiment provides quantitative metrics including RMS error evolution, cumulative reward progression, and policy convergence analysis, supporting the theoretical foundations with practical evidence.

Sources: [chapter07/exercise07-02.ipynb:125-147](), [chapter07/exercise07-10.ipynb:153-158](), [chapter08/exercise08-04.ipynb:153-157]()

---

