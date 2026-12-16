<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [skills/theme-detector/scripts/representative_stock_selector.py](skills/theme-detector/scripts/representative_stock_selector.py)
- [skills/theme-detector/scripts/tests/README.md](skills/theme-detector/scripts/tests/README.md)
- [skills/theme-detector/scripts/tests/test_representative_stock_selector.py](skills/theme-detector/scripts/tests/test_representative_stock_selector.py)
- [zip-packages/theme-detector.zip](zip-packages/theme-detector.zip)

</details>



This page describes the purpose, structure, and deployment modes of the `claude-trading-skills` repository, and provides a navigational roadmap to the rest of this wiki. It does not cover the internals of any individual skill — those are documented in their respective pages (see the table of contents).

---

## Purpose

`claude-trading-skills` is a curated collection of Claude **Skills** for equity investors and traders. Each skill bundles:

- A `SKILL.md` file with YAML frontmatter (triggers Claude to load the skill) and a workflow body (instructions Claude executes)
- Domain-specific reference documents in `references/`
- Optional executable Python helper scripts in `scripts/`
- Optional output templates in `assets/`

Skills span market analysis, stock screening, strategy development, dividend portfolio management, institutional flow tracking, and automated skill quality improvement.

---

## Repository Layout

```
claude-trading-skills/
├── skills/                   # All skill source folders (one per skill)
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── references/
│       ├── scripts/
│       └── assets/
├── zip-packages/             # Pre-built ZIP archives for Claude web app upload
├── scripts/                  # Repo-level orchestration scripts
│   ├── run_skill_improvement_loop.py
│   └── run_skill_improvement.sh
├── launchd/                  # macOS launchd agent for scheduled improvement loop
├── logs/                     # State files and improvement loop logs
├── reports/                  # Generated analysis outputs (gitignored)
├── pyproject.toml            # Build config, linting, test, and security settings
├── .github/workflows/ci.yml  # CI pipeline
├── README.md                 # English skill catalog and usage guide
└── README.ja.md              # Japanese translation of README
```

Sources: [README.md:1-22](), [CLAUDE.md:14-55]()

---

## Deployment Modes

Skills are consumed in two modes. The source folder and the ZIP contain identical content.

**Deployment comparison table**

| Mode | Artifact | How to install |
|---|---|---|
| Claude web app | ZIP from `zip-packages/` | Upload via **Settings → Skills** in browser |
| Claude Code (desktop/CLI) | Skill folder from `skills/` | Copy into Claude Code Skills directory, restart |

> Tip from [README.md:22-22](): "Edit a source folder if you want to customize a skill, then re-zip it before uploading to the web app."

**Packaging** is handled by `package_skill.py` (provided by the `skill-creator` plugin). See page [1.1](#1.1) for details on packaging and the skill structure.

Sources: [README.md:11-22](), [CLAUDE.md:81-90]()

---

## Skill Loading Mechanism

**Skill loading sequence diagram**

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Claude Runtime" as runtime
    participant "SKILL.md frontmatter" as meta
    participant "SKILL.md body" as body
    participant "references/" as refs
    participant "scripts/" as scripts

    user->>runtime: "Sends a message"
    runtime->>meta: "Reads YAML frontmatter (name, description)"
    meta-->>runtime: "Skill matched via description"
    runtime->>body: "Loads workflow instructions"
    body-->>runtime: "Workflow steps loaded"
    runtime->>refs: "Conditionally loads reference docs"
    refs-->>runtime: "Domain knowledge available"
    runtime->>scripts: "Invokes scripts on demand"
    scripts-->>runtime: "Data or reports returned"
```

Sources: [CLAUDE.md:31-45]()

---

## Skill Catalog

The repository contains the following skills, organized by functional group. Each group has a dedicated wiki section.

### Market Analysis Skills — [Section 3](#3)

| Skill folder | Primary purpose | API |
|---|---|---|
| `market-breadth-analyzer` | 6-component breadth scoring from CSV | None |
| `uptrend-analyzer` | Uptrend ratio dashboard, 5-component scoring | None |
| `market-top-detector` | Distribution day / topping pattern detection | FMP |
| `macro-regime-detector` | Cross-asset ETF ratio regime classification | FMP |
| `us-market-bubble-detector` | Minsky/Kindleberger bubble scoring | None |
| `economic-calendar-fetcher` | FMP economic event calendar | FMP |
| `ftd-detector` | Follow-Through Day bottom detection | FMP |
| `sector-analyst` | Sector rotation chart analysis | None |
| `breadth-chart-analyst` | Breadth index chart analysis | None |
| `market-news-analyst` | WebSearch news impact scoring | None |
| `market-environment-analysis` | Macro briefing template | None |

### Stock Screening Skills — [Section 2](#2)

| Skill folder | Primary purpose | API |
|---|---|---|
| `vcp-screener` | Minervini VCP pattern detection | FMP |
| `canslim-screener` | O'Neil CANSLIM 6-component scoring | FMP + Finviz |
| `value-dividend-screener` | High-yield dividend screening | FMP (+ FINVIZ optional) |
| `dividend-growth-pullback-screener` | Dividend growth + RSI oversold | FMP (+ FINVIZ optional) |
| `theme-detector` | Cross-sector theme detection | FINVIZ public / FMP optional |
| `earnings-trade-analyzer` | Post-earnings 5-factor gap scoring | FMP |
| `pead-screener` | PEAD weekly candle breakout screening | FMP |

### Edge Strategy Pipeline — [Section 4](#4)

| Skill folder | Primary purpose | API |
|---|---|---|
| `edge-candidate-agent` | OHLCV → research tickets → `strategy.yaml` | None |
| `edge-strategy-designer` | Strategy draft generation from concepts | None |
| `strategy-pivot-designer` | Stagnation detection + pivot proposals | None |

### Kanchi Dividend System — [Section 5](#5)

| Skill folder | Primary purpose | API |
|---|---|---|
| `kanchi-dividend-sop` | 5-step dividend screening workflow | None |
| `kanchi-dividend-review-monitor` | T1-T5 anomaly detection → OK/WARN/REVIEW | None |
| `kanchi-dividend-us-tax-accounting` | Qualified vs. ordinary dividend classification | None |

### Additional Skills — [Section 8](#8)

| Skill folder | Primary purpose | API |
|---|---|---|
| `institutional-flow-tracker` | 13F SEC filing smart money analysis | FMP |
| `options-strategy-advisor` | Black-Scholes pricing and Greeks | FMP optional |
| `portfolio-manager` | Alpaca MCP live portfolio analysis | Alpaca |
| `pair-trade-screener` | Cointegration-based pair identification | FMP |
| `backtest-expert` | Strategy validation framework | None |
| `us-stock-analysis` | Fundamental + technical equity research | None |
| `scenario-analyzer` | 18-month scenario projections from headlines | None |
| `earnings-calendar` | Upcoming earnings by market cap | FMP |
| `stanley-druckenmiller-investment` | Macro positioning philosophy | None |

### Skill Quality — [Section 7](#7)

| Skill folder | Primary purpose | API |
|---|---|---|
| `dual-axis-skill-reviewer` | Deterministic auto-scoring + optional LLM review | None |

Sources: [README.md:24-400](), [CLAUDE.md:118-142]()

---

## External API Ecosystem

Three external APIs are used across skills. Key management follows the same pattern in every script: check `os.environ` first, fall back to `--api-key` CLI argument.

**API requirements overview diagram**

```mermaid
graph LR
    subgraph "Skills"
        S1["vcp-screener"]
        S2["canslim-screener"]
        S3["macro-regime-detector"]
        S4["market-breadth-analyzer"]
        S5["theme-detector"]
        S6["portfolio-manager"]
        S7["value-dividend-screener"]
        S8["earnings-trade-analyzer"]
    end

    subgraph "External APIs"
        FMP["FMP API\n(financialmodelingprep.com)\nFree: 250 req/day"]
        FINVIZ["FINVIZ Elite\n($39.99/mo)\nenv: FINVIZ_API_KEY"]
        ALPACA["Alpaca MCP Server\n(alpaca.markets)\nenv: ALPACA_API_KEY"]
        FREE["No API Key\n(CSV, WebSearch,\nyfinance)"]
    end

    S1 --> FMP
    S2 --> FMP
    S2 --> FINVIZ
    S3 --> FMP
    S8 --> FMP
    S7 --> FMP
    S7 -.->|"optional"| FINVIZ
    S5 -.->|"optional"| FINVIZ
    S5 -.->|"optional"| FMP
    S4 --> FREE
    S6 --> ALPACA
```

**Environment variable names**

| API | Environment variable | CLI fallback |
|---|---|---|
| Financial Modeling Prep | `FMP_API_KEY` | `--api-key YOUR_KEY` |
| FINVIZ Elite | `FINVIZ_API_KEY` | `--finviz-api-key YOUR_KEY` |
| Alpaca | `ALPACA_API_KEY`, `ALPACA_SECRET_KEY`, `ALPACA_PAPER` | Via MCP server config |

For full per-skill API requirements, see [CLAUDE.md:120-141]() and [README.md:413-461](). For detailed API integration patterns, see page [1.2](#1.2).

Sources: [CLAUDE.md:115-210](), [README.md:409-462]()

---

## Skill Quality and Improvement Loop

The repository ships a self-improvement system that runs on a daily `launchd` schedule (macOS). It scores each skill with `dual-axis-skill-reviewer`, then applies Claude CLI improvements if the score is below 90/100, and opens a GitHub PR.

**Improvement loop high-level flow**

```mermaid
flowchart TD
    A["launchd\ncom.trade-analysis.skill-improvement.plist\n(daily 05:00)"]
    B["run_skill_improvement.sh"]
    C["run_skill_improvement_loop.py\n(PID lock, round-robin via\nlogs/.skill_improvement_state.json)"]
    D["run_dual_axis_review.py\n(auto_review.score)"]
    E{{"score < 90?"}}
    F["claude -p\n(apply SKILL.md edits)"]
    G["Re-score with tests"]
    H{{"score improved?"}}
    I["git commit + gh pr create"]
    J["rollback"]
    K["reports/skill-improvement-log/\nYYYY-MM-DD_summary.md"]

    A --> B --> C --> D --> E
    E -->|"Yes"| F --> G --> H
    E -->|"No"| K
    H -->|"Yes"| I --> K
    H -->|"No"| J --> K
```

Key files:

| File | Role |
|---|---|
| `scripts/run_skill_improvement_loop.py` | Orchestrator: selection, scoring, improvement, PR |
| `scripts/run_skill_improvement.sh` | Thin shell wrapper for launchd |
| `launchd/com.trade-analysis.skill-improvement.plist` | macOS launchd agent |
| `skills/dual-axis-skill-reviewer/` | Scoring engine (5-category deterministic) |
| `logs/.skill_improvement_state.json` | Round-robin state + 60-entry history |
| `reports/skill-improvement-log/` | Daily summary outputs |

See page [7](#7) for the reviewer internals and page [7.2](#7.2) for the orchestration loop.

Sources: [README.md:351-403](), [CLAUDE.md:346-402]()

---

## CI Pipeline

The GitHub Actions workflow at [.github/workflows/ci.yml:1-186]() runs three jobs on every PR and push to `main`:

| Job | Tools | What it checks |
|---|---|---|
| `lint` | `ruff==0.9.6`, `codespell` | Code style, formatting, spelling across `skills/` and `scripts/` |
| `test` | `pytest`, `pytest-cov` | Per-skill test isolation (each skill run separately to avoid module name collisions); coverage threshold 40% |
| `security` | `bandit`, `detect-secrets` | Static AST security scan; secret detection compared against `.secrets.baseline` |

Tests are isolated per skill because multiple skills define modules with the same name (`scorer.py`, `helpers.py`, etc.). See [pyproject.toml:47-68]() for the test path configuration and [.github/workflows/ci.yml:48-126]() for the per-skill pytest invocations.

For full development workflow details, see page [1.3](#1.3).

Sources: [.github/workflows/ci.yml:1-186](), [pyproject.toml:47-96](), [CLAUDE.md:104-115]()

---

## Wiki Navigation

| Section | Title | What it covers |
|---|---|---|
| [1.1](#1.1) | Skill System Architecture | `SKILL.md` format, loading sequence, packaging with `package_skill.py` |
| [1.2](#1.2) | API Integrations | FMP endpoints, FINVIZ Elite, Alpaca, rate limiting patterns |
| [1.3](#1.3) | Development Workflow and CI | TDD workflow, CI pipeline, skill-creator plugin, improvement loop |
| [2](#2) | Stock Screening Skills | VCP, CANSLIM, Dividend, Theme Detector, Earnings |
| [3](#3) | Market Analysis Skills | Breadth, Top Detector, Macro Regime, Bubble Detector, Economic Calendar |
| [4](#4) | Edge Strategy Pipeline | Hint Extractor → Candidate Agent → Strategy Designer → Pivot Designer |
| [5](#5) | Kanchi Dividend System | SOP → Review Monitor → Tax Accounting |
| [6](#6) | Institutional Flow Tracker | 13F analysis, `SingleStockAnalyzer`, data quality grading |
| [7](#7) | Skill Quality and Improvement | Dual-Axis Reviewer + Improvement Loop |
| [8](#8) | Additional Skills | Options, Pair Trade, Portfolio Manager, misc |

---

