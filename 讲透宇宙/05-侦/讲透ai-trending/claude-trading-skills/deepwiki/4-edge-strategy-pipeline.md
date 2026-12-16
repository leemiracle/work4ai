<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 4 Edge Strategy Pipeline · fetched 2026-12-07 -->

# Edge Strategy Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/edge_candidate_agent_design.md](docs/edge_candidate_agent_design.md)
- [docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md](docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md)
- [skills/edge-candidate-agent/SKILL.md](skills/edge-candidate-agent/SKILL.md)
- [skills/edge-candidate-agent/references/ideation_loop.md](skills/edge-candidate-agent/references/ideation_loop.md)
- [skills/edge-candidate-agent/scripts/auto_detect_candidates.py](skills/edge-candidate-agent/scripts/auto_detect_candidates.py)
- [skills/edge-candidate-agent/scripts/tests/test_auto_detect_candidates.py](skills/edge-candidate-agent/scripts/tests/test_auto_detect_candidates.py)
- [skills/edge-hint-extractor/SKILL.md](skills/edge-hint-extractor/SKILL.md)
- [skills/edge-hint-extractor/scripts/build_hints.py](skills/edge-hint-extractor/scripts/build_hints.py)
- [skills/edge-hint-extractor/scripts/tests/test_build_hints.py](skills/edge-hint-extractor/scripts/tests/test_build_hints.py)
- [skills/edge-strategy-designer/references/strategy_draft_schema.md](skills/edge-strategy-designer/references/strategy_draft_schema.md)
- [skills/edge-strategy-designer/scripts/design_strategy_drafts.py](skills/edge-strategy-designer/scripts/design_strategy_drafts.py)
- [skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py](skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py)
- [skills/strategy-pivot-designer/SKILL.md](skills/strategy-pivot-designer/SKILL.md)
- [skills/strategy-pivot-designer/assets/pivot_report_template.md](skills/strategy-pivot-designer/assets/pivot_report_template.md)
- [skills/strategy-pivot-designer/references/pivot_proposal_schema.md](skills/strategy-pivot-designer/references/pivot_proposal_schema.md)
- [skills/strategy-pivot-designer/references/pivot_techniques.md](skills/strategy-pivot-designer/references/pivot_techniques.md)
- [skills/strategy-pivot-designer/references/stagnation_triggers.md](skills/strategy-pivot-designer/references/stagnation_triggers.md)
- [skills/strategy-pivot-designer/references/strategy_archetypes.md](skills/strategy-pivot-designer/references/strategy_archetypes.md)
- [skills/strategy-pivot-designer/scripts/detect_stagnation.py](skills/strategy-pivot-designer/scripts/detect_stagnation.py)
- [skills/strategy-pivot-designer/scripts/generate_pivots.py](skills/strategy-pivot-designer/scripts/generate_pivots.py)
- [skills/strategy-pivot-designer/scripts/tests/__init__.py](skills/strategy-pivot-designer/scripts/tests/__init__.py)
- [zip-packages/edge-candidate-agent.zip](zip-packages/edge-candidate-agent.zip)

</details>



This page describes the four-skill edge strategy pipeline: a system for continuously generating reproducible trading strategy hypotheses from daily US equity observations. The pipeline produces structured artifacts at each stage, ultimately exporting pipeline-ready candidate specs to an external `trade-strategy-pipeline` for Phase I backtesting.

This page covers the architecture and data flow of the pipeline as a whole. For details on each individual skill, see:
- [Edge Hint Extractor](#4.1)
- [Edge Strategy Designer](#4.2)
- [Edge Candidate Agent](#4.3)
- [Strategy Pivot Designer](#4.4)

---

## System Architecture

The pipeline separates observation from strategy implementation using three intermediate abstraction layers: hints, concepts, and drafts. This prevents individual market observations from being directly hard-coded into executable strategies.

**Pipeline Data Flow**

```mermaid
flowchart LR
    OHLCV["ohlcv.parquet"]
    MS["market_summary.json"]
    AN["anomalies.json"]
    NR["news_reactions.csv/json"]
    HY["hints.yaml"]
    EC["edge_concepts.yaml"]
    SD["strategy_drafts/*.yaml"]
    ET["exportable_tickets/*.yaml"]
    SY["strategy.yaml + metadata.json"]
    TSP["trade-strategy-pipeline\nPhase I"]

    OHLCV --> auto_detect["auto_detect_candidates.py"]
    auto_detect --> MS
    auto_detect --> AN
    auto_detect --> tickets_dir["tickets/exportable/*.yaml\ntickets/research_only/*.yaml"]

    MS --> build_hints["build_hints.py"]
    AN --> build_hints
    NR --> build_hints
    build_hints --> HY

    tickets_dir --> synthesize["synthesize_edge_concepts.py"]
    HY --> synthesize
    synthesize --> EC

    EC --> design_drafts["design_strategy_drafts.py"]
    design_drafts --> SD
    design_drafts --> ET

    ET --> export_candidate["export_candidate.py"]
    export_candidate --> SY
    SY --> validate_candidate["validate_candidate.py"]
    validate_candidate --> TSP
```

Sources: [docs/edge_candidate_agent_design.md:46-56](), [skills/edge-candidate-agent/SKILL.md:41-48]()

---

## Skill Responsibilities

Each skill has a single, well-defined responsibility and produces a canonical output artifact consumed by the next stage.

| Skill | Script | Primary Input | Primary Output |
|---|---|---|---|
| `edge-candidate-agent` (auto-detect) | `auto_detect_candidates.py` | `ohlcv.parquet` | `market_summary.json`, `anomalies.json`, `tickets/**/*.yaml` |
| `edge-hint-extractor` | `build_hints.py` | `market_summary.json`, `anomalies.json`, `news_reactions.*` | `hints.yaml` |
| `edge-concept-synthesizer` | `synthesize_edge_concepts.py` | `tickets/**/*.yaml`, `hints.yaml` | `edge_concepts.yaml` |
| `edge-strategy-designer` | `design_strategy_drafts.py` | `edge_concepts.yaml` | `strategy_drafts/*.yaml`, `run_manifest.json`, `exportable_tickets/*.yaml` |
| `edge-candidate-agent` (export/validate) | `export_candidate.py`, `validate_candidate.py` | `ticket.yaml` | `strategy.yaml`, `metadata.json` |

Sources: [docs/edge_candidate_agent_design.md:64-71]()

---

## Data Contracts

Each stage boundary is defined by a data contract. Downstream tools only depend on the contract, not the internal logic of the upstream skill.

**Data Contract Schemas by Stage**

```mermaid
flowchart TD
    subgraph "Stage A"
        A1["hints.yaml\n- hints: list\n- title, observation\n- preferred_entry_family\n- symbols, regime_bias\n- mechanism_tag"]
    end
    subgraph "Stage B"
        B1["edge_concepts.yaml\n- abstraction.thesis\n- abstraction.invalidation_signals\n- strategy_design.recommended_entry_family\n- strategy_design.export_ready_v1\n- support.ticket_count"]
    end
    subgraph "Stage C"
        C1["strategy_drafts/*.yaml\n- variant: core|conservative|research_probe\n- entry_family\n- risk_profile\n- entry/exit/risk\n- validation_plan"]
    end
    subgraph "Stage D"
        D1["strategy.yaml\n- id, name, universe\n- signals, risk, cost_model\n- validation, promotion_gates"]
        D2["metadata.json\n- interface_version: edge-finder-candidate/v1\n- ticket context"]
    end

    A1 --> B1 --> C1 --> D1
    C1 --> D2
```

Sources: [docs/edge_candidate_agent_design.md:76-118](), [skills/edge-strategy-designer/references/strategy_draft_schema.md:1-43]()

---

## Stage A: Hint Extraction

The `edge-hint-extractor` skill converts raw market data into structured hint objects. It is implemented in [skills/edge-hint-extractor/scripts/build_hints.py]().

**Inputs:**
- `market_summary.json` — regime scores, breadth metrics
- `anomalies.json` — z-scored metric anomalies per symbol
- `news_reactions.csv/.json` (optional) — symbol, timestamp, reaction_1d

**Key functions:**

| Function | Role |
|---|---|
| `infer_regime_label` | Returns `RiskOn`, `RiskOff`, or `Neutral` from `risk_on_score`/`risk_off_score` or explicit `regime_label` |
| `build_rule_hints` | Deterministic hint generation from market summary, anomalies, and news rows |
| `generate_llm_hints` | Optional external LLM command invoked via `--llm-ideas-cmd`; must accept JSON on stdin and emit YAML/JSON hints |
| `dedupe_hints` | Removes semantically duplicate hints by key `(title, family, symbols, regime, mechanism)` |
| `normalize_hint` | Canonicalizes raw hint dictionaries, validates `preferred_entry_family` against `SUPPORTED_ENTRY_FAMILIES` |

`SUPPORTED_ENTRY_FAMILIES` is defined as `{"pivot_breakout", "gap_up_continuation"}` at [skills/edge-hint-extractor/scripts/build_hints.py:17]().

Rule-based hint generation logic at [skills/edge-hint-extractor/scripts/build_hints.py:191-310]() maps:
- `regime == RiskOn` → breakout regime hint
- `regime == RiskOff` → defensive selectivity hint
- `gap anomaly z >= 2.5` → `gap_up_continuation` hint for that symbol
- `rel_volume anomaly z >= 2.5` → `pivot_breakout` hint
- `abs(reaction_1d) >= news_threshold` → continuation or reversal hint

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:1-488](), [skills/edge-hint-extractor/SKILL.md:1-68]()

---

## Stage B: Concept Synthesis

The `edge-concept-synthesizer` skill groups raw tickets into abstract concept clusters. It is implemented in `skills/edge-concept-synthesizer/scripts/synthesize_edge_concepts.py`.

Concepts are clustered by the composite key: `hypothesis_type × mechanism_tag × regime`. Each concept aggregates support statistics from multiple tickets:
- `support.ticket_count`
- `support.avg_priority_score`
- symbol distribution

Each concept must specify:
- `abstraction.thesis` — mechanistic explanation
- `abstraction.invalidation_signals` — conditions that falsify the thesis
- `strategy_design.recommended_entry_family` — entry family determined from ticket distribution
- `strategy_design.export_ready_v1` — boolean gate controlling downstream export eligibility

Sources: [docs/edge_candidate_agent_design.md:141-151]()

---

## Stage C: Strategy Design

The `edge-strategy-designer` skill translates abstract concepts into concrete strategy drafts. It is implemented in [skills/edge-strategy-designer/scripts/design_strategy_drafts.py]().

**Variant selection logic** ([skills/edge-strategy-designer/scripts/design_strategy_drafts.py:114-124]()):

| Concept `export_ready_v1` | Variants Generated |
|---|---|
| `True` | `core`, `conservative` |
| `False` | `research_probe` |

**Risk profiles** ([skills/edge-strategy-designer/scripts/design_strategy_drafts.py:43-62]()):

| Profile | `risk_per_trade` | `max_positions` | `stop_loss_pct` | `take_profit_rr` |
|---|---|---|---|---|
| `conservative` | 0.005 | 3 | 0.05 | 2.2 |
| `balanced` | 0.01 | 5 | 0.07 | 3.0 |
| `aggressive` | 0.015 | 7 | 0.09 | 3.5 |

Variants apply a multiplier to the risk profile: `core` at 1.0×, `conservative` at 0.75×, `research_probe` at 0.5×.

When `--exportable-tickets-dir` is provided, export-ready drafts (those with `entry_family` in `EXPORTABLE_FAMILIES`) also emit a minimal ticket YAML consumable by `export_candidate.py`. A `run_manifest.json` is always written summarizing counts and paths.

The `build_draft` function at [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:137-220]() constructs the full draft. The `build_export_ticket` function at [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:223-256]() converts a draft into an export ticket.

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:1-365](), [skills/edge-strategy-designer/references/strategy_draft_schema.md:1-43]()

---

## Stage D: Candidate Agent

The `edge-candidate-agent` skill operates in two distinct modes.

### Auto-Detect Mode

`auto_detect_candidates.py` ([skills/edge-candidate-agent/scripts/auto_detect_candidates.py]()) reads an OHLCV parquet file and produces the market artifacts consumed by later stages.

**Feature computation** (`compute_features`): Computes per-symbol rolling metrics including `ma20`, `ma50`, `ma200`, `rel_volume`, `high20_prev`, `close_pos`, `gap`, `rs_120`, `atr14`, and z-scores for `ret_1d`, `rel_volume`, `gap`, `atr_pct`.

**Regime classification** (`compute_regime`): Computes `risk_on_score` and `risk_off_score` from four components (SPY above MA200, `pct_above_ma50`, average pairwise correlation, volatility trend). Returns `RiskOn`, `RiskOff`, or `Neutral`.

**Candidate scanning** (`scan_candidates`): Applies two deterministic masks:

| Entry Family | Key Conditions |
|---|---|
| `pivot_breakout` | `close > ma50 > ma200`, `close > high20_prev`, `rel_volume >= 1.5`, `close_pos >= 0.55`, `rs_rank_pct >= 0.70` |
| `gap_up_continuation` | `gap >= 4%`, `rel_volume >= 2.0`, `close_pos >= 0.50`, `close > ma50` |

Candidates are scored by `score_breakout_candidate` and `score_gap_candidate` ([skills/edge-candidate-agent/scripts/auto_detect_candidates.py:179-239]()), incorporating regime component, hint boost (from `hint_match_boost`), and ATR penalty.

Research-only candidates (e.g. `panic_reversal`) are produced by `scan_reversal_candidates` and separated into `tickets/research_only/`.

### Export/Validate Mode

`export_candidate.py` reads a ticket YAML and writes:
- `strategies/<id>/strategy.yaml` — Phase I-compatible strategy spec
- `strategies/<id>/metadata.json` — provenance with `interface_version: edge-finder-candidate/v1`

`validate_candidate.py` runs `validate_ticket_payload` and `validate_interface_contract` from `candidate_contract.py`. With `--pipeline-root`, it also invokes `uv run` to execute schema/stage checks from the external pipeline.

Sources: [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:1-945](), [skills/edge-candidate-agent/SKILL.md:1-140]()

---

## Candidate Type Classification

Candidates are classified at detection time. Only two hypothesis types can be exported to `trade-strategy-pipeline` v1.

| Hypothesis Type | Entry Family | Export Status |
|---|---|---|
| `breakout` | `pivot_breakout` | ✅ Exportable |
| `earnings_drift` | `gap_up_continuation` | ✅ Exportable |
| `panic_reversal` | — | 🔬 Research-only |
| `regime_shift` | — | 🔬 Research-only |
| `sector_x_stock` | — | 🔬 Research-only |
| `calendar_anomaly` | — | 🔬 Research-only |
| `news_reaction` | — | 🔬 Research-only |
| `futures_trigger` | — | 🔬 Research-only |

Research-only candidates are preserved in `edge_concepts.yaml` and `strategy_drafts` as `research_probe` variants. They can be re-promoted when the interface expands.

Sources: [docs/edge_candidate_agent_design.md:182-198](), [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:28-44]()

---

## Quality Gate Progression

Each stage transition is enforced by a named gate. Failures route back to the prior stage rather than allowing invalid artifacts forward.

**Gate Flow Diagram**

```mermaid
flowchart TD
    H["Hints\nhints.yaml"]
    G1{"Hint Gate\nno input gaps\nor duplicate saturation"}
    C["Concepts\nedge_concepts.yaml"]
    G2{"Concept Gate\nthesis set\ninvalidation_signals set\nticket_count >= min-ticket-support"}
    D["Strategy Drafts\nstrategy_drafts/*.yaml"]
    G3{"Draft Gate\nentry/exit/risk/validation_plan\nall populated"}
    T["Exportable Tickets\nexportable_tickets/*.yaml"]
    G4{"Interface Gate v1\nvalidate_ticket_payload\nvalidate_interface_contract"}
    S["strategy.yaml + metadata.json"]

    H --> G1
    G1 -->|"Pass"| C
    G1 -->|"Fail"| H

    C --> G2
    G2 -->|"Pass"| D
    G2 -->|"Fail"| H

    D --> G3
    G3 -->|"Pass"| T
    G3 -->|"Fail"| C

    T --> G4
    G4 -->|"Pass"| S
    G4 -->|"Fail"| D
```

Sources: [docs/edge_candidate_agent_design.md:202-232]()

**Phase I pipeline constraints** enforced by `candidate_contract.py`:
- Required top-level keys: `id`, `name`, `universe`, `signals`, `risk`, `cost_model`, `validation`, `promotion_gates`
- `validation.method == "full_sample"`
- `validation.oos_ratio` must be absent or `null`
- `pivot_breakout` entry requires `vcp_detection` block
- `gap_up_continuation` entry requires `gap_up_detection` block

---

## Strategy Pivot Designer: Feedback Loop

The `strategy-pivot-designer` skill detects when a backtest iteration loop has stalled and generates structurally different strategy architectures. It acts as a feedback mechanism back into the pipeline when parameter tuning reaches a local optimum.

**Stagnation Detection and Pivot Flow**

```mermaid
flowchart LR
    BE["backtest-expert\nevaluate_backtest.py output"]
    AE["detect_stagnation.py\n--append-eval"]
    IH["iteration_history.json"]
    DS["detect_stagnation.py\nrun_all_triggers"]
    DIAG["pivot_diagnosis_*.json\nrecommendation:\ncontinue | pivot | abandon"]
    GP["generate_pivots.py"]
    PD["pivot_drafts/\nresearch_only/*.yaml\nexportable/*.yaml"]
    EC2["export_candidate.py"]
    TSP2["trade-strategy-pipeline\nPhase I"]

    BE --> AE
    AE --> IH
    IH --> DS
    DS --> DIAG
    DIAG -->|"pivot"| GP
    GP --> PD
    PD -->|"exportable"| EC2
    EC2 --> TSP2
    DIAG -->|"continue"| BE
```

### Stagnation Triggers

`detect_stagnation.py` ([skills/strategy-pivot-designer/scripts/detect_stagnation.py]()) evaluates four triggers against an iteration history file:

| Trigger ID | Severity | Condition |
|---|---|---|
| `improvement_plateau` | high | Range of `total_score` in last K iterations < threshold (default K=3, threshold=3) |
| `overfitting_proxy` | medium | Expectancy ≥ 15 AND Risk Management ≥ 15 AND Robustness < 10 AND red flags contain `over_optimized` or `short_test_period` |
| `cost_defeat` | medium | `expectancy < 0.3` AND `profit_factor < 1.3` AND `slippage_tested == True` |
| `tail_risk` | high | `max_drawdown_pct > 35` OR Risk Management score ≤ 5 |

Recommendation priority: `abandon` (score < 30 for 3+ monotonically non-increasing iterations) → `pivot` (any trigger fired) → `continue`.

### Pivot Techniques

`generate_pivots.py` ([skills/strategy-pivot-designer/scripts/generate_pivots.py]()) applies three techniques:

1. **Assumption Inversion** — modifies the strategy's modules based on which trigger fired (e.g., `cost_defeat` → shorten horizon, move to high-liquidity universe)
2. **Archetype Switch** — jumps to a structurally different archetype from `ARCHETYPE_CATALOG` using `compatible_pivots_from` mappings
3. **Objective Reframe** — changes the `success_criteria` (e.g., `tail_risk` → reframe to drawdown minimization)

Pivot proposals are scored by `combined = 0.6 × quality_potential + 0.4 × novelty`, with a maximum of one proposal per target archetype (diversity constraint).

Sources: [skills/strategy-pivot-designer/scripts/detect_stagnation.py:1-465](), [skills/strategy-pivot-designer/scripts/generate_pivots.py:1-300](), [skills/strategy-pivot-designer/SKILL.md:1-85](), [skills/strategy-pivot-designer/references/stagnation_triggers.md:1-100](), [skills/strategy-pivot-designer/references/pivot_techniques.md:1-134]()

---

## Daily Orchestration

The recommended daily run order processes the pipeline in a single pass. The auto-detect step runs only once; hints are fed forward, not looped back through detection.

```bash
# Step 1: Auto-detect candidates from OHLCV
python3 skills/edge-candidate-agent/scripts/auto_detect_candidates.py \
  --ohlcv data/us_ohlcv.parquet \
  --output-dir reports/edge_candidate_auto \
  --top-n 12 --top-research-n 10

# Step 2: Build hints from detector outputs
python3 skills/edge-hint-extractor/scripts/build_hints.py \
  --market-summary reports/edge_candidate_auto/market_summary.json \
  --anomalies reports/edge_candidate_auto/anomalies.json \
  --output reports/edge_hints/hints.yaml

# Step 3: Synthesize concepts from tickets + hints
python3 skills/edge-concept-synthesizer/scripts/synthesize_edge_concepts.py \
  --tickets-dir reports/edge_candidate_auto/tickets \
  --hints reports/edge_hints/hints.yaml \
  --output reports/edge_concepts/edge_concepts.yaml \
  --min-ticket-support 2

# Step 4: Design strategy drafts from concepts
python3 skills/edge-strategy-designer/scripts/design_strategy_drafts.py \
  --concepts reports/edge_concepts/edge_concepts.yaml \
  --output-dir reports/edge_strategy_drafts \
  --exportable-tickets-dir reports/edge_strategy_drafts/exportable_tickets \
  --risk-profile balanced

# Step 5: Export and validate
python3 skills/edge-candidate-agent/scripts/export_candidate.py \
  --ticket reports/edge_strategy_drafts/exportable_tickets/<ticket>.yaml \
  --strategies-dir /path/to/trade-strategy-pipeline/strategies

python3 skills/edge-candidate-agent/scripts/validate_candidate.py \
  --strategy /path/to/trade-strategy-pipeline/strategies/<id>/strategy.yaml
```

Sources: [docs/edge_candidate_agent_design.md:236-285]()

---

## Output Directory Structure

```
reports/
  edge_candidate_auto/
    market_summary.json
    anomalies.json
    watchlist.csv
    daily_report.md
    tickets/
      exportable/*.yaml
      research_only/*.yaml
  edge_hints/
    hints.yaml
  edge_concepts/
    edge_concepts.yaml
  edge_strategy_drafts/
    run_manifest.json
    draft_*.yaml
    exportable_tickets/*.yaml
```

Sources: [docs/edge_candidate_agent_design.md:328-347]()

---

## Operational KPIs

The pipeline health is tracked at three cadences:

| Cadence | Metrics |
|---|---|
| Daily | `concept_count`, `draft_count`, `exportable_ticket_count` (from `run_manifest.json`) |
| Weekly | Concept adoption/rejection rate; Draft pass-back rate; research-only re-prioritization |
| Monthly | Interface Gate pass rate (Draft → `strategy.yaml`); stagnation trigger fire frequency; research-only re-promotion count |

Sources: [docs/edge_candidate_agent_design.md:352-356]()

---

## Design Principles

The pipeline is built around five explicit constraints documented in [docs/edge_candidate_agent_design.md:35-42]():

1. Observations and strategy implementations are never directly connected — an abstraction layer (hints → concepts → drafts) is mandatory.
2. All drafts must carry `thesis` and `invalidation_signals` to maintain explainability.
3. Export eligibility is explicitly separated: `export_ready_v1` is a boolean field on every concept and draft.
4. The `regime` label is propagated through all stages to prevent regime-blind strategy selection.
5. The loop cadence is: daily generation, weekly selection, monthly decay monitoring.

---

