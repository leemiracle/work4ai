<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 11 Multi-Armed Bandits Example · fetched 2026-11-19 -->

# Multi-Armed Bandits Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter6_Priorities/other_strats.py](Chapter6_Priorities/other_strats.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Multi-Armed Bandit (MAB) problem implementation in the repository. It covers the Bayesian solution to the problem, the underlying code structure, and various bandit strategies implemented. The MAB example serves as a practical application of Bayesian methods for decision-making under uncertainty.

## Problem Overview

The Multi-Armed Bandit problem is a classic decision-making scenario where a gambler must choose between multiple slot machines (bandits), each with an unknown probability of success. The goal is to maximize the total reward by balancing exploration (trying different bandits to learn their probabilities) and exploitation (playing the bandit with the highest expected payoff).

```mermaid
flowchart LR
    G["Gambler"] --> D["Decision Phase"]
    D -->|"Choose Bandit"| B["Bandits"]
    B --> R["Result: Win/Loss"]
    R --> U["Update Knowledge"]
    U --> D
```

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Implementation Architecture

The implementation consists of two main classes that model the Multi-Armed Bandit problem:

```mermaid
classDiagram
    class Bandits {
        +p_array: np.array
        +optimal: int
        +pull(i): bool
        +__len__(): int
    }
    
    class GeneralBanditStrat {
        +bandits: Bandits
        +wins: np.array
        +trials: np.array
        +N: int
        +choices: list
        +score: list
        +choice_function: function
        +sample_bandits(n): void
    }
    
    GeneralBanditStrat --> Bandits: uses
```

Sources: [Chapter6_Priorities/other_strats.py:11-63](), [Chapter6_Priorities/other_strats.py:104-124]()

### Bandits Class

The `Bandits` class represents a collection of bandit machines, each with a fixed (but unknown to the algorithm) probability of success.

Key components:
- Initialize with an array of probabilities
- The `pull` method simulates pulling the arm of a specific bandit
- Keeps track of the optimal bandit (for evaluation purposes)

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

### GeneralBanditStrat Class

The `GeneralBanditStrat` class implements the learning strategy to solve the MAB problem. This is the primary class users interact with to test different bandit strategies.

Key components:
- Maintains state about wins and trials for each bandit
- Uses a pluggable `choice_function` to determine which bandit to pull
- Records choices and scores through time
- The `sample_bandits` method runs the strategy for n iterations

Sources: [Chapter6_Priorities/other_strats.py:11-63]()

## Bandit Strategies

The implementation provides several strategy functions that can be used with the `GeneralBanditStrat` class:

```mermaid
flowchart TD
    GBS["GeneralBanditStrat"]
    
    GBS --> CF["choice_function"]
    
    CF --> BBC["bayesian_bandit_choice()"]
    CF --> MM["max_mean()"]
    CF --> LCC["lower_credible_choice()"]
    CF --> UCC["upper_credible_choice()"]
    CF --> RC["random_choice()"]
    CF --> UCB["ucb_bayes()"]
    
    BBC -->|"Beta sampling"| Select["Select bandit"]
    MM -->|"Max observed mean"| Select
    LCC -->|"Lower bound"| Select
    UCC -->|"Upper bound"| Select
    RC -->|"Random"| Select
    UCB -->|"Upper confidence"| Select
```

Sources: [Chapter6_Priorities/other_strats.py:66-103]()

### Strategy Options

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| Bayesian Bandit | Draws samples from Beta distribution based on observed wins and trials | [Chapter6_Priorities/other_strats.py:66-67]() |
| Max Mean | Selects the bandit with highest observed win rate | [Chapter6_Priorities/other_strats.py:69-71]() |
| Lower Credible Choice | Selects based on lower bound of confidence interval | [Chapter6_Priorities/other_strats.py:73-79]() |
| Upper Credible Choice | Selects based on upper bound of confidence interval | [Chapter6_Priorities/other_strats.py:81-87]() |
| Random Choice | Selects a random bandit | [Chapter6_Priorities/other_strats.py:89-90]() |
| UCB Bayes | Uses Bayesian Upper Confidence Bound | [Chapter6_Priorities/other_strats.py:93-99]() |

### Bayesian Bandit Strategy

The Bayesian Bandit strategy (also known as Thompson Sampling) is the primary Bayesian approach implemented. It models each bandit's win probability with a Beta distribution:

```mermaid
flowchart LR
    Prior["Prior: Beta(1,1)"] --> Posterior["Posterior: Beta(1+wins, 1+losses)"]
    Posterior --> Sample["Sample from each bandit's posterior"]
    Sample --> Select["Select bandit with highest sample"]
    Select --> Pull["Pull selected bandit"]
    Pull --> Update["Update wins/trials"]
    Update --> Posterior
```

In this approach:
1. Each bandit starts with a uniform prior: Beta(1,1)
2. After observing wins and losses, the posterior becomes Beta(1+wins, 1+trials-wins)
3. To make a choice, a random sample is drawn from each bandit's posterior
4. The bandit with the highest sample is selected

Sources: [Chapter6_Priorities/other_strats.py:66-67]()

## Example Usage Flow

The following diagram illustrates the typical usage flow:

```mermaid
sequenceDiagram
    participant User
    participant Bandits
    participant Strategy as GeneralBanditStrat
    
    User->>Bandits: Create with probabilities
    User->>Strategy: Initialize with bandits and choice function
    loop n times
        Strategy->>Strategy: Apply choice function
        Strategy->>Bandits: pull(choice)
        Bandits-->>Strategy: result (win/loss)
        Strategy->>Strategy: Update wins/trials
    end
    User->>Strategy: Access performance metrics
```

Sources: [Chapter6_Priorities/other_strats.py:11-63](), [Chapter6_Priorities/other_strats.py:104-124]()

## Performance Comparison

Different strategies have different exploration-exploitation trade-offs:
- **Random**: Pure exploration, no exploitation
- **Max Mean**: Greedy approach, mostly exploitation
- **Bayesian Bandit**: Balanced approach that naturally transitions from exploration to exploitation
- **UCB Bayes**: More aggressive exploration with theoretical guarantees
- **Credible Interval approaches**: Risk-sensitive strategies

The Bayesian approach is particularly powerful because it naturally balances exploration and exploitation based on uncertainty, and this uncertainty decreases as more data is collected.

Sources: [Chapter6_Priorities/other_strats.py:66-103]()

## Implementation Details

### GeneralBanditStrat Initialization and Sampling

The `GeneralBanditStrat` class is initialized with a `Bandits` instance and a choice function. The sampling process works as follows:

1. For each iteration:
   - Call the choice function to select a bandit
   - Pull the selected bandit's arm and observe the result
   - Update the wins and trials counters
   - Record the choice and result

The state maintained includes:
- `wins`: Number of successful pulls for each bandit
- `trials`: Total number of pulls for each bandit
- `N`: Total number of pulls across all bandits
- `choices`: History of bandit selections
- `score`: History of results (0 or 1)

Sources: [Chapter6_Priorities/other_strats.py:11-63]()

### Bandits Simulation

The `Bandits` class simulates the bandits with fixed probabilities:

1. Initialize with an array of success probabilities
2. When `pull(i)` is called, generates a random number and compares it to the probability
3. Returns 1 (win) or 0 (loss) based on the comparison

The `optimal` attribute identifies which bandit has the highest success probability (for evaluation purposes only, not used by the strategies).

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Conclusion

The Multi-Armed Bandit example demonstrates practical applications of Bayesian methods for sequential decision-making under uncertainty. The implementation allows for easy comparison of different strategies, showcasing the effectiveness of Bayesian approaches in balancing exploration and exploitation.

The example's modular design with pluggable strategy functions makes it a valuable educational tool for understanding the trade-offs in decision-making algorithms. It also serves as a foundation for more complex reinforcement learning algorithms.

---

