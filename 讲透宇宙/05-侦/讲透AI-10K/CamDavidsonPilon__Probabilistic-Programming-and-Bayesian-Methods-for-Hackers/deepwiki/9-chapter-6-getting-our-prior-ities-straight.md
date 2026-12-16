<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 9 Chapter 6: Getting our Prior-ities Straight · fetched 2026-11-19 -->

# Chapter 6: Getting our Prior-ities Straight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter6_Priorities/other_strats.py](Chapter6_Priorities/other_strats.py)

</details>



## Purpose and Scope

This chapter focuses on the critical role of prior distributions in Bayesian modeling and explores different approaches to prior selection. It builds upon the concepts introduced in [Chapter 5: Loss Functions](#8) and demonstrates how thoughtful selection of priors can significantly impact model performance and inference. The chapter uses the Multi-Armed Bandit problem as a practical case study to illustrate these concepts.

For information about applying Bayesian methods to machine learning problems, see [Chapter 7: Bayesian Machine Learning](#10).

## The Importance of Priors in Bayesian Modeling

In Bayesian statistics, the prior distribution represents our beliefs about parameters before observing any data. Prior selection is not merely a mathematical formality but a fundamental aspect that affects posterior inference, decision-making, and model performance.

This chapter explores:
- The philosophical and mathematical foundations of priors
- Different types of priors (informative, uninformative, weakly informative)
- Methods for selecting appropriate priors based on domain knowledge
- The impact of prior selection on posterior distributions and decision-making
- Practical strategies for implementing priors in probabilistic programming

```mermaid
flowchart LR
    subgraph "Prior Selection Process"
        A["Domain Knowledge"] --> B["Prior Formulation"]
        B --> C["Model Implementation"]
        C --> D["Posterior Inference"]
        D --> E["Decision Making"]
        E --> F["Model Evaluation"]
        F --> |"Refine"| B
    end
```

Sources: [Chapter6_Priorities/other_strats.py:66-101]()

## The Multi-Armed Bandit Problem

The Multi-Armed Bandit problem serves as an excellent case study for understanding the importance of priors. This problem involves a decision-maker who must choose between multiple options (arms) with unknown reward probabilities, balancing exploration (learning about the arms) and exploitation (selecting the best-known arm).

```mermaid
flowchart TD
    subgraph "Multi-Armed Bandit Framework"
        A["Agent"] --> B["Choose Arm"]
        B --> C["Receive Reward"]
        C --> D["Update Beliefs"]
        D --> B
    end

    subgraph "Bayesian Approach"
        E["Prior Distribution\nBeta(1,1)"] --> F["Observe Outcome"]
        F --> G["Update to Posterior\nBeta(1+wins, 1+trials-wins)"]
        G --> H["Make Decision Based on Posterior"]
        H --> F
    end
```

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Implementation Architecture

The chapter implements various strategies for the Multi-Armed Bandit problem, centered around a `GeneralBanditStrat` class that serves as the framework for testing different decision strategies.

```mermaid
classDiagram
    class GeneralBanditStrat {
        +bandits
        +wins[]
        +trials[]
        +N
        +choices[]
        +score[]
        +choice_function
        +__init__(bandits, choice_function)
        +sample_bandits(n)
    }
    
    class Bandits {
        +p[]
        +optimal
        +__init__(p_array)
        +pull(i)
        +__len__()
    }
    
    class ChoiceFunctions {
        <<interface>>
        +bayesian_bandit_choice()
        +max_mean()
        +lower_credible_choice()
        +upper_credible_choice()
        +random_choice()
        +ucb_bayes()
    }
    
    GeneralBanditStrat --> Bandits : uses
    GeneralBanditStrat --> ChoiceFunctions : implements
```

Sources: [Chapter6_Priorities/other_strats.py:11-63](), [Chapter6_Priorities/other_strats.py:104-124]()

## Choice Strategies and Prior Selection

The implementation includes several strategies that demonstrate different approaches to using priors for decision-making:

### 1. Bayesian Bandit Choice

This strategy uses the Beta distribution as a conjugate prior for the Bernoulli distribution (representing wins/losses). It samples from the posterior distribution and selects the arm with the highest sample value.

```mermaid
flowchart LR
    A["Beta Prior\nBeta(1,1)"] --> B["Observe Outcomes\nwins and trials"]
    B --> C["Update to Beta Posterior\nBeta(1+wins, 1+trials-wins)"]
    C --> D["Sample from Posterior\nfor Each Arm"]
    D --> E["Choose Arm with\nHighest Sample Value"]
```

Sources: [Chapter6_Priorities/other_strats.py:66-67]()

### 2. Other Decision Strategies

The implementation includes several alternative strategies that showcase different ways to use posterior distributions for decision-making:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| `max_mean` | Selects the arm with highest observed win proportion | [Chapter6_Priorities/other_strats.py:69-71]() |
| `lower_credible_choice` | Selects the arm with the best lower bound of credible interval | [Chapter6_Priorities/other_strats.py:73-79]() |
| `upper_credible_choice` | Selects the arm with the best upper bound of credible interval | [Chapter6_Priorities/other_strats.py:81-87]() |
| `random_choice` | Selects a random arm (baseline strategy) | [Chapter6_Priorities/other_strats.py:89-90]() |
| `ucb_bayes` | Uses Upper Confidence Bound with Bayesian approach | [Chapter6_Priorities/other_strats.py:93-99]() |

Sources: [Chapter6_Priorities/other_strats.py:69-101]()

## The `GeneralBanditStrat` Class

The `GeneralBanditStrat` class provides a framework for testing different bandit strategies:

```mermaid
flowchart TB
    subgraph "GeneralBanditStrat Implementation"
        A["Initialize\nwins, trials arrays"] --> B["Accept choice_function\nas strategy"]
        B --> C["sample_bandits method"]
        C --> D["Apply choice_function\nto select arm"]
        D --> E["Pull selected arm"]
        E --> F["Update wins, trials\nand other statistics"]
        F --> G["Return to step D\nfor next iteration"]
    end
```

The class tracks:
- Wins for each arm (`wins`)
- Number of trials for each arm (`trials`)
- Total number of samples (`N`)
- Historical choices (`choices`)
- Historical scores (`score`)

It accepts a custom choice function that determines the arm selection strategy, allowing for flexible experimentation with different prior-based approaches.

Sources: [Chapter6_Priorities/other_strats.py:11-63]()

## The `Bandits` Class

The `Bandits` class represents the multi-armed bandit environment:

```mermaid
flowchart LR
    subgraph "Bandits Implementation"
        A["Initialize with\nprobability array"] --> B["Track optimal arm"]
        B --> C["pull method\nreturns 0 or 1"]
    end
```

The class:
- Maintains an array of true probabilities for each arm
- Identifies the optimal arm (highest probability)
- Provides a `pull` method that returns a reward based on the probability of the selected arm

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Bayesian Strategy Implementation Details

The Bayesian bandit strategy uses the Beta distribution as a conjugate prior for the Bernoulli distribution:

1. Each arm starts with a Beta(1,1) prior (uniform distribution)
2. As outcomes are observed, the posterior is updated to Beta(1+wins, 1+trials-wins)
3. For decision-making, a sample is drawn from each arm's posterior distribution
4. The arm with the highest sample is selected

This approach naturally balances exploration and exploitation:
- Arms with less data have wider distributions, increasing the chance of being selected (exploration)
- Arms with more positive data have distributions shifted higher, also increasing selection chance (exploitation)

```mermaid
graph TD
    subgraph "Bayesian Bandit Decision Process"
        A["For each arm i"] --> B["Sample from Beta(1+wins[i], 1+trials[i]-wins[i])"]
        B --> C["Select arm with highest sample value"]
    end
```

Sources: [Chapter6_Priorities/other_strats.py:66-67]()

## Alternative Strategies

### UCB Bayes

The Upper Confidence Bound (UCB) Bayesian approach:
- Uses the Beta distribution's percentile point function (ppf)
- Selects increasingly conservative confidence levels as more trials are conducted
- Chooses the arm with the highest upper bound at the current confidence level

```python
def ucb_bayes(self):
    alpha = 1 - 1./((self.N+1))
    return np.argmax(beta.ppf(alpha, 1 + self.wins, 1 + self.trials - self.wins))
```

Sources: [Chapter6_Priorities/other_strats.py:93-99]()

### Credible Interval Approaches

The lower and upper credible choice strategies use credible intervals to make decisions:

```mermaid
flowchart TD
    A["Compute credible interval\nfor each arm"] --> B["lower_credible_choice:\nSelect arm with highest lower bound"]
    A --> C["upper_credible_choice:\nSelect arm with highest upper bound"]
```

These strategies relate to concepts from [Chapter 5: Loss Functions](#8), specifically the use of credible intervals for decision-making.

Sources: [Chapter6_Priorities/other_strats.py:73-87]()

## Practical Considerations for Prior Selection

When selecting priors for Bayesian models, consider:

1. **Domain knowledge**: Incorporate existing knowledge about parameters
2. **Sensitivity analysis**: Test how different priors affect your conclusions
3. **Regularization**: Use priors to prevent overfitting in complex models
4. **Computational efficiency**: Choose conjugate priors when possible
5. **Default priors**: Use established defaults when limited information is available

```mermaid
flowchart TD
    A["Prior Selection Considerations"] --> B["Domain Knowledge"]
    A --> C["Sensitivity Analysis"]
    A --> D["Regularization Needs"]
    A --> E["Computational Constraints"]
    A --> F["Default/Reference Priors"]
    
    B --> G["Informative Prior"]
    C --> H["Multiple Prior Analysis"]
    D --> I["Weakly Informative Prior"]
    E --> J["Conjugate Prior"]
    F --> K["Uninformative Prior"]
```

Sources: [Chapter6_Priorities/other_strats.py:66-101]()

## Summary

Chapter 6 emphasizes the importance of thoughtful prior selection in Bayesian modeling through:

1. Exploring theoretical foundations of prior distributions
2. Demonstrating multiple strategies for using priors in decision-making
3. Implementing the Multi-Armed Bandit problem as a case study
4. Comparing different choice strategies based on Bayesian principles
5. Providing a flexible framework for experimenting with custom strategies

The chapter illustrates how proper prior selection can significantly impact model performance and the balance between exploration and exploitation in sequential decision problems.

---

