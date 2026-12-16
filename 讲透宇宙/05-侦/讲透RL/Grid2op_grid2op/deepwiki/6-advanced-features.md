<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 6 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Opponent/__init__.py](grid2op/Opponent/__init__.py)
- [grid2op/Reward/_alertCostScore.py](grid2op/Reward/_alertCostScore.py)
- [grid2op/Reward/_alertTrustScore.py](grid2op/Reward/_alertTrustScore.py)
- [grid2op/Reward/_assistantScore.py](grid2op/Reward/_assistantScore.py)
- [grid2op/Reward/_newRenewableSourcesUsageScore.py](grid2op/Reward/_newRenewableSourcesUsageScore.py)
- [grid2op/tests/test_Opponent.py](grid2op/tests/test_Opponent.py)
- [grid2op/tests/test_RewardAlertCostScore.py](grid2op/tests/test_RewardAlertCostScore.py)
- [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py](grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py)
- [grid2op/tests/test_issue_238.py](grid2op/tests/test_issue_238.py)
- [grid2op/tests/test_score_idf_2023.py](grid2op/tests/test_score_idf_2023.py)
- [grid2op/utils/l2rpn_idf_2023_scores.py](grid2op/utils/l2rpn_idf_2023_scores.py)

</details>



## Purpose and Scope

This document covers Grid2Op's advanced features designed for complex power system scenarios including adversarial simulation, security analysis, and specialized scoring systems. These features enable sophisticated testing environments where agents must handle unpredictable attacks, monitor system security, and optimize renewable energy usage.

For basic environment usage, see [Core Environment System](#3). For RL integration, see [RL Framework Integration](#5). For standard visualization tools, see [Visualization and Analysis](#7).

## Overview of Advanced Features

Grid2Op provides three main categories of advanced features that work together to create realistic and challenging simulation environments:

### Advanced Feature Categories

```mermaid
graph TB
    subgraph "Advanced Features"
        OPPONENT["`**Opponent System**
        BaseOpponent
        RandomLineOpponent
        WeightedRandomOpponent
        GeometricOpponent`"]
        
        ALERT["`**Alert & Reward Systems**
        _AlertTrustScore
        _AlertCostScore
        _NewRenewableSourcesUsageScore`"]
        
        SIMULATION["`**Simulation Features**
        obs.simulate()
        get_forecast_env()
        State prediction`"]
    end
    
    subgraph "Core Environment"
        ENV["`**Environment**
        Core simulation loop`"]
        OBS["`**Observation**
        Grid state monitoring`"]
        ACTION["`**Action**
        Agent decisions`"]
    end
    
    subgraph "Competition Frameworks"
        L2RPN2023["`**ScoreL2RPN2023**
        Combined scoring`"]
        STATS["`**EpisodeStatistics**
        Performance tracking`"]
    end
    
    OPPONENT --> ENV
    ALERT --> ENV
    SIMULATION --> OBS
    ENV --> L2RPN2023
    ALERT --> L2RPN2023
    STATS --> L2RPN2023
    
    ENV --> OBS
    OBS --> ACTION
    ACTION --> ENV
```

**Sources:** [grid2op/Opponent/__init__.py:1-25](), [grid2op/Reward/_alertTrustScore.py:1-40](), [grid2op/utils/l2rpn_idf_2023_scores.py:16-50]()

### Feature Integration Architecture

The advanced features integrate seamlessly with Grid2Op's core simulation engine to provide enhanced capabilities:

```mermaid
graph TB
    subgraph "Environment Creation"
        MAKE["`**grid2op.make()**
        Environment factory`"]
        PARAMS["`**Parameters**
        Configuration`"]
    end
    
    subgraph "Opponent Integration"
        OPPSPACE["`**OpponentSpace**
        Attack coordination`"]
        BUDGET["`**BaseActionBudget**
        Resource management`"]
        OPPONENTS["`**Opponent Classes**
        Attack strategies`"]
    end
    
    subgraph "Alert & Scoring"
        ALERTSYS["`**Alert System**
        Security monitoring`"]
        REWARDS["`**Reward Classes**
        Performance evaluation`"]
        SCORER["`**Score Calculators**
        Competition metrics`"]
    end
    
    subgraph "Simulation Enhancement"
        FORECAST["`**Forecast Environment**
        Future state prediction`"]
        SIMULATE["`**simulate() Method**
        Action preview`"]
    end
    
    MAKE --> OPPSPACE
    MAKE --> ALERTSYS
    MAKE --> REWARDS
    PARAMS --> OPPSPACE
    PARAMS --> ALERTSYS
    
    OPPSPACE --> BUDGET
    OPPSPACE --> OPPONENTS
    ALERTSYS --> REWARDS
    REWARDS --> SCORER
    FORECAST --> SIMULATE
```

**Sources:** [grid2op/tests/test_Opponent.py:88-152](), [grid2op/Reward/_alertTrustScore.py:52-67](), [grid2op/utils/l2rpn_idf_2023_scores.py:76-116]()

## Opponent System Integration

The opponent system provides adversarial agents that simulate realistic attack scenarios on the power grid. These opponents can disconnect power lines, creating challenging situations for the main agent.

### Opponent Classes and Capabilities

| Opponent Class | Purpose | Key Features |
|---|---|---|
| `BaseOpponent` | Abstract base class | Defines attack interface |
| `RandomLineOpponent` | Random line attacks | Attacks specified lines randomly |
| `WeightedRandomOpponent` | Probability-based attacks | Uses line utilization for targeting |
| `GeometricOpponent` | Geometric distribution attacks | Configurable attack timing |
| `FromEpisodeDataOpponent` | Replay-based attacks | Uses recorded attack patterns |

### Opponent Configuration

```mermaid
graph LR
    subgraph "Environment Configuration"
        MAKE["`**grid2op.make()**`"]
        OPPCLASS["`**opponent_class**
        RandomLineOpponent`"]
        BUDGET["`**opponent_budget_class**
        BaseActionBudget`"]
        DURATION["`**opponent_attack_duration**
        Attack length`"]
        COOLDOWN["`**opponent_attack_cooldown**
        Recovery time`"]
    end
    
    subgraph "Opponent Execution"
        OPPSPACE["`**OpponentSpace**
        _oppSpace`"]
        ATTACK["`**attack() Method**
        Generate attacks`"]
        LASTATTACK["`**last_attack**
        Recent attack info`"]
    end
    
    MAKE --> OPPCLASS
    MAKE --> BUDGET
    MAKE --> DURATION
    MAKE --> COOLDOWN
    OPPCLASS --> OPPSPACE
    OPPSPACE --> ATTACK
    ATTACK --> LASTATTACK
```

**Sources:** [grid2op/tests/test_Opponent.py:157-210](), [grid2op/Opponent/__init__.py:1-25]()

## Alert and Reward Systems

The alert and reward systems provide security monitoring capabilities and specialized performance metrics for competition scenarios.

### Alert-Based Scoring

The alert system allows agents to signal potential security issues before they occur, with specialized scoring functions to evaluate performance:

```mermaid
graph TB
    subgraph "Alert System Components"
        ALERTACTION["`**Alert Action**
        raise_alert`"]
        ALERTOBS["`**Alert Observation**
        active_alert`"]
        ALERTTIME["`**Alert Timing**
        time_since_last_alert`"]
    end
    
    subgraph "Scoring Components"
        TRUSTSCORE["`**_AlertTrustScore**
        Confidence evaluation`"]
        COSTSCORE["`**_AlertCostScore**
        Alert cost penalty`"]
        NRESSCORE["`**_NewRenewableSourcesUsageScore**
        Renewable usage`"]
    end
    
    subgraph "Competition Integration"
        L2RPN2023["`**ScoreL2RPN2023**
        Combined scoring`"]
        WEIGHTS["`**Score Weights**
        op_score: 0.6
        assistant: 0.25
        nres: 0.15`"]
    end
    
    ALERTACTION --> TRUSTSCORE
    ALERTOBS --> TRUSTSCORE
    ALERTTIME --> TRUSTSCORE
    TRUSTSCORE --> L2RPN2023
    COSTSCORE --> L2RPN2023
    NRESSCORE --> L2RPN2023
    L2RPN2023 --> WEIGHTS
```

**Sources:** [grid2op/Reward/_alertTrustScore.py:13-50](), [grid2op/utils/l2rpn_idf_2023_scores.py:86-102](), [grid2op/Reward/_newRenewableSourcesUsageScore.py:13-35]()

### Reward System Architecture

The reward system provides specialized metrics for evaluating agent performance in complex scenarios:

| Reward Class | Purpose | Score Range | Usage |
|---|---|---|---|
| `_AlertTrustScore` | Alert accuracy assessment | [-3, 1] | Competition evaluation |
| `_AlertCostScore` | Alert cost penalty | [-1, 1] | Alert optimization |
| `_NewRenewableSourcesUsageScore` | Renewable energy usage | [-1, 1] | Sustainability metrics |
| `ScoreL2RPN2023` | Combined competition score | Weighted average | L2RPN competitions |

**Sources:** [grid2op/Reward/_alertTrustScore.py:32-50](), [grid2op/Reward/_alertCostScore.py:20-40](), [grid2op/utils/l2rpn_idf_2023_scores.py:136-187]()

## Simulation and Forecasting Features

Advanced simulation features enable agents to preview action outcomes and plan future strategies through forecasting capabilities.

### Simulation Methods

```mermaid
graph TB
    subgraph "Observation Methods"
        OBS["`**BaseObservation**
        Grid state`"]
        SIMULATE["`**simulate()**
        Action preview`"]
        FORECAST["`**get_forecast_env()**
        Future environment`"]
    end
    
    subgraph "Simulation Capabilities"
        PREVIEW["`**Action Preview**
        What-if analysis`"]
        FORECAST_ENV["`**Forecast Environment**
        Future state simulation`"]
        MULTITIME["`**Multi-timestep**
        Extended planning`"]
    end
    
    subgraph "Use Cases"
        PLANNING["`**Strategic Planning**
        Multi-step optimization`"]
        SAFETY["`**Safety Analysis**
        Risk assessment`"]
        VALIDATION["`**Action Validation**
        Feasibility check`"]
    end
    
    OBS --> SIMULATE
    OBS --> FORECAST
    SIMULATE --> PREVIEW
    FORECAST --> FORECAST_ENV
    PREVIEW --> PLANNING
    FORECAST_ENV --> PLANNING
    PREVIEW --> SAFETY
    FORECAST_ENV --> SAFETY
    SIMULATE --> VALIDATION
```

**Sources:** [grid2op/tests/test_Opponent.py:678-739](), [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py:188-195]()

### Integration with Advanced Features

The simulation features work seamlessly with opponents and alert systems to provide comprehensive scenario analysis:

```mermaid
graph LR
    subgraph "Simulation Context"
        REALENV["`**Real Environment**
        Main simulation`"]
        SIMENV["`**Simulated Environment**
        Preview context`"]
        FORECASTENV["`**Forecast Environment**
        Future prediction`"]
    end
    
    subgraph "Feature Isolation"
        OPPISOLATION["`**Opponent Isolation**
        No budget impact`"]
        ALERTISOLATION["`**Alert Isolation**
        No alert tracking`"]
        REWARDISOLATION["`**Reward Isolation**
        No score impact`"]
    end
    
    REALENV --> SIMENV
    REALENV --> FORECASTENV
    SIMENV --> OPPISOLATION
    SIMENV --> ALERTISOLATION
    SIMENV --> REWARDISOLATION
```

**Sources:** [grid2op/tests/test_Opponent.py:715-720](), [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py:184-186](), [grid2op/tests/test_RewardAlertCostScore.py:109-123]()

## Usage Patterns and Configuration

### Environment Setup with Advanced Features

Advanced features are typically configured during environment creation:

```python
# Example configuration combining multiple advanced features
env = grid2op.make(
    "environment_name",
    opponent_class=WeightedRandomOpponent,
    opponent_budget_class=BaseActionBudget,
    opponent_attack_duration=48,
    opponent_attack_cooldown=100,
    kwargs_opponent={
        "lines_attacked": ["1_3_3", "1_4_4", "3_6_15"],
        "rho_normalization": [1, 1, 1]
    },
    reward_class=_AlertTrustScore
)
```

### Competition Integration

The L2RPN 2023 scoring system demonstrates how advanced features integrate for comprehensive agent evaluation:

```mermaid
graph TB
    subgraph "Score Components"
        OPSCORE["`**Operational Score**
        L2RPNSandBoxScore
        Weight: 0.6`"]
        ASSISTSCORE["`**Assistant Score**
        _AlertTrustScore
        Weight: 0.25`"]
        NRESSCORE["`**Renewable Score**
        _NewRenewableSourcesUsageScore
        Weight: 0.15`"]
    end
    
    subgraph "Final Scoring"
        COMBINED["`**Combined Score**
        ScoreL2RPN2023`"]
        SCALING["`**Score Scaling**
        assistant: ×100
        nres: ×100`"]
        BOUNDS["`**Score Bounds**
        min_assistant: -300
        min_nres: -100`"]
    end
    
    OPSCORE --> COMBINED
    ASSISTSCORE --> COMBINED
    NRESSCORE --> COMBINED
    COMBINED --> SCALING
    COMBINED --> BOUNDS
```

**Sources:** [grid2op/utils/l2rpn_idf_2023_scores.py:86-135](), [grid2op/tests/test_score_idf_2023.py:40-65]()

For detailed information about each advanced feature category, see:
- [Opponent System](#6.1) - Comprehensive adversarial simulation
- [Alert and Reward Systems](#6.2) - Security monitoring and specialized scoring
- [Simulation Features](#6.3) - Forecasting and state prediction capabilities

---

