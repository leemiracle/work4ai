<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 5 Experimental Research Components · fetched 2026-11-12 -->

# Research Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CATREADME.md](CATREADME.md)
- [lord/experiment.py](lord/experiment.py)
- [times.py](times.py)

</details>



## Purpose and Scope

This document catalogs the research documentation and theoretical foundations supporting the AlphaGPT system. It covers the academic paper included in the repository, the mathematical frameworks underlying the trading system, and references to research components for DeFi applications.

For implementation details of the AlphaGPT trading system, see [AlphaGPT Trading System](#2). For the DeFi MEV protection research component, see [DeFi MEV Protection Research](#4). For historical context about the research transition from proprietary to open source, see [Historical Context and Open Source Transition](#5).

---

## Research Paper

The repository includes a research paper documenting the theoretical and empirical foundations of the system:

**Location**: `paper/20251226.pdf`

This paper serves as the primary academic documentation for the AlphaGPT quantitative trading system, dated December 26, 2025. The paper provides theoretical justification and experimental validation for the system's approach to automated factor discovery using reinforcement learning and transformer-based architectures.

```mermaid
graph LR
    PAPER["paper/20251226.pdf<br/>Research Paper"]
    IMPL["code/main.py<br/>Implementation"]
    README["README_EN.md<br/>System Documentation"]
    
    PAPER -->|"Theoretical Foundation"| IMPL
    PAPER -->|"Documented In"| README
    README -->|"References"| PAPER
    
    subgraph Content["Paper Content Areas"]
        THEORY["Theoretical Framework"]
        EMPIRICAL["Empirical Results"]
        METHOD["Methodology"]
    end
    
    PAPER --> THEORY
    PAPER --> EMPIRICAL
    PAPER --> METHOD
```

**Sources**: Diagram 1 (Repository Structure Overview), Diagram 4 (Dual System Architecture)

---

## Theoretical Frameworks

### Reinforcement Learning Framework

The AlphaGPT system is built on a reinforcement learning paradigm where the agent learns to generate profitable trading factors through trial and feedback. The theoretical framework consists of:

| Component | Description | Implementation Reference |
|-----------|-------------|-------------------------|
| **Policy Network** | Transformer-based model generating factor token sequences | `AlphaGPT` class in code/main.py |
| **State Space** | Normalized market features (RET, RET5, VOL_CHG, V_RET, TREND) | `DataEngine` class in code/main.py |
| **Action Space** | Token sequences representing mathematical expressions | Grammar-constrained generation |
| **Reward Function** | Sortino Ratio from backtesting performance | `DeepQuantMiner.train()` in code/main.py |
| **Optimization** | Policy gradient with REINFORCE algorithm | Training loop in code/main.py |

```mermaid
graph TB
    subgraph RL["Reinforcement Learning Cycle"]
        STATE["State s_t<br/>Market Features:<br/>RET, RET5, VOL_CHG,<br/>V_RET, TREND"]
        POLICY["Policy π(a|s)<br/>AlphaGPT Model<br/>Transformer Network"]
        ACTION["Action a_t<br/>Factor Expression<br/>Token Sequence"]
        ENV["Environment<br/>Backtesting Engine<br/>Market Simulation"]
        REWARD["Reward r_t<br/>Sortino Ratio<br/>Risk-Adjusted Return"]
        
        STATE -->|"Input Features"| POLICY
        POLICY -->|"Sample Action"| ACTION
        ACTION -->|"Execute Strategy"| ENV
        ENV -->|"Calculate Performance"| REWARD
        REWARD -->|"Update Weights"| POLICY
        ENV -->|"Next State"| STATE
    end
    
    DATAENGINE["DataEngine"]
    MINER["DeepQuantMiner"]
    
    DATAENGINE -->|"Provides States"| STATE
    MINER -->|"Orchestrates"| RL
```

**Sources**: Diagram 2 (AlphaGPT System Architecture), Diagram 5 (Component Interaction Flow)

### Transformer Architecture

The policy network employs a transformer architecture adapted for sequential factor generation:

**Architecture Specifications**:
- Model dimension (`d_model`): 64
- Number of attention heads (`n_heads`): 4
- Feedforward dimension (`d_ff`): 256
- Number of layers: 2
- Maximum sequence length: 20 tokens

```mermaid
graph TB
    INPUT["Input Token Sequence<br/>token_ids"]
    
    subgraph Transformer["AlphaGPT Transformer"]
        EMBED["Token Embedding<br/>vocab_size → d_model"]
        POS["Positional Encoding<br/>sin/cos encoding"]
        
        subgraph Layer1["Transformer Layer 1"]
            ATTN1["Multi-Head Attention<br/>n_heads=4"]
            FFN1["Feed-Forward Network<br/>d_ff=256"]
        end
        
        subgraph Layer2["Transformer Layer 2"]
            ATTN2["Multi-Head Attention<br/>n_heads=4"]
            FFN2["Feed-Forward Network<br/>d_ff=256"]
        end
        
        POLICY_HEAD["Policy Head<br/>Linear(d_model → vocab_size)<br/>Softmax"]
        VALUE_HEAD["Value Head<br/>Linear(d_model → 1)"]
    end
    
    OUTPUT_POLICY["Policy Distribution<br/>p(next_token)"]
    OUTPUT_VALUE["Value Estimate<br/>V(s)"]
    
    INPUT --> EMBED
    EMBED --> POS
    POS --> Layer1
    Layer1 --> Layer2
    Layer2 --> POLICY_HEAD
    Layer2 --> VALUE_HEAD
    POLICY_HEAD --> OUTPUT_POLICY
    VALUE_HEAD --> OUTPUT_VALUE
```

**Sources**: Diagram 2 (AlphaGPT System Architecture), code/main.py reference

---

## Mathematical Foundations

### Symbolic Regression Approach

The system performs symbolic regression to discover mathematical relationships in market data. Unlike traditional neural network approaches that produce black-box models, AlphaGPT generates interpretable mathematical expressions.

**Expression Grammar**:
```
Factor → Feature | Unary(Factor) | Binary(Factor, Factor)
Feature → RET | RET5 | VOL_CHG | V_RET | TREND
Unary → NEG | ABS | SQRT | LOG | EXP | SIN | COS | SIGN
Binary → ADD | SUB | MUL | DIV | MAX | MIN | POW
```

```mermaid
graph LR
    subgraph TokenVocab["Token Vocabulary"]
        FEATURES["Features<br/>RET, RET5,<br/>VOL_CHG,<br/>V_RET, TREND"]
        UNARY["Unary Ops<br/>NEG, ABS, SQRT,<br/>LOG, EXP,<br/>SIN, COS, SIGN"]
        BINARY["Binary Ops<br/>ADD, SUB, MUL,<br/>DIV, MAX, MIN, POW"]
        SPECIAL["Special<br/>START, END"]
    end
    
    MODEL["AlphaGPT Model"]
    PARSER["Stack-Based Parser<br/>Grammar Enforcement"]
    EXPR["Valid Expression<br/>log(abs(RET5) / abs(VOL_CHG))"]
    EVAL["Factor Values<br/>Per Stock, Per Day"]
    
    FEATURES --> MODEL
    UNARY --> MODEL
    BINARY --> MODEL
    SPECIAL --> MODEL
    
    MODEL -->|"Token Sequence"| PARSER
    PARSER -->|"Validated"| EXPR
    EXPR -->|"Evaluate"| EVAL
```

**Sources**: Diagram 2 (AlphaGPT System Architecture), Diagram 4 (Dual System Architecture)

### Performance Metrics and Optimization Objectives

The research employs risk-adjusted performance metrics as optimization objectives:

#### Sortino Ratio (Primary Objective)

$$\text{Sortino Ratio} = \frac{R_p - R_f}{\sigma_d}$$

Where:
- $R_p$ = Portfolio return
- $R_f$ = Risk-free rate
- $\sigma_d$ = Downside deviation (standard deviation of negative returns)

The Sortino Ratio is preferred over the Sharpe Ratio because it only penalizes downside volatility, making it more appropriate for investment strategies where upside volatility is desirable.

#### Supporting Metrics

| Metric | Formula | Purpose |
|--------|---------|---------|
| **Sharpe Ratio** | $(R_p - R_f) / \sigma$ | Overall risk-adjusted return |
| **Calmar Ratio** | $R_p / \text{Max Drawdown}$ | Return relative to worst drawdown |
| **Max Drawdown** | $\max_t \left( \frac{\text{Peak}_t - \text{Value}_t}{\text{Peak}_t} \right)$ | Worst peak-to-trough decline |
| **Win Rate** | $\frac{\text{Profitable Periods}}{\text{Total Periods}}$ | Percentage of winning periods |

**Sources**: Diagram 2 (AlphaGPT System Architecture), README_EN.md reference

---

## Empirical Results

The research documentation reports the following empirical performance on Chinese markets:

### CSI 1000 Index

| Metric | Value |
|--------|-------|
| **Excess Return (Annualized)** | 32% |
| **Market** | CSI 1000 (Small-cap Chinese equities) |
| **Strategy Type** | Statistical arbitrage via learned factors |

### Bond Market

| Metric | Value |
|--------|-------|
| **Excess Return (Annualized)** | 7% |
| **Market** | Chinese bond market |
| **Strategy Type** | Factor-based selection |

```mermaid
graph TB
    subgraph Validation["Validation Methodology"]
        TRAIN["Training Period<br/>In-Sample Data"]
        VAL["Validation Period<br/>Reality Check"]
        TEST["Test Period<br/>Out-of-Sample"]
        
        TRAIN -->|"Train Model"| VAL
        VAL -->|"Select Best"| TEST
    end
    
    subgraph Results["Reported Results"]
        CSI["CSI 1000<br/>+32% Excess Return"]
        BOND["Bond Market<br/>+7% Excess Return"]
    end
    
    TEST --> CSI
    TEST --> BOND
    
    BACKTEST["backtest.png<br/>backtest_2.png"]
    
    Results -->|"Visualized In"| BACKTEST
```

**Sources**: README_EN.md reference, Diagram 1 (Repository Structure Overview)

---

## DeFi Research Component

The research documentation includes a separate component addressing high-frequency trading attacks in decentralized finance:

### Hamilton-Jacobi-Isaacs (HJI) Equations

The DeFi component employs optimal control theory to model adversarial interactions between liquidity providers and attackers in Uniswap v4:

**Problem Formulation**:
- **Defender**: Liquidity provider optimizing capital efficiency
- **Attacker**: MEV searcher exploiting JIT (Just-In-Time) liquidity attacks
- **Framework**: Two-player zero-sum differential game

```mermaid
graph TB
    subgraph Threats["Attack Vectors"]
        JIT["JIT Attacks<br/>Just-In-Time Liquidity"]
        MEV["MEV Extraction<br/>Maximal Extractable Value"]
        HFT["HFT Front-Running<br/>High-Frequency Trading"]
    end
    
    subgraph Defense["Optimal Control Defense"]
        HJI["HJI Equations<br/>Hamilton-Jacobi-Isaacs"]
        OPTIMAL["Optimal Strategy<br/>Nash Equilibrium"]
        PROTECT["Protection Mechanism"]
    end
    
    subgraph Implementation["Uniswap v4 Application"]
        HOOKS["v4 Hooks"]
        DYNAMIC["Dynamic Fee Adjustment"]
        LIQUIDITY["Liquidity Management"]
    end
    
    JIT --> HJI
    MEV --> HJI
    HFT --> HJI
    
    HJI --> OPTIMAL
    OPTIMAL --> PROTECT
    
    PROTECT --> HOOKS
    HOOKS --> DYNAMIC
    HOOKS --> LIQUIDITY
```

**Mathematical Framework**:
The HJI equation for the value function $V(x,t)$ in the two-player game:

$$\frac{\partial V}{\partial t} + \max_{u} \min_{v} \left[ H(x, u, v, \nabla V) \right] = 0$$

Where:
- $x$ = State (pool reserves, price)
- $u$ = Defender control (fees, liquidity)
- $v$ = Attacker control (timing, size)
- $H$ = Hamiltonian function

**Sources**: README_EN.md reference, Diagram 4 (Dual System Architecture)

---

## Research Methodology

### Experimental Design

```mermaid
graph TB
    subgraph DataCollection["Data Collection"]
        API["Tushare API<br/>Market Data Source"]
        FEATURES["Feature Engineering<br/>RET, RET5, VOL_CHG,<br/>V_RET, TREND"]
        NORM["Normalization<br/>Z-score Transform"]
    end
    
    subgraph Training["Training Protocol"]
        INIT["Initialize AlphaGPT<br/>Random Weights"]
        GENERATE["Generate Factors<br/>Beam Search"]
        EVAL["Evaluate Performance<br/>Backtesting"]
        UPDATE["Update Policy<br/>REINFORCE"]
    end
    
    subgraph Validation["Validation Protocol"]
        REALITY["Reality Check<br/>Out-of-Sample Test"]
        METRICS["Performance Metrics<br/>Sortino, Sharpe, Calmar"]
        VISUALIZE["Equity Curves<br/>backtest.png"]
    end
    
    API --> FEATURES
    FEATURES --> NORM
    NORM --> INIT
    
    INIT --> GENERATE
    GENERATE --> EVAL
    EVAL --> UPDATE
    UPDATE --> GENERATE
    
    UPDATE --> REALITY
    REALITY --> METRICS
    METRICS --> VISUALIZE
```

**Sources**: Diagram 5 (Component Interaction Flow), code/main.py reference

### Key Research Questions

The research addresses the following questions:

1. **Factor Discovery**: Can reinforcement learning discover profitable trading factors automatically without human feature engineering?
   - **Answer**: Yes, demonstrated by 32% excess return on CSI 1000

2. **Grammar Constraints**: Do grammar-based constraints improve the quality and interpretability of discovered factors?
   - **Answer**: Grammar enforcement ensures syntactically valid and evaluable expressions

3. **Transfer Learning**: Do factors discovered on one market generalize to other markets?
   - **Answer**: Tested on both equity (CSI 1000) and bond markets with positive results

4. **Alpha Decay**: How quickly does published alpha decay when released open source?
   - **Answer**: This is the stated motivation for open-sourcing; ongoing natural experiment

**Sources**: README_EN.md reference, Diagram 3 (System Evolution and Context)

---

## Related Academic Concepts

### Relevant Research Areas

The AlphaGPT system draws from multiple research domains:

| Research Area | Application in AlphaGPT | Key Concepts |
|---------------|-------------------------|--------------|
| **Reinforcement Learning** | Policy network training via rewards | REINFORCE, policy gradients, reward shaping |
| **Symbolic Regression** | Factor expression discovery | Grammar-based generation, genetic programming |
| **Quantitative Finance** | Portfolio optimization, risk management | Sortino Ratio, factor models, alpha generation |
| **Transformer Models** | Sequential token generation | Self-attention, positional encoding, autoregressive modeling |
| **Program Synthesis** | Valid expression generation | Context-free grammars, type checking, constraint satisfaction |
| **Optimal Control Theory** | DeFi MEV defense (HJI equations) | Differential games, Nash equilibrium, minimax optimization |

### Academic Lineage

```mermaid
graph LR
    subgraph Traditional["Traditional Methods"]
        GP["Genetic Programming<br/>Koza 1992"]
        ALPHA["Alpha Factor Research<br/>Fama-French"]
        RL_CLASSIC["Classic RL<br/>Sutton & Barto"]
    end
    
    subgraph Modern["Modern ML"]
        TRANSFORMER["Transformers<br/>Vaswani et al. 2017"]
        RL_MODERN["Deep RL<br/>PPO, REINFORCE"]
        SR_MODERN["Neural SR<br/>Petersen et al."]
    end
    
    subgraph AlphaGPT_System["AlphaGPT System"]
        HYBRID["Hybrid Approach<br/>RL + Transformers +<br/>Symbolic Regression"]
    end
    
    GP --> SR_MODERN
    ALPHA --> HYBRID
    RL_CLASSIC --> RL_MODERN
    TRANSFORMER --> HYBRID
    RL_MODERN --> HYBRID
    SR_MODERN --> HYBRID
```

**Sources**: README_EN.md reference, general research context

---

## Research Reproducibility

### Documented Components for Reproducibility

| Component | Documentation | Location |
|-----------|---------------|----------|
| **Algorithm Description** | Full implementation with comments | code/main.py |
| **Hyperparameters** | Model config, training params | code/main.py class definitions |
| **Data Source** | Tushare API specification | DataEngine class |
| **Performance Metrics** | Calculation formulas | Backtesting methods |
| **Theoretical Foundation** | Research paper | paper/20251226.pdf |
| **System Description** | English documentation | README_EN.md |

### Open Source Research Goals

According to the documentation, the system was open-sourced with specific research objectives:

1. **Alpha Decay Study**: Measure how quickly profitable trading strategies lose effectiveness when published
2. **Market Efficiency**: Contribute to market efficiency by disseminating alpha-generating strategies
3. **Reproducibility**: Enable independent verification of results by the research community
4. **Education**: Provide a complete example of applying modern ML to quantitative finance

```mermaid
graph LR
    PROPRIETARY["Proprietary System<br/>Hedge Fund<br/>32% Returns"]
    
    subgraph Transition["Open Source Transition"]
        SETTLEMENT["Settlement Event<br/>README Redacted"]
        DECISION["Decision to Release<br/>IPFS/Arweave"]
    end
    
    subgraph Goals["Research Goals"]
        DECAY["Alpha Decay<br/>Measurement"]
        EFFICIENCY["Market Efficiency<br/>Contribution"]
        REPRO["Reproducibility<br/>Verification"]
    end
    
    PROPRIETARY --> SETTLEMENT
    SETTLEMENT --> DECISION
    DECISION --> DECAY
    DECISION --> EFFICIENCY
    DECISION --> REPRO
```

**Sources**: README.md reference, README_EN.md reference, Diagram 3 (System Evolution and Context)

---

## Supporting Research Materials

### Visual Documentation

The repository includes visual assets supporting research understanding:

| Asset | Description | Purpose |
|-------|-------------|---------|
| `backtest.png` | Primary backtest equity curve | Visualizes strategy performance over time |
| `backtest_2.png` | Alternative backtest visualization | Shows risk metrics and drawdowns |
| `crypto_1.png` | Key derivation flow diagram | Documents cryptographic infrastructure |
| `crypto_2.png` | Envelope encryption diagram | Shows secure data handling architecture |

### Documentation Files

| File | Purpose | Content Type |
|------|---------|--------------|
| `paper/20251226.pdf` | Academic paper | Theoretical foundations, experimental results |
| `README_EN.md` | System documentation | Architecture overview, usage instructions |
| `README.md` | Historical artifact | Settlement notice (original content redacted) |

**Sources**: Diagram 1 (Repository Structure Overview), Diagram 7 reference

---

## Accessing Research Materials

### Primary Research Paper

The complete research paper is available at:
- **File**: `paper/20251226.pdf`
- **Date**: December 26, 2025
- **Format**: PDF document

### System Documentation

For detailed system documentation complementing the research paper:
- **Implementation Details**: See [AlphaGPT Trading System](#2)
- **Architecture**: See [System Architecture](#2.1)
- **Mathematical Foundations**: See [Factor Generation and Grammar System](#2.4)
- **DeFi Component**: See [DeFi MEV Protection Research](#4)

### Code Reference

The research is fully implemented in:
- **Main Implementation**: code/main.py
- **Classes**: `DataEngine`, `AlphaGPT`, `DeepQuantMiner`
- **Execution**: Main execution block at end of file

**Sources**: All diagrams, README_EN.md reference, paper/20251226.pdf reference

---

