<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 6 Examples and Tutorials · fetched 2026-12-07 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/counts.ipynb](docs/notebooks/counts.ipynb)
- [docs/notebooks/demo.ipynb](docs/notebooks/demo.ipynb)
- [docs/notebooks/hybrid-bandits.ipynb](docs/notebooks/hybrid-bandits.ipynb)
- [docs/usage.rst](docs/usage.rst)

</details>



This page provides practical examples and step-by-step tutorials for implementing multi-armed bandits using the bayesianbandits library. The examples progress from basic non-contextual bandits to advanced contextual scenarios, demonstrating key concepts like exploration-exploitation tradeoffs, Bayesian updating, and production deployment patterns.

For conceptual background on agents, learners, and policies, see [Core Concepts](#2). For feature engineering and preprocessing capabilities, see [Feature Engineering](#4). For production deployment patterns, see [Advanced Usage](#5).

## Overview of Tutorial Progression

The tutorials follow a structured learning path designed to build understanding incrementally:

```mermaid
graph TD
    A["Basic Demo"] --> B["Contextual Bandits"]
    B --> C["Advanced Patterns"]
    A --> D["Policy Comparison"]
    C --> E["Production Deployment"]
    
    A --> F["6.1 Email Click-Through"]
    B --> G["6.2 Contextual & Offline Learning"]
    
    F --> H["ThompsonSampling + DirichletClassifier"]
    G --> I["UpperConfidenceBound + GammaRegressor"]
    I --> J["ContextualAgent"]
```

**Tutorial 6.1: Basic Demo** demonstrates fundamental bandit concepts using a simple two-armed bandit for email marketing optimization. **Tutorial 6.2: Contextual Bandits** extends this to incorporate user demographics and demonstrates offline learning from historical data.

Sources: [docs/usage.rst:8-18](), [docs/notebooks/demo.ipynb:8-23](), [docs/notebooks/counts.ipynb:8-21]()

## Core Bandit Workflow

All bandit implementations follow a consistent pull-update cycle that forms the foundation of online learning:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Environment
    participant Learner
    
    User->>Agent: "pull(context?)"
    Agent->>Learner: "sample() from posterior"
    Learner->>Agent: "arm predictions"
    Agent->>User: "selected action_token"
    User->>Environment: "execute action"
    Environment->>User: "observe reward"
    User->>Agent: "update(context?, reward)"
    Agent->>Learner: "partial_fit(reward)"
    Learner->>Learner: "update posterior"
```

The workflow involves three main code entities: `Agent` handles action selection, `Learner` performs Bayesian updating, and `Policy` balances exploration-exploitation. Each `Arm` combines an `action_token`, `learner`, and optional `reward_function`.

Sources: [docs/notebooks/demo.ipynb:149-166](), [docs/notebooks/counts.ipynb:103-111]()

## Basic Demo: Email Click-Through Optimization

The foundational tutorial demonstrates Thompson Sampling for A/B testing email layouts. This example uses a two-armed bandit to optimize click-through rates between status quo and proposed email designs.

### Problem Setup and Oracle

The demo creates an `EmailOracle` that simulates user responses to different email layouts:

```mermaid
graph LR
    EmailOracle["EmailOracle"] --> StatusQuo["status_quo_action()"]
    EmailOracle --> NewProposal["new_proposed_action()"]
    StatusQuo --> BernoulliReward["Bernoulli(0.05)"]
    NewProposal --> BernoulliReward2["Bernoulli(0.08)"]
    BernoulliReward --> Conversion["'C' or 'N'"]
    BernoulliReward2 --> Conversion
```

The oracle provides a realistic simulation where the new proposal has a small but meaningful lift over the status quo (8% vs 5% conversion rate).

Sources: [docs/notebooks/demo.ipynb:34-58]()

### Agent Configuration

The bandit uses `DirichletClassifier` learners with uninformative priors and `ThompsonSampling` policy:

```mermaid
graph TD
    Agent --> Arms["arms: List[Arm]"]
    Agent --> Policy["policy: ThompsonSampling"]
    
    Arms --> Arm1["Arm(EMAIL_STATUS_QUO)"]
    Arms --> Arm2["Arm(EMAIL_NEW_PROPOSAL)"]
    
    Arm1 --> Learner1["DirichletClassifier(alphas={'C': 0.5, 'N': 0.5})"]
    Arm2 --> Learner2["DirichletClassifier(alphas={'C': 0.5, 'N': 0.5})"]
    
    Arm1 --> RewardFunc["reward_func"]
    Arm2 --> RewardFunc
```

The `DirichletClassifier` uses conjugate priors for analytical Bayesian updates, while `ThompsonSampling` samples from posterior distributions to balance exploration and exploitation.

Sources: [docs/notebooks/demo.ipynb:89-166]()

### Batch Operations

The tutorial demonstrates both online and batch learning patterns. The batch approach simulates realistic deployment where feedback arrives in batches:

```mermaid
graph TD
    Week["Weekly Batch"] --> Actions["Pull 100 actions"]
    Actions --> Execute["Execute in environment"]
    Execute --> Feedback["Collect feedback"]
    Feedback --> Update["Batch update agent"]
    Update --> Week
    
    Update --> SelectArm["select_for_update(action_token)"]
    SelectArm --> UpdateLearner["update(reward)"]
```

This pattern is essential for production systems where rewards may be delayed or collected in batches.

Sources: [docs/notebooks/demo.ipynb:275-292]()

## Contextual Bandits and Count Data

The second tutorial extends to contextual bandits using count data, demonstrating how to incorporate user demographics and different reward distributions.

### Contextual Problem Setup

The example optimizes web storefront transactions using demographic context:

```mermaid
graph TD
    ContextualAgent --> ContextArms["context_arms"]
    ContextualAgent --> UCBPolicy["UpperConfidenceBound(0.84)"]
    
    ContextArms --> StatusQuoArm["Arm(STATUS_QUO)"]
    ContextArms --> ProposalArm["Arm(NEW_PROPOSAL)"]
    
    StatusQuoArm --> GammaLearner1["GammaRegressor(alpha=20, beta=1)"]
    ProposalArm --> GammaLearner2["GammaRegressor(alpha=20, beta=1)"]
    
    Context["X = demographics"] --> Pull["pull(X)"]
    Pull --> Action["action_token"]
    Action --> Reward["Poisson(λ) transactions"]
    Reward --> UpdateContext["update(X, reward)"]
```

The `ContextualAgent` learns separate models for each demographic segment, allowing personalized decision-making based on user characteristics.

Sources: [docs/notebooks/counts.ipynb:201-244]()

### Policy Comparison

The tutorial compares `ThompsonSampling` and `UpperConfidenceBound` policies:

```mermaid
graph LR
    ThompsonSampling["ThompsonSampling"] --> Sample["sample() from posterior"]
    UpperConfidenceBound["UpperConfidenceBound(confidence)"] --> UCB["μ + confidence_interval"]
    
    Sample --> Exploration["Natural exploration"]
    UCB --> ConfidenceInterval["Systematic exploration"]
    
    Exploration --> Dirichlet["Works with DirichletClassifier"]
    ConfidenceInterval --> Gamma["Works with GammaRegressor"]
```

`ThompsonSampling` samples from posterior distributions for natural exploration, while `UpperConfidenceBound` uses confidence intervals for systematic exploration.

Sources: [docs/notebooks/counts.ipynb:95-111]()

## Advanced Integration Patterns

### Pipeline Integration

The library integrates with sklearn preprocessing pipelines for production deployment:

```mermaid
graph TD
    AgentPipeline --> Preprocessing["StandardScaler, etc."]
    AgentPipeline --> Agent["ContextualAgent"]
    
    LearnerPipeline --> LearnerPreprocessing["Feature transformation"]
    LearnerPipeline --> Learner["NormalRegressor, etc."]
    
    Agent --> LearnerPipeline
    
    Context["Raw context"] --> AgentPipeline
    AgentPipeline --> ProcessedContext["Processed context"]
    ProcessedContext --> Action["action_token"]
```

The `AgentPipeline` preprocesses contexts before the agent sees them, while `LearnerPipeline` allows per-learner feature transformation.

Sources: [docs/usage.rst:84-104]()

### Delayed Reward Handling

Production systems often require handling delayed rewards through batch updating:

```mermaid
graph TD
    ActionStore["Action storage"] --> DelayedReward["Delayed reward arrival"]
    DelayedReward --> BatchUpdate["Batch update cycle"]
    
    BatchUpdate --> SelectArm["select_for_update(action_token)"]
    SelectArm --> UpdateLearner["learner.update(reward)"]
    
    Agent --> ActionMapping["action_token → arm mapping"]
    ActionMapping --> SelectArm
```

The `select_for_update(action_token)` method enables updating specific arms when rewards arrive asynchronously.

Sources: [docs/notebooks/demo.ipynb:288-292]()

## Code Entity Reference

### Core Classes

- `Agent`: Non-contextual bandits for simple A/B testing
- `ContextualAgent`: Contextual bandits with separate models per arm  
- `LipschitzContextualAgent`: Shared model across arms for large action spaces
- `Arm`: Combines `action_token`, `learner`, and optional `reward_function`

### Learners

- `DirichletClassifier`: Conjugate prior for binary/categorical outcomes
- `GammaRegressor`: Conjugate prior for count data (Poisson rewards)
- `NormalRegressor`: Conjugate prior for continuous rewards
- `BayesianGLM`: Generalized linear models with Laplace approximation

### Policies

- `ThompsonSampling`: Sample from posterior distributions
- `UpperConfidenceBound`: Use confidence intervals for exploration
- `EpsilonGreedy`: Simple epsilon-greedy exploration

### Pipelines

- `AgentPipeline`: Preprocessing pipeline for contexts
- `LearnerPipeline`: Preprocessing pipeline for learner features

Sources: [docs/usage.rst:67-80](), [docs/notebooks/demo.ipynb:90-94](), [docs/notebooks/counts.ipynb:103-111]()

---

