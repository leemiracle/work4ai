<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · extra page Exit Planner (trader-exit) · fetched 2026-11-12 -->

# Exit Planner (trader-exit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-budget/plan-tsla.json](tests/fixtures/trader-budget/plan-tsla.json)
- [trader-exit/SKILL.md](trader-exit/SKILL.md)
- [trader-exit/exit.py](trader-exit/exit.py)

</details>



## Purpose and Scope

The `trader-exit` skill functions as the Exit Planner stage within the execution timing pipeline of the `day-trader-skill` architecture [trader-exit/SKILL.md:4-10](). Its primary objective is to calculate and establish predefined trade stops, targets, risk multiples ($R$), and bracket structures before trade entry [trader-exit/SKILL.md:20-23](). By defining these parameters in advance, it prevents emotional decision-making during fast market movements [trader-exit/SKILL.md:22-25](). It reads execution triggers, computes risk-reward boundaries, and persists a deterministic trading plan to `trader/plan.json` for downstream consumption by the Time Machine (`trader-timemachine`), Budget Manager (`trader-budget`), and Price Alerts (`trader-alerts`) [trader-exit/SKILL.md:10-14, 48]().

Sources: [trader-exit/SKILL.md:1-132](), [trader-exit/exit.py:1-40]()

---

## Pipeline Data Flow and Artifact Exchange

The Exit Planner sits directly downstream of the Entry Timer (`trader-entry`) and upstream of capital allocation and risk management modules [trader-exit/SKILL.md:10-14](). It ingests local state files and external chart feeds, validates trade constraints, and outputs a canonical execution plan.

```mermaid
graph TD
    A["trader/entry.json"] -->| "reads entry price, bar, ORB" | C["ExitPlanner (exit.py)"]
    B["trader/config.json"] -->| "reads flat_by & min_reward_risk" | C
    D["YahooChartAPI"] -->| "session bars for atr:K stop" | C
    C -->| "writes validated plan" | E["trader/plan.json"]
    E -->| "consumed by" | F["trader-budget / trader-timemachine / trader-alerts"]

    subCode["Code Entities"]
    subCodeStyle["exit.py parse_now() & PlanError"]
```
*Diagram 1: Data flow connecting local storage artifacts to `exit.py` planning functions.*

Sources: [trader-exit/SKILL.md:41-49](), [trader-exit/exit.py:41-63]()

---

## Stop and Target Mechanics

Stops and targets are calculated deterministically based on command-line arguments or defaults stored in configuration files [trader-exit/SKILL.md:30-40](). For long positions, stops are rounded down to the nearest cent (away from the entry price) to maximize safety margin, while targets are rounded half-up [trader-exit/SKILL.md:62-64]().

### Supported Stop Rules
* **`or-mid`**: Opening-range midpoint, serving as the default for opening-range breakout (`orb`) setups [trader-exit/SKILL.md:54]().
* **`or-low`**: Opening-range low, representing a wider stop structure resulting in fewer allocated shares for an identical maximum dollar loss [trader-exit/SKILL.md:55]().
* **`price:X`**: An explicit user-defined price point [trader-exit/SKILL.md:56]().
* **`pct:X`**: A fixed percentage decline beneath the entry price [trader-exit/SKILL.md:57]().
* **`atr:K`**: $K$ times the 14-bar Average True Range (ATR) calculated from session bars up to the entry bar [trader-exit/SKILL.md:58]().

### Target Rules
* **`2R` (Default)**: Entry price plus two times the risk per share ($2 \times \text{Risk}$) [trader-exit/SKILL.md:64]().
* **`1R` / `1.5R`**: Alternative fixed multiples of risk [trader-exit/SKILL.md:64]().
* **`price:X`**: An explicit target price [trader-exit/SKILL.md:64]().

```mermaid
graph TD
    Start["exit.py plan"] --> ReadEntry["Read trader/entry.json"]
    ReadEntry --> CheckRules{Validation Checks}
    CheckRules -->| "Stop >= Entry" | Error1["Raise PlanError"]
    CheckRules -->| "Target <= Entry" | Error1
    CheckRules -->| "Risk < 0.05% price" | Error1
    CheckRules -->| "Valid Parameters" | Calc["Compute Risk & Reward"]
    Calc --> Round["Round Stop (Floor) & Target (Half-Up)"]
    Round --> WritePlan["Write trader/plan.json"]

    subCodeEnt["Code Entities: PlanError, MIN_RISK_PCT, CENT"]
```
*Diagram 2: Execution flow and validation rules implemented inside `exit.py`.*

Sources: [trader-exit/SKILL.md:50-72](), [trader-exit/exit.py:59-62, 96-98]()

---

## Output Schema (`trader/plan.json`)

When executed with the `--write` flag, `exit.py` serializes the generated parameters into `trader/plan.json` [trader-exit/SKILL.md:31, 48](). A representative output fixture for TSLA illustrates the schema structure [tests/fixtures/trader-budget/plan-tsla.json:1-21]():

```json
{
  "created_by": "trader-exit",
  "symbol": "TSLA",
  "side": "buy",
  "date": "2026-10-19",
  "setup": "orb",
  "entry": 364.18,
  "entry_time": "10:15 AM",
  "entry_bar": 8,
  "interval": "5m",
  "opening_range": {"high": 362.18, "low": 354.47, "minutes": 15},
  "stop": 358.32,
  "stop_rule": "or_mid",
  "stop_label": "opening-range midpoint",
  "target": 370.04,
  "target_r": 1.0,
  "target_label": "1R (one times the risk)",
  "risk_per_share": 5.86,
  "reward_risk": 1.0,
  "flat_by": "15:55"
}
```

Sources: [tests/fixtures/trader-budget/plan-tsla.json:1-21](), [trader-exit/SKILL.md:48]()

---

