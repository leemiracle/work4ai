<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 10 Goals & Financial Planning · fetched 2026-11-12 -->

# Goals & Financial Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts](apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts)
- [apps/frontend/src/features/goals/retirement-planner/types.ts](apps/frontend/src/features/goals/retirement-planner/types.ts)
- [apps/server/src/api/goals.rs](apps/server/src/api/goals.rs)
- [apps/tauri/src/commands/fire.rs](apps/tauri/src/commands/fire.rs)
- [crates/core/src/goals/goals_service.rs](crates/core/src/goals/goals_service.rs)
- [crates/core/src/planning/retirement/analysis.rs](crates/core/src/planning/retirement/analysis.rs)
- [crates/core/src/planning/retirement/dto.rs](crates/core/src/planning/retirement/dto.rs)
- [crates/core/src/planning/retirement/engine.rs](crates/core/src/planning/retirement/engine.rs)
- [crates/core/src/planning/retirement/model.rs](crates/core/src/planning/retirement/model.rs)
- [crates/core/src/planning/retirement/withdrawal.rs](crates/core/src/planning/retirement/withdrawal.rs)

</details>



The Goals and Financial Planning system provides a framework for defining long-term financial objectives and simulating the trajectory of a portfolio against those objectives. It bridges current portfolio valuations with future projections using deterministic and stochastic modeling.

## System Overview

The system is centered around the `Goal` entity, which represents a financial target. Goals are categorized primarily into "Save-Up" goals (fixed targets) and "Retirement" goals (complex cash-flow projections). The `GoalService` orchestrates the lifecycle of these goals, from creation and funding to progress tracking and simulation.

### Goal Architecture

The following diagram illustrates the relationship between the goal management services and the underlying planning engines.

**Goal Management & Planning Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Financial Goal"]
        Plan["Retirement/Save-Up Plan"]
        Progress["Goal Progress Tracking"]
    end

    subgraph "Code Entity Space"
        GS["GoalsService [crates/core/src/goals/goals_service.rs]"]
        GR["GoalRepositoryTrait"]
        RE["Retirement Engine [crates/core/src/planning/retirement/engine.rs]"]
        SU["SaveUp Engine [crates/core/src/planning/mod.rs]"]
        GM["Goal Model [crates/core/src/goals/goals_model.rs]"]
    end

    UserGoal --> GS
    GS --> GM
    GS --> GR
    Plan --> RE
    Plan --> SU
    GS -- "computes overview" --> RE
    GS -- "computes overview" --> SU
```
Sources: [crates/core/src/goals/goals_service.rs:1-20](), [crates/core/src/planning/retirement/engine.rs:1-15]()

## Goal Lifecycle & Funding

Goals progress through several lifecycle stages: `active`, `achieved`, and `archived` [crates/core/src/goals/goals_service.rs:19-21](). 

Funding is managed through `GoalFundingRule` entities, which map a percentage of specific accounts to a goal [crates/core/src/goals/goals_model.rs:3-6](). The `GoalService` ensures that accounts are not over-allocated across multiple goals by validating that the sum of `share_percent` for any account does not exceed 100% [crates/core/src/goals/goals_service.rs:158-186]().

### Key Functions
| Function | Description |
| :--- | :--- |
| `refresh_goal_summary` | Recalculates the current value and health of a goal based on latest account valuations [crates/core/src/goals/goals_service.rs:94-108](). |
| `compute_goal_value_from_shares` | Aggregates values from multiple accounts based on defined funding rules [crates/core/src/goals/goals_service.rs:37-54](). |
| `validate_goal_funding_capacity` | Prevents over-allocation of accounts to multiple goals [crates/core/src/goals/goals_service.rs:158-186](). |

Sources: [crates/core/src/goals/goals_service.rs:37-186]()

## Save-Up Goals

Save-up goals are designed for specific purchase targets (e.g., a house down payment or a vehicle). These goals use a deterministic calculation to determine if the user is on track based on their current savings, monthly contributions, and expected returns.

For implementation details on progress calculation and the configuration UI, see **[Goals Service & Save-Up Goals (#10.1)]**.

Sources: [crates/core/src/planning/mod.rs:12-23]()

## Retirement Planning & FIRE

The retirement planner is a sophisticated engine capable of projecting portfolio survival over long horizons. It supports:
*   **Monte Carlo Simulations**: Running thousands of iterations with randomized returns and inflation to determine a "Success Rate" [crates/core/src/planning/retirement/analysis.rs:16-39]().
*   **Tax-Aware Withdrawals**: Simulating withdrawals across Taxable, Tax-Deferred, and Tax-Free buckets while accounting for early withdrawal penalties [crates/core/src/planning/retirement/withdrawal.rs:107-170]().
*   **Glide Paths**: Automatically shifting asset allocation (and expected returns/volatility) as the user approaches the planning horizon [crates/core/src/planning/retirement/engine.rs:83-119]().

**Retirement Calculation Logic**
```mermaid
graph LR
    subgraph "Input Data"
        RP["RetirementPlan [crates/core/src/planning/retirement/model.rs]"]
        VM["ValuationMap"]
    end

    subgraph "Processing [crates/core/src/planning/retirement/analysis.rs]"
        MC["run_monte_carlo_with_mode"]
        ST["run_stress_tests"]
        SA["run_scenario_analysis"]
    end

    subgraph "Output [crates/core/src/planning/retirement/dto.rs]"
        FP["FireProjection"]
        MCR["MonteCarloResult"]
    end

    RP --> MC
    VM --> MC
    MC --> MCR
    RP --> ST
    ST --> FP
```
Sources: [crates/core/src/planning/retirement/analysis.rs:16-40](), [crates/core/src/planning/retirement/dto.rs:46-96]()

For details on withdrawal strategies, the Risk Lab, and the FIRE calculator, see **[Retirement Planner & FIRE Calculator (#10.2)]**.

## Integration with Services

The goals system integrates with several other core modules to provide accurate data:
*   **ValuationService**: Provides the latest market values for accounts linked to goals [apps/server/src/api/goals.rs:183-201]().
*   **AccountService**: Identifies eligible accounts for goal funding [crates/core/src/goals/goals_service.rs:70-84]().
*   **Market Data**: Feeds the valuations that determine current goal progress.

Sources: [apps/server/src/api/goals.rs:183-201](), [crates/core/src/goals/goals_service.rs:1-15]()

---

