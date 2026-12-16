<!-- source: DeepWiki mcp.deepwiki.com · repo ShangtongZhang/reinforcement-learning-an-introduction · page 2 Multi-armed Bandits · fetched 2026-11-13 -->

# Multi-armed Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)
- [images/figure_2_1.png](images/figure_2_1.png)
- [images/figure_2_2.png](images/figure_2_2.png)

</details>



## Purpose and Scope

This document explains the implementation of multi-armed bandit algorithms from Chapter 2 of Sutton & Barto's "Reinforcement Learning: An Introduction". The code provides a framework for experimenting with various bandit strategies including epsilon-greedy, UCB (Upper Confidence Bound), and gradient-based methods. It also includes facilities for simulating these algorithms and reproducing the figures from the textbook.

Sources: [chapter02/ten_armed_testbed.py:1-245]()

## Bandit Environment Implementation

The implementation centers around the `Bandit` class which models a k-armed bandit problem. Each bandit has k actions (arms), each associated with a reward distribution. The agent must learn which actions yield the highest rewards through repeated interaction.

### Bandit Class Structure

```mermaid
classDiagram
    class Bandit {
        +k: int
        +epsilon: float
        +initial: float
        +step_size: float
        +sample_averages: bool
        +UCB_param: float
        +gradient: bool
        +gradient_baseline: bool
        +q_true: array
        +q_estimation: array
        +action_count: array
        +time: int
        +reset()
        +act()
        +step(action)
    }
```

Sources: [chapter02/ten_armed_testbed.py:19-98]()

### Configuration Parameters

The `Bandit` constructor takes several parameters that configure which algorithm will be used:

```python
def __init__(self, k_arm=10, epsilon=0., initial=0., step_size=0.1, sample_averages=False, 
             UCB_param=None, gradient=False, gradient_baseline=False, true_reward=0.):
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `k_arm` | int | Number of arms (default: 10) |
| `epsilon` | float | Probability for exploration in epsilon-greedy algorithm |
| `initial` | float | Initial estimation value for each action |
| `step_size` | float | Constant step size for updating estimates |
| `sample_averages` | bool | Whether to use sample averages instead of constant step size |
| `UCB_param` | float | Parameter for UCB algorithm (None = don't use UCB) |
| `gradient` | bool | Whether to use gradient bandit algorithm |
| `gradient_baseline` | bool | Whether to use average reward as baseline |
| `true_reward` | float | Mean of the true reward distributions |

Sources: [chapter02/ten_armed_testbed.py:28-41]()

### Bandit Initialization

When a bandit is reset, it initializes:
- `q_true`: True action values drawn from N(true_reward, 1)
- `q_estimation`: Initial estimates of action values (typically 0 or optimistic)
- `action_count`: Counters for how many times each action has been selected
- `best_action`: Index of the action with highest true value

Sources: [chapter02/ten_armed_testbed.py:43-55]()

## Action Selection Strategies

The `act()` method implements different strategies for selecting actions based on the current configuration:

```mermaid
flowchart TD
    A["Bandit.act()"] --> B{"rand() < epsilon?"}
    B -->|"Yes"| C["Random Action"]
    B -->|"No"| D{"UCB_param != null?"}
    D -->|"Yes"| E["UCB Selection"]
    D -->|"No"| F{"gradient?"}
    F -->|"Yes"| G["Softmax Selection"]
    F -->|"No"| H["Greedy Selection"]
    C --> I["Return Selected Action"]
    E --> I
    G --> I
    H --> I
```

Sources: [chapter02/ten_armed_testbed.py:58-74]()

### Epsilon-Greedy

With probability ε, selects a random action (exploration); otherwise selects the action with the highest estimated value (exploitation):

```python
if np.random.rand() < self.epsilon:
    return np.random.choice(self.indices)
```

Sources: [chapter02/ten_armed_testbed.py:59-60]()

### Upper Confidence Bound (UCB)

Selects actions based on their estimated values plus an exploration bonus that's proportional to the uncertainty in the estimate:

```python
UCB_estimation = self.q_estimation + \
    self.UCB_param * np.sqrt(np.log(self.time + 1) / (self.action_count + 1e-5))
q_best = np.max(UCB_estimation)
return np.random.choice(np.where(UCB_estimation == q_best)[0])
```

Sources: [chapter02/ten_armed_testbed.py:62-66]()

### Gradient Bandit

Maintains a numerical preference for each action and selects actions with a softmax probability distribution:

```python
exp_est = np.exp(self.q_estimation)
self.action_prob = exp_est / np.sum(exp_est)
return np.random.choice(self.indices, p=self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:68-71]()

### Greedy Selection

Always selects the action with the highest estimated value:

```python
q_best = np.max(self.q_estimation)
return np.random.choice(np.where(self.q_estimation == q_best)[0])
```

Sources: [chapter02/ten_armed_testbed.py:73-74]()

## Value Update Methods

After taking an action and receiving a reward, the bandit updates its value estimates using the `step()` method:

```mermaid
flowchart TD
    A["Bandit.step(action)"] --> B["Generate reward ~ N(q_true[action], 1)"]
    B --> C["Increment time and action count"]
    C --> D["Update average_reward"]
    D --> E{"sample_averages?"}
    E -->|"Yes"| F["Update using sample average"]
    E -->|"No"| G{"gradient?"}
    G -->|"Yes"| H["Determine baseline"]
    H --> I["Update preferences using gradient"]
    G -->|"No"| J["Update using constant step size"]
    F --> K["Return reward"]
    I --> K
    J --> K
```

Sources: [chapter02/ten_armed_testbed.py:77-98]()

### Sample Averages

Updates action value estimates using the average of all rewards received for that action:

```python
self.q_estimation[action] += (reward - self.q_estimation[action]) / self.action_count[action]
```

Sources: [chapter02/ten_armed_testbed.py:85-86]()

### Gradient Updates

For gradient bandits, updates the preference values using stochastic gradient ascent:

```python
one_hot = np.zeros(self.k)
one_hot[action] = 1
if self.gradient_baseline:
    baseline = self.average_reward
else:
    baseline = 0
self.q_estimation += self.step_size * (reward - baseline) * (one_hot - self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:87-94]()

### Constant Step Size

Updates action value estimates using a constant step size (alpha):

```python
self.q_estimation[action] += self.step_size * (reward - self.q_estimation[action])
```

Sources: [chapter02/ten_armed_testbed.py:96-97]()

## Simulation Framework

The `simulate()` function provides a framework for evaluating and comparing bandit algorithms:

```mermaid
flowchart TD
    A["simulate(runs, time, bandits)"] --> B["Initialize results arrays"]
    B --> C["For each bandit"]
    C --> D["For each run"]
    D --> E["Reset bandit"]
    E --> F["For each time step"]
    F --> G["Select action"]
    G --> H["Get reward"]
    H --> I["Record if optimal action"]
    I --> J{"More time steps?"}
    J -->|"Yes"| F
    J -->|"No"| K{"More runs?"}
    K -->|"Yes"| D
    K -->|"No"| L{"More bandits?"}
    L -->|"Yes"| C
    L -->|"No"| M["Calculate statistics"]
    M --> N["Return results"]
```

Sources: [chapter02/ten_armed_testbed.py:101-115]()

## Reproducing Textbook Figures

The repository includes functions to reproduce the figures from the textbook:

### Figure 2.1: Reward Distributions

Visualizes reward distributions for a 10-armed testbed.

```python
def figure_2_1():
    plt.violinplot(dataset=np.random.randn(200, 10) + np.random.randn(10))
    plt.xlabel("Action")
    plt.ylabel("Reward distribution")
```

Sources: [chapter02/ten_armed_testbed.py:118-123]()

### Figure 2.2: Comparing Epsilon-Greedy Strategies

Compares performance of different ε-greedy strategies (ε = 0, 0.01, 0.1):

```python
def figure_2_2(runs=2000, time=1000):
    epsilons = [0, 0.1, 0.01]
    bandits = [Bandit(epsilon=eps, sample_averages=True) for eps in epsilons]
    best_action_counts, rewards = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:126-148]()

### Figure 2.3: Optimistic Initialization vs. Epsilon-Greedy

Compares optimistic initial value (Q = 5, ε = 0) with realistic initial value (Q = 0, ε = 0.1):

```python
def figure_2_3(runs=2000, time=1000):
    bandits = []
    bandits.append(Bandit(epsilon=0, initial=5, step_size=0.1))
    bandits.append(Bandit(epsilon=0.1, initial=0, step_size=0.1))
    best_action_counts, _ = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:151-164]()

### Figure 2.4: UCB vs. Epsilon-Greedy

Compares UCB (c = 2) with ε-greedy (ε = 0.1):

```python
def figure_2_4(runs=2000, time=1000):
    bandits = []
    bandits.append(Bandit(epsilon=0, UCB_param=2, sample_averages=True))
    bandits.append(Bandit(epsilon=0.1, sample_averages=True))
    _, average_rewards = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:167-180]()

### Figure 2.5: Gradient Bandit with/without Baseline

Compares gradient bandit algorithms with and without baseline, using different step sizes:

```python
def figure_2_5(runs=2000, time=1000):
    bandits = []
    bandits.append(Bandit(gradient=True, step_size=0.1, gradient_baseline=True, true_reward=4))
    bandits.append(Bandit(gradient=True, step_size=0.1, gradient_baseline=False, true_reward=4))
    bandits.append(Bandit(gradient=True, step_size=0.4, gradient_baseline=True, true_reward=4))
    bandits.append(Bandit(gradient=True, step_size=0.4, gradient_baseline=False, true_reward=4))
    best_action_counts, _ = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:183-202]()

### Figure 2.6: Parameter Study

Compares performance across different parameter values for each algorithm type:

```python
def figure_2_6(runs=2000, time=1000):
    labels = ['epsilon-greedy', 'gradient bandit', 'UCB', 'optimistic initialization']
    generators = [lambda epsilon: Bandit(epsilon=epsilon, sample_averages=True),
                  lambda alpha: Bandit(gradient=True, step_size=alpha, gradient_baseline=True),
                  lambda coef: Bandit(epsilon=0, UCB_param=coef, sample_averages=True),
                  lambda initial: Bandit(epsilon=0, initial=initial, step_size=0.1)]
    parameters = [np.arange(-7, -1, dtype=np.float),
                  np.arange(-5, 2, dtype=np.float),
                  np.arange(-4, 3, dtype=np.float),
                  np.arange(-2, 3, dtype=np.float)]
    # Create bandits and simulate...
```

Sources: [chapter02/ten_armed_testbed.py:205-236]()

## Running the Experiments

To run all experiments and generate the figures:

```python
if __name__ == '__main__':
    figure_2_1()
    figure_2_2()
    figure_2_3()
    figure_2_4()
    figure_2_5()
    figure_2_6()
```

Sources: [chapter02/ten_armed_testbed.py:238-244]()

## Algorithm Selection Guide

This table summarizes when to use each of the implemented algorithms:

| Algorithm | Configuration | Best For |
|-----------|--------------|----------|
| ε-greedy | `epsilon=0.1` | Simple problems, baseline comparison |
| Optimistic initialization | `epsilon=0, initial=5` | Encouraging early exploration |
| UCB | `epsilon=0, UCB_param=2` | Optimal exploration-exploitation balance |
| Gradient bandit | `gradient=True, step_size=0.1` | Problems where value estimates are not meaningful |
| Gradient w/baseline | `gradient=True, gradient_baseline=True` | High-variance reward environments |

Sources: [chapter02/ten_armed_testbed.py:126-236]()

---

