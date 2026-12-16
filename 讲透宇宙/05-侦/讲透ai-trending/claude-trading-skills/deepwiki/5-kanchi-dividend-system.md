<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 5 Kanchi Dividend System · fetched 2026-12-07 -->

# Kanchi Dividend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/kanchi-dividend-review-monitor/SKILL.md](skills/kanchi-dividend-review-monitor/SKILL.md)
- [skills/kanchi-dividend-sop/SKILL.md](skills/kanchi-dividend-sop/SKILL.md)
- [skills/kanchi-dividend-sop/scripts/build_entry_signals.py](skills/kanchi-dividend-sop/scripts/build_entry_signals.py)
- [skills/kanchi-dividend-sop/scripts/build_sop_plan.py](skills/kanchi-dividend-sop/scripts/build_sop_plan.py)
- [skills/kanchi-dividend-sop/scripts/tests/conftest.py](skills/kanchi-dividend-sop/scripts/tests/conftest.py)
- [skills/kanchi-dividend-sop/scripts/tests/test_build_entry_signals.py](skills/kanchi-dividend-sop/scripts/tests/test_build_entry_signals.py)
- [skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py](skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py)
- [skills/kanchi-dividend-us-tax-accounting/SKILL.md](skills/kanchi-dividend-us-tax-accounting/SKILL.md)
- [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py)
- [zip-packages/kanchi-dividend-review-monitor.zip](zip-packages/kanchi-dividend-review-monitor.zip)
- [zip-packages/kanchi-dividend-sop.zip](zip-packages/kanchi-dividend-sop.zip)
- [zip-packages/kanchi-dividend-us-tax-accounting.zip](zip-packages/kanchi-dividend-us-tax-accounting.zip)

</details>



## Purpose and Scope

The Kanchi Dividend System adapts the Japanese かんち式配当投資 (Kanchi-style dividend investing) methodology into a three-skill AI workflow for managing US equity income portfolios. It covers the full lifecycle from initial stock screening through ongoing risk monitoring and annual tax planning.

This page describes the role of each skill, how they interact, and the data contracts they exchange. For detailed documentation of each skill, see:

- [Kanchi Dividend SOP](#5.1) — 8-step screening and entry planning workflow
- [Kanchi Dividend Review Monitor](#5.2) — T1–T5 anomaly detection and review queue
- [Kanchi Dividend Tax Accounting](#5.3) — distribution classification and account placement

For the upstream screeners that generate input ticker lists, see [Dividend Screeners](#2.3).

---

## System Architecture

The three skills form a directed pipeline with two feedback loops. The SOP skill always runs first and owns the ticker universe. The Review Monitor and Tax Accounting skills both consume SOP output and can send information back to it.

**Diagram: Kanchi Dividend System — Skill and Script Relationships**

```mermaid
flowchart TD
    subgraph upstream["Upstream Inputs"]
        scrn["screen_dividend_stocks.py\nscreen_dividend_growth_rsi.py"]
        usertickers["User-supplied ticker list"]
        fmp["FMP API\n(quote / profile / key-metrics)"]
    end

    subgraph sop["kanchi-dividend-sop"]
        sopplan["build_sop_plan.py"]
        sopentry["build_entry_signals.py"]
    end

    subgraph monitor["kanchi-dividend-review-monitor"]
        revq["build_review_queue.py\nT1-T5 rule engine"]
    end

    subgraph taxskill["kanchi-dividend-us-tax-accounting"]
        taxsheet["build_tax_planning_sheet.py\nclassify_holding + PlanningRow"]
    end

    scrn -->|"ticker list"| sopplan
    usertickers -->|"ticker list"| sopplan
    fmp -->|"price / dividend / yield history"| sopentry
    sopplan -->|"SOP plan scaffold"| sopentry

    sopplan -->|"ticker universe + assumptions"| revq
    sopplan -->|"holdings list JSON"| taxsheet

    revq -->|"WARN / REVIEW context"| taxsheet
    revq -->|"REVIEW triggers re-underwriting"| sopplan
    taxsheet -->|"account-location constraints"| sopplan
```

Sources: [skills/kanchi-dividend-sop/SKILL.md:150-154](), [skills/kanchi-dividend-review-monitor/SKILL.md:113-116](), [skills/kanchi-dividend-us-tax-accounting/SKILL.md:99-103]()

---

## Skill Execution Order

The intended sequence is fixed:

1. **kanchi-dividend-sop** — runs first; builds the universe, applies Steps 1–5 screening, and produces entry-signal artifacts.
2. **kanchi-dividend-review-monitor** — monitors the resulting holdings for anomalies and populates the review queue.
3. **kanchi-dividend-us-tax-accounting** — classifies each holding's distribution and recommends account placement, consuming both the SOP holdings list and any risk context from the monitor.

The Review Monitor and Tax Accounting skills can each feed information back to the SOP for re-evaluation. A system-wide non-negotiable rule applies: **no automated sell action is ever taken**. All escalations produce `WARN` or `REVIEW` evidence requiring human confirmation before any position change.

Sources: [skills/kanchi-dividend-sop/SKILL.md:150-154](), [skills/kanchi-dividend-review-monitor/SKILL.md:34-35]()

---

## Data Handoff Contracts

The skills exchange data via JSON files. The following table summarizes the contracts.

| Sender | Receiver | Payload | Minimum Required Fields |
|---|---|---|---|
| `kanchi-dividend-sop` | `kanchi-dividend-review-monitor` | Ticker universe + baseline assumptions | `ticker`, `instrument_type`, `dividend.latest_regular`, `dividend.prior_regular` |
| `kanchi-dividend-sop` | `kanchi-dividend-us-tax-accounting` | Holdings list | `ticker`, `instrument_type`, `account_type` |
| `kanchi-dividend-review-monitor` | `kanchi-dividend-us-tax-accounting` | Per-ticker risk state | `WARN`/`REVIEW` state + trigger evidence |
| `kanchi-dividend-review-monitor` | `kanchi-dividend-sop` | REVIEW tickets | Trigger IDs, evidence string, suspected failure mode |
| `kanchi-dividend-us-tax-accounting` | `kanchi-dividend-sop` | Account-location constraints | `classification`, `location_hint` per ticker |

**Diagram: Inter-Skill JSON Payload Flows**

```mermaid
sequenceDiagram
    participant SOP as "kanchi-dividend-sop"
    participant MON as "kanchi-dividend-review-monitor"
    participant TAX as "kanchi-dividend-us-tax-accounting"

    SOP->>MON: "ticker universe + baseline assumptions JSON"
    SOP->>TAX: "holdings list JSON (ticker, instrument_type, account_type)"
    MON->>TAX: "WARN/REVIEW risk event context"
    TAX->>SOP: "account-location constraints (location_hint per ticker)"
    MON->>SOP: "REVIEW tickets (trigger IDs + evidence)"
```

Sources: [skills/kanchi-dividend-sop/SKILL.md:150-154](), [skills/kanchi-dividend-review-monitor/SKILL.md:21-31](), [skills/kanchi-dividend-review-monitor/SKILL.md:113-116](), [skills/kanchi-dividend-us-tax-accounting/SKILL.md:23-27](), [skills/kanchi-dividend-us-tax-accounting/SKILL.md:99-103]()

---

## Skill: kanchi-dividend-sop

### Role

The SOP skill is the entry point for the entire system. It establishes the investable universe, filters and scores each candidate across five Kanchi criteria, and computes limit-order entry targets. Its output—a holdings JSON and entry-signal artifacts—feeds all downstream skills.

### 8-Step Workflow

| Step | Name | Key Action | Output |
|---|---|---|---|
| 1 | Mandate definition | Lock objective, position limits, account-type context | Parameters document |
| 2 | Universe building | Populate core and satellite ticker buckets | Grouped ticker list |
| 3 | Kanchi Step 1: yield filter | Require ≥ 3.5%; flag ≥ 8% as `deep-dive-required` | `PASS` / `FAIL` / `deep-dive-required` |
| 4 | Kanchi Step 2: growth and safety | Check revenue/EPS trend, payout ratio, FCF coverage | `PASS` / `HOLD-FOR-REVIEW` / `FAIL` |
| 5 | Kanchi Step 3: valuation | Apply sector-adapted method (PER×PBR / P/FFO / P/FCF) | Valuation method + result |
| 6 | Kanchi Step 4: one-off event filter | Reject profits relying on asset sales, litigation, tax spikes | `PASS` / `FAIL` with one-line evidence |
| 7 | Kanchi Step 5: buy-on-weakness | Compute yield-based entry trigger using 5Y average + alpha | Entry signal status |
| 8 | Output production | Screening table, one-page memo, limit-order plan | Three standardized artifacts |

Sources: [skills/kanchi-dividend-sop/SKILL.md:46-141]()

### build_sop_plan.py

Generates a deterministic SOP planning markdown scaffold.

| Function | Purpose |
|---|---|
| `parse_ticker_csv` | Normalizes and deduplicates a comma-separated ticker string to uppercase |
| `load_candidates` | Reads candidates and `profile` from a JSON file or CSV string |
| `normalize_candidates` | Converts raw JSON entries (string or dict) to `{ticker, bucket}` dicts |
| `render_markdown` | Produces a markdown table with Step1–Step5 columns all initialized to `todo` |

```bash
python3 skills/kanchi-dividend-sop/scripts/build_sop_plan.py \
  --tickers "JNJ,PG,KO" \
  --output-dir reports/
```

Output: `reports/kanchi_sop_plan_<as_of>.md`. All five Kanchi step columns are scaffolded as `todo` placeholders for the analyst to complete.

Sources: [skills/kanchi-dividend-sop/scripts/build_sop_plan.py:1-141]()

### build_entry_signals.py

Fetches live FMP data and computes Kanchi Step 5 entry signals. The core computation is inside `build_entry_row`.

**Diagram: Entry Signal Computation in build_entry_row()**

```mermaid
flowchart TD
    QUOTES["FMPClient.get_batch_quotes()"] -->|"price"| ROW
    PROFILES["FMPClient.get_batch_profiles()"] -->|"lastDiv = annual_dividend"| ROW
    KEYMETRICS["FMPClient.get_key_metrics(limit=10)"] --> NY["normalize_metrics_yields(max_points=5)"]
    NY -->|"yields_5y list"| AVG["average(yields_5y) = avg_5y_yield_pct"]
    AVG -->|"+ alpha_pp"| TY["target_yield_pct"]
    TY -->|"annual_dividend / target_yield_pct"| BTP["buy_target_price"]
    BTP --> ROW["build_entry_row()"]
    ROW --> SIG{"price vs buy_target_price"}
    SIG -->|"price <= buy_target_price"| TRIG["signal: TRIGGERED"]
    SIG -->|"price > buy_target_price"| WAIT["signal: WAIT"]
    SIG -->|"data missing"| ASSM["signal: ASSUMPTION-REQUIRED"]
```

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:81-99](), [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:188-250]()

**Entry Signal Statuses**

| Signal | Condition |
|---|---|
| `TRIGGERED` | Current price ≤ computed `buy_target_price` |
| `WAIT` | Current price > computed `buy_target_price` |
| `ASSUMPTION-REQUIRED` | Price or `buy_target_price` could not be computed (missing quote, profile, or yield history) |

The `--alpha-pp` argument (default `0.5`) adds percentage points above the 5-year average yield to set the entry target. `normalize_metrics_yields` applies a scale guard: FMP `dividendYield` values ≤ 1.5 are multiplied by 100 to convert from decimal to percent form.

Output: `kanchi_entry_signals_<as_of>.json`, `.csv`, and `.md` in the output directory.

```bash
python3 skills/kanchi-dividend-sop/scripts/build_entry_signals.py \
  --tickers "JNJ,PG,KO" \
  --alpha-pp 0.5 \
  --output-dir reports/
```

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:323-404]()

### Reference Files

| File | Purpose |
|---|---|
| `references/default-thresholds.md` | Baseline thresholds and investor-profile tuning |
| `references/valuation-and-one-off-checks.md` | Sector valuation map and one-off event checklist |
| `references/stock-note-template.md` | One-page stock memo template per candidate |

Sources: [skills/kanchi-dividend-sop/SKILL.md:162-170]()

---

## Skill: kanchi-dividend-review-monitor

### Role

Operates on an existing holding set to detect dividend-risk anomalies and escalate them to a human review queue. It never issues sell orders; all outputs are evidence documents for human review.

### T1–T5 Trigger Definitions

| Trigger | Event | Default Cadence |
|---|---|---|
| T1 | Dividend cut or suspension | Daily |
| T2 | Coverage deterioration (FCF / FFO / NII vs dividends paid) | Quarterly |
| T3 | Proxy credit stress (net debt, interest coverage, buyback/dividend ratio) | Weekly |
| T4 | SEC 8-K keyword scan for governance or risk language | Daily |
| T5 | Structural decline scoring (revenue CAGR, margin trend, guidance) | Quarterly |

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:46-54]()

### OK / WARN / REVIEW State Machine

**Diagram: Review Monitor States**

```mermaid
stateDiagram-v2
    [*] --> OK : no triggers fired
    OK --> WARN : T2 coverage / T3 credit / T5 structural
    OK --> REVIEW : T1 dividend cut / T4 8-K keyword
    WARN --> REVIEW : trigger escalation
    REVIEW --> [*] : human review ticket created
```

| State | Prescribed Action |
|---|---|
| `OK` | No action |
| `WARN` | Add to next check cycle; pause optional position adds |
| `REVIEW` | Generate immediate human review ticket; pause all adds |

When multiple triggers fire, all findings are retained in an audit trail and the final state is promoted to the highest severity. Each finding is stored as a single-line evidence string.

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:36-43](), [skills/kanchi-dividend-review-monitor/SKILL.md:80-94]()

### build_review_queue.py

The rule engine that applies T1–T5 triggers and outputs the review queue.

```bash
python3 skills/kanchi-dividend-review-monitor/scripts/build_review_queue.py \
  --input /path/to/monitor_input.json \
  --output /path/to/review_queue.json \
  --markdown /path/to/review_queue.md
```

For each `REVIEW` ticker, the script generates a human review ticket using `references/review-ticket-template.md` containing trigger IDs, evidence, suspected failure mode, and required manual checks.

**Input**: Normalized JSON per `references/input-schema.md`. Minimum fields: `ticker`, `instrument_type`, `dividend.latest_regular`, `dividend.prior_regular`.

**Output contract**:

| Artifact | Contents |
|---|---|
| Queue JSON | Summary counts (`OK` / `WARN` / `REVIEW`) + ticker-level findings |
| Markdown dashboard | Quick-triage view of all states |
| REVIEW tickets | Per-ticker ticket following `review-ticket-template.md` |

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:56-124]()

---

## Skill: kanchi-dividend-us-tax-accounting

### Role

Classifies each holding's dividend distributions as qualified or ordinary, validates holding-period eligibility, and recommends whether to hold the position in a taxable or tax-advantaged account. Outputs a planning memo for year-end preparation. Final tax filing decisions are always deferred to a CPA.

### 5-Step Workflow

| Step | Description |
|---|---|
| 1 | Classify each distribution stream: qualified / ordinary / REIT-BDC components |
| 2 | Validate holding-period eligibility: 61-day window for common stock, 91-day for preferred |
| 3 | Map to IRS reporting fields: ordinary dividends total and qualified dividend subset |
| 4 | Build account-location recommendation using `references/account-location-matrix.md` |
| 5 | Produce annual planning memo using `references/annual-tax-memo-template.md` |

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:43-87]()

### build_tax_planning_sheet.py

Generates deterministic tax planning artifacts from a holdings JSON. Key code entities:

| Entity | Type | Purpose |
|---|---|---|
| `PlanningRow` | `dataclass` | Holds per-holding result: `ticker`, `instrument_type`, `account_type`, `hold_days_in_window`, `classification`, `location_hint`, `note` |
| `classify_holding` | function | Routes each holding dict through instrument-type and holding-period logic; returns a `PlanningRow` |
| `required_days` | function | Returns 91 for `preferred` security type, 61 for all others |
| `render_markdown` | function | Produces the markdown planning sheet |
| `write_csv` | function | Writes the CSV version of the planning sheet |

**Diagram: classify_holding() Routing Logic**

```mermaid
flowchart TD
    H["holding dict\nticker / instrument_type / account_type / hold_days_in_window"] --> IT{"instrument_type?"}
    IT -->|"reit or bdc"| OL1["classification: ordinary_likely\nlocation_hint: tax_advantaged_preferred"]
    IT -->|"mlp"| MLP["classification: out_of_scope_mlp\nlocation_hint: case_by_case"]
    IT -->|"stock"| HD{"hold_days_in_window present?"}
    HD -->|"None"| AR["classification: assumption_required\nlocation_hint: taxable_preferred"]
    HD -->|"present"| RD["required_days(security_type)\n91 preferred / 61 common"]
    RD --> CMP{"hold_days >= threshold?"}
    CMP -->|"yes"| QL["classification: qualified_likely\nlocation_hint: taxable_preferred"]
    CMP -->|"no"| OL2["classification: ordinary_likely\nlocation_hint: taxable_preferred"]
```

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:15-94]()

**Classification and Location Hint Summary**

| `classification` | `location_hint` | Typical Instrument |
|---|---|---|
| `qualified_likely` | `taxable_preferred` | Common stock with sufficient hold days |
| `ordinary_likely` | `taxable_preferred` | Common stock with insufficient hold days |
| `ordinary_likely` | `tax_advantaged_preferred` | REIT, BDC |
| `out_of_scope_mlp` | `case_by_case` | MLP (K-1 / UBTI complexity) |
| `assumption_required` | `taxable_preferred` | Stock with missing `hold_days_in_window` |

```bash
python3 skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py \
  --input /path/to/tax_input.json \
  --output-dir reports/
```

The input JSON must contain a `holdings` list. Output files: `tax_planning_sheet_<as_of>.md` and `tax_planning_sheet_<as_of>.csv`.

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:155-185]()

### Reference Files

| File | Purpose |
|---|---|
| `references/qualified-dividend-checklist.md` | Holding-period and classification verification checks |
| `references/account-location-matrix.md` | Placement matrix by account type and instrument class |
| `references/annual-tax-memo-template.md` | Reusable annual memo structure for CPA handoff |

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:104-110]()

---

