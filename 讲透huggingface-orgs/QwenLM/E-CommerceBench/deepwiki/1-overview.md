<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/overview.png](assets/overview.png)

</details>



E-Commerce Bench is a standardized evaluation framework designed to test Large Language Model (LLM) agents on long-horizon, autonomous business operations [README.md:1-1]. In this environment, an agent acts as an e-commerce merchant operating up to four concurrent stores over a 365-day simulated market period, starting with an initial capital of ¥100,000 [README.md:17-17]. The benchmark evaluates strategic planning, financial management, supplier negotiation, inventory handling, and crisis adaptation under realistic, stochastic market conditions.

For details on getting started, setting API keys, and executing simulation episodes, see [Getting Started & Running Episodes](#1.1). For comprehensive definitions of evaluation metrics and leaderboard figures, see [Benchmark Metrics & Results](#1.2).

## Core Simulation & 365-Day Merchant Loop

The simulation challenges agents to sustain and grow a multi-store enterprise across a full year of simulated time [README.md:17-17]. Agents interact with the environment through a turn-based loop, issuing operational tool calls to manage catalogs, pricing, promotions, warehouse inventory, order shipments, and B2B supplier negotiations. 

The primary performance metric is the **asset multiplier**, defined as the end-of-year total assets divided by the opening balance, averaged across multiple independent episodes [README.md:18-19]. Evaluating models over 365 simulated days exposes compounding failures, capital exhaustion, and strategic drift that shorter benchmarks fail to capture.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["AgentDecisionMaker"]
      B["BusinessStrategy"]
      C["SupplierNegotiation"]
    end

    subgraph "CodeEntitySpace"
      D["EcommerceBenchAgent"] --> E["EcommerceEnv"]
      E --> F["EcommerceToolManager"]
      F --> G["EcommerceEnvCoreMechanics"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: Bridging natural language business strategies to execution code entities in E-Commerce Bench.*

Sources: `README.md:1-19`

## Evaluation Metrics & Framework Summary

E-Commerce Bench tracks a rich suite of quantitative metrics to evaluate financial returns, operational efficiency, and behavioral risks [README.md:38-51]. Beyond the core asset multiplier, performance is assessed using metrics such as Customer Satisfaction Efficiency (`CSE⁺`), Bad Spend Percentage (`BadSpend%`), Capital Drawdown, and Supplier Pricing Anchor Ratios (`AnchorRatio`) [README.md:38-51].

For detailed mathematical formulations, benchmark leaderboard distributions, and analytical breakdowns across proprietary and open-weight models, refer to [Benchmark Metrics & Results](#1.2).

```mermaid
graph TD
    subgraph "EvaluationMetricsSpace"
      H["AssetMultiplier"]
      I["CSEPlusMetric"]
      J["BadSpendPercentage"]
      K["AnchorRatio"]
    end

    subgraph "RepositoryModuleSpace"
      L["README.md"] --> M["BenchmarkLeaderboardTable"]
      N["evaluation_scripts"] --> O["compare_runs"]
    end

    H -.-> M
    I -.-> M
    J -.-> M
    K -.-> M
```
*Figure 2: Mapping evaluation metrics to analysis modules.*

Sources: `README.md:18-51`

## Repository Structure & Child Pages

The E-Commerce Bench repository is structured to separate environment mechanics, agent orchestration, supplier negotiation subsystems, context management utilities, and evaluation scripts. 

The child pages provide deep technical dives into specific subsystems:
- **[Getting Started & Running Episodes](#1.1)** — Covers environment installation, API key configuration, execution via `run.py` and `run.sh`, available CLI flags, and log directory structures.
- **[Benchmark Metrics & Results](#1.2)** — Covers the asset multiplier, `CSE⁺`, `BadSpend%`, `AnchorRatio`, drawdown metrics, controllable return rates, and leaderboard results.

Sources: `README.md:1-19`

---

