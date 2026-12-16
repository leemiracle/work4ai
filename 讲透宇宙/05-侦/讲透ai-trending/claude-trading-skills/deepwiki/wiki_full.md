# Page: Overview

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

# Page: Skill System Architecture

# Skill System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [skills/dual-axis-skill-reviewer/SKILL.md](skills/dual-axis-skill-reviewer/SKILL.md)
- [skills/dual-axis-skill-reviewer/references/llm_review_schema.md](skills/dual-axis-skill-reviewer/references/llm_review_schema.md)
- [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](skills/dual-axis-skill-reviewer/references/scoring_rubric.md)
- [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/__init__.py](skills/dual-axis-skill-reviewer/scripts/tests/__init__.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](skills/dual-axis-skill-reviewer/scripts/tests/conftest.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py)
- [zip-packages/theme-detector.zip](zip-packages/theme-detector.zip)

</details>



## Purpose and Scope

This page documents the internal structure shared by every skill in the repository: the directory layout, `SKILL.md` format, how Claude discovers and invokes skills, and how skills are packaged for the two supported deployment targets. For the external API integrations used by individual skills, see [API Integrations](#1.2). For the CI pipeline, automated tests, and the quality improvement loop, see [Development Workflow and CI](#1.3) and [Skill Quality and Improvement](#7).

---

## Standard Skill Directory Layout

Every skill lives under `skills/<skill-name>/` and follows a four-directory convention.

**Skill Directory Structure and Code Interactions**

```mermaid
flowchart TD
    root["skills/skill-name/"] --> skillmd["SKILL.md (required)"]
    root --> refs["references/ (optional)"]
    root --> scripts["scripts/ (optional)"]
    root --> assets["assets/ (optional)"]

    skillmd --> fm["YAML frontmatter: name, description, requires_api_key"]
    skillmd --> body["Workflow body: imperative instructions for Claude"]

    refs --> refmd["*.md knowledge bases, loaded selectively by Claude at runtime"]
    scripts --> pyscripts["*.py helpers, executed on demand as subprocesses via score_skill()"]
    assets --> templates["Output templates used in report generation"]

    discover_skills["discover_skills(project_root)<br/>glob('skills/*/SKILL.md')"] --> root
    parse_frontmatter["parse_frontmatter(lines)"] --> fm
    score_skill["score_skill(project_root, skill_file, skip_tests)"] --> skillmd
    score_skill --> refs
    score_skill --> scripts
```

Sources: [CLAUDE.md:14-36](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:101-103](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-462]()

| Path | Required | Role |
|---|---|---|
| `SKILL.md` | ✅ | Frontmatter metadata + Claude workflow instructions |
| `references/` | Optional | Markdown knowledge bases read selectively at runtime |
| `scripts/` | Optional | Python helpers for API calls and report generation |
| `assets/` | Optional | Structural templates used when generating output files |

Scripts are **never auto-loaded** into Claude's context — they run only when explicitly invoked in a workflow. References are **loaded conditionally** based on what the running analysis requires, keeping token usage predictable.

Sources: [CLAUDE.md:38-54]()

---

## SKILL.md Anatomy

`SKILL.md` is the single required file in every skill. It consists of a YAML frontmatter block followed by a markdown body.

### Frontmatter

Claude reads the frontmatter first — before the body — to register the skill and match it against user intent.

```yaml
---
name: dual-axis-skill-reviewer
description: "Review skills in any project using a dual-axis method: ..."
requires_api_key: false
---
```

| Field | Required | Notes |
|---|---|---|
| `name` | ✅ | Must exactly match the skill's directory name |
| `description` | ✅ | Natural language; Claude matches user intent against this string |
| `requires_api_key` | Optional | `true`/`false` hint; adjusts structural validator scoring |

The `parse_frontmatter()` function extracts these fields from the `---` block. If `name` does not match the directory name, `score_skill()` emits a `medium`-severity finding.

Sources: [skills/dual-axis-skill-reviewer/SKILL.md:1-4](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:138-167](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:477-490]()

### Body: Required Sections

The markdown body contains workflow instructions addressed to Claude in imperative form. The `score_skill()` function validates the presence of five `##`-level sections (each worth 5 points toward the workflow coverage score):

| Section | Accepted Headings |
|---|---|
| When to Use | `## When to Use`, `## When to Use This Skill` |
| Prerequisites | `## Prerequisites`, `## Input Requirements` |
| Workflow | `## Workflow`, `## Execution Workflow`, `## Evaluation Process`, any `## <Domain> Workflow` |
| Output | `## Output`, `## Output Files` |
| Resources | `## Resources`, `## Reference Documents`, `## Data Sources`, `## Available Reference Documentation`, any `## <Domain> Reference Documentation` |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:503-546]()

### Writing Conventions

- Use imperative verb forms: `Analyze the chart`, `Generate report`, not `You should analyze`.
- All instructions target Claude as executor, not the user.
- Bash code blocks must use repo-root-relative script paths (`skills/<name>/scripts/...`) and point `--output-dir` to `reports/`.

Sources: [CLAUDE.md:519-542]()

---

## Progressive Loading Model

Claude loads skill content in four ordered phases. Later phases do not activate unless triggered by the workflow.

**Skill Loading Phases Mapped to File Locations**

```mermaid
sequenceDiagram
    participant C as "Claude Runtime"
    participant FM as "SKILL.md (frontmatter: name, description)"
    participant Body as "SKILL.md (body: required sections)"
    participant Refs as "references/*.md"
    participant Scr as "scripts/*.py"

    C->>FM: "Phase 1: Read frontmatter at skill registration"
    Note over C,FM: "Skill registered — description string drives intent matching"
    C->>Body: "Phase 2: Load full body when skill is invoked"
    Note over C,Body: "Workflow instructions become active Claude context"
    C->>Refs: "Phase 3: Load reference files selectively during analysis"
    Note over C,Refs: "Only relevant knowledge files loaded — minimizes token use"
    C->>Scr: "Phase 4: Execute scripts on demand as subprocesses"
    Note over C,Scr: "Script source is never parsed into Claude context"
```

Sources: [CLAUDE.md:33-36]()

---

## Skill Classification

The dual-axis reviewer classifies every skill into one of two types, adjusting scoring so knowledge-only skills are not penalized for absent scripts.

Classification logic in `score_skill()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:456-460]():

```
skill_type = "knowledge_only" if script_count == 0 and ref_count > 0
             else "execution_or_hybrid"
```

| `skill_type` | Condition | Scoring adjustment |
|---|---|---|
| `knowledge_only` | No `scripts/*.py`, has `references/*.md` | No penalty for missing bash examples or tests |
| `execution_or_hybrid` | At least one `scripts/*.py` | Full validation: bash examples, path hygiene, test files required |

Knowledge-only skills apply domain knowledge through `references/` files and Claude's reasoning (e.g., `backtest-expert`, `sector-analyst`). Execution skills run Python helpers to fetch data, score candidates, and write structured reports (e.g., `vcp-screener`, `economic-calendar-fetcher`).

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:454-460](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:35-40]()

---

## Output Conventions

Skills that produce file output follow a shared convention enforced by the structural validator:

- Reports are written to the `reports/` directory (created if absent). The `reports/` directory is listed in `.gitignore` and is not committed.
- Filename pattern: `<skill>_<analysis-type>_<YYYY-MM-DD>.md` and a matching `.json` file.
- Scripts default `--output-dir` to `reports/` or accept it as a CLI argument.
- Output templates, when used, live in `assets/`.

Writing output into `scripts/` instead of `reports/` is flagged as a `medium`-severity finding.

Sources: [CLAUDE.md:50-54](), [.gitignore:35](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:567-583]()

---

## Deployment Modes

The repository supports two deployment targets. Source folders and ZIP archives contain identical content; packaging exists solely for distribution convenience.

**Two Skill Deployment Paths**

```mermaid
flowchart LR
    src["skills/skill-name/ (source folder in repo)"]

    src -->|"package_skill.py"| zip["zip-packages/skill-name.zip"]
    src -->|"copy or symlink"| ccdir["Claude Code Skills Directory"]

    zip -->|"upload"| webapp["Claude Web App: Settings → Skills"]
    ccdir -->|"restart Claude Code"| ccapp["Claude Code (discovers SKILL.md)"]

    webapp --> webinvoke["Skill triggered by user intent in browser chat"]
    ccapp --> ccinvoke["Skill triggered by user intent in Claude Code session"]
```

Sources: [README.md:11-22](), [CLAUDE.md:560-574]()

### Claude Web App (ZIP)

1. Download a pre-built archive from `zip-packages/` or build one with `package_skill.py`.
2. Navigate to **Settings → Skills** in the Claude browser interface and upload the file.
3. Enable the skill inside the conversation.

ZIP files must be regenerated after any change to the source folder.

### Claude Code (Folder)

1. Copy the skill folder from `skills/<name>/` into the Claude Code Skills directory (**Settings → Skills → Open Skills Folder**).
2. Restart or reload Claude Code — it scans for `SKILL.md` files on startup.

A symlink is also valid; `dual-axis-skill-reviewer` uses this to make the reviewer globally available across projects.

Sources: [skills/dual-axis-skill-reviewer/SKILL.md:99-107](), [README.md:17-22]()

---

## Creating and Packaging Skills

### skill-creator Plugin

New skills are created through the `skill-creator` plugin, installed as a Claude Code plugin at:

```
~/.claude/plugins/marketplaces/anthropic-agent-skills/skill-creator/
```

The plugin guides creation through six steps: **Understanding → Planning → Initializing → Editing → Packaging → Iterating**. It:

1. Asks clarification questions about the skill's purpose and data sources.
2. Creates `skills/<name>/` with the standard directory layout.
3. Generates a `SKILL.md` template with frontmatter pre-populated.
4. Creates stub `references/` and `scripts/` directories.
5. Packages the result into a distributable `.zip` file.

After creating a skill, both `README.md` and `README.ja.md` must be updated manually to list the new skill and its API requirements.

Sources: [CLAUDE.md:56-78]()

### package_skill.py

The packaging script converts a source skill folder into a ZIP archive:

```bash
python3 ~/.claude/plugins/marketplaces/anthropic-agent-skills/skill-creator/scripts/package_skill.py <skill-name>
```

Output is written to `zip-packages/<skill-name>.zip`. Run this script after every modification to the source folder before distributing to web app users.

Sources: [CLAUDE.md:81-89]()

---

## Structural Validation

The `score_skill()` function in [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-750]() performs deterministic structural checks. The auto-axis score (0–100) breaks down as follows:

| Category | Max Points | Primary Checks |
|---|---|---|
| `metadata_use_case` | 20 | Frontmatter valid; `name` matches directory |
| `workflow_coverage` | 25 | Five required `##` sections present |
| `execution_safety_reproducibility` | 25 | Bash examples present; repo-root paths; `--output-dir reports/`; API key setup documented |
| `supporting_artifacts` | 10 | `scripts/*.py` and `references/*.md` files present |
| `test_health` | 20 | `test_*.py` files found; tests pass via `uv run pytest` |

Skills scoring below 90 receive a mandatory list of `improvement_items` in the report. For the full scoring rubric, LLM-axis qualitative review, and the automated improvement loop that uses these scores, see [Dual-Axis Skill Reviewer](#7.1) and [Skill Improvement Loop](#7.2). For how these checks run in CI, see [Development Workflow and CI](#1.3).

Sources: [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:462-750]()

---

# Page: API Integrations

# API Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [skills/canslim-screener/SKILL.md](skills/canslim-screener/SKILL.md)
- [skills/canslim-screener/references/fmp_api_endpoints.md](skills/canslim-screener/references/fmp_api_endpoints.md)
- [skills/canslim-screener/references/interpretation_guide.md](skills/canslim-screener/references/interpretation_guide.md)
- [skills/canslim-screener/references/scoring_system.md](skills/canslim-screener/references/scoring_system.md)
- [skills/canslim-screener/scripts/calculators/institutional_calculator.py](skills/canslim-screener/scripts/calculators/institutional_calculator.py)
- [skills/canslim-screener/scripts/calculators/leadership_calculator.py](skills/canslim-screener/scripts/calculators/leadership_calculator.py)
- [skills/canslim-screener/scripts/finviz_stock_client.py](skills/canslim-screener/scripts/finviz_stock_client.py)
- [skills/canslim-screener/scripts/report_generator.py](skills/canslim-screener/scripts/report_generator.py)
- [skills/canslim-screener/scripts/scorer.py](skills/canslim-screener/scripts/scorer.py)
- [skills/canslim-screener/scripts/screen_canslim.py](skills/canslim-screener/scripts/screen_canslim.py)
- [skills/canslim-screener/tests/__init__.py](skills/canslim-screener/tests/__init__.py)
- [skills/canslim-screener/tests/test_canslim_fixes.py](skills/canslim-screener/tests/test_canslim_fixes.py)
- [zip-packages/dividend-growth-pullback-screener.zip](zip-packages/dividend-growth-pullback-screener.zip)
- [zip-packages/theme-detector.zip](zip-packages/theme-detector.zip)
- [zip-packages/value-dividend-screener.zip](zip-packages/value-dividend-screener.zip)

</details>



This page documents the three external API dependencies used across skills in this repository: **Financial Modeling Prep (FMP)**, **FINVIZ**, and **Alpaca**. It covers authentication conventions, rate-limiting behavior, and the FMP endpoint catalog most commonly referenced by skills. For how individual skills integrate these APIs into their processing pipelines, see the relevant skill pages — for example, [2.2](#2.2) for CANSLIM Screener, [2.3](#2.3) for Dividend Screeners, and [3.5](#3.5) for Economic Calendar Fetcher. For skill structure and deployment, see [1.1](#1.1).

---

## APIs at a Glance

| API | Environment Variable(s) | Cost | Primary Role |
|-----|------------------------|------|--------------|
| Financial Modeling Prep (FMP) | `FMP_API_KEY` | Free: 250 calls/day; paid tiers available | Prices, fundamentals, calendars, 13F data |
| FINVIZ Elite | `FINVIZ_API_KEY` | $39.99/mo or $329.99/yr | Screener pre-filters (RSI, volume) |
| FINVIZ Public | *(none required)* | Free (HTML scraping) | Industry performance, basic institutional data |
| Alpaca | `ALPACA_API_KEY`, `ALPACA_SECRET_KEY`, `ALPACA_PAPER` | Free paper account; commission-free live | Portfolio holdings via MCP Server |

Sources: [README.md:410-462](), [CLAUDE.md:115-210]()

---

## Skill-to-API Dependency Map

**Diagram: External API Usage Across Skills**

```mermaid
flowchart LR
  subgraph screening["Screening Skills"]
    vcp["vcp-screener"]
    canslim["canslim-screener"]
    inst["institutional-flow-tracker"]
    pair["pair-trade-screener"]
    vds["value-dividend-screener"]
    dgp["dividend-growth-pullback-screener"]
    theme["theme-detector"]
  end

  subgraph cals["Calendar and Earnings Skills"]
    ecal["economic-calendar-fetcher"]
    earn["earnings-calendar"]
    eta["earnings-trade-analyzer"]
    pead["pead-screener"]
  end

  subgraph mkt["Market Analysis Skills"]
    macro["macro-regime-detector"]
    ftd["ftd-detector"]
    opts["options-strategy-advisor"]
  end

  pm["portfolio-manager"]

  FMP[("FMP API")]
  FINVIZe[("FINVIZ Elite")]
  FINVIZp[("FINVIZ Public")]
  Alpaca[("Alpaca MCP")]

  vcp & canslim & inst & pair --> FMP
  vds & dgp --> FMP
  ecal & earn & eta & pead --> FMP
  macro & ftd --> FMP
  opts -.->|"optional"| FMP
  theme -.->|"optional"| FMP

  vds & dgp -.->|"optional RSI pre-filter"| FINVIZe
  theme -.->|"optional stock lists"| FINVIZe

  theme --> FINVIZp
  canslim -.->|"institutional fallback"| FINVIZp

  pm --> Alpaca
```

Solid lines = required; dashed lines = optional enhancement.

Sources: [README.md:415-437](), [CLAUDE.md:121-142]()

---

## Per-Skill Requirements

| Skill | FMP | FINVIZ Elite | Alpaca | Notes |
|-------|-----|--------------|--------|-------|
| `economic-calendar-fetcher` | Required | — | — | — |
| `earnings-calendar` | Required | — | — | — |
| `earnings-trade-analyzer` | Required | — | — | Free tier sufficient for 2-day lookback |
| `pead-screener` | Required | — | — | Free tier sufficient for 14-day lookback |
| `vcp-screener` | Required | — | — | Free tier sufficient for top-100 screen |
| `canslim-screener` | Required | — | — | ~7 calls/stock; FINVIZ public scraping used as institutional data fallback |
| `institutional-flow-tracker` | Required | — | — | 13F filings; free tier sufficient |
| `value-dividend-screener` | Required | Optional | — | FINVIZ Elite reduces execution time 70–80% |
| `dividend-growth-pullback-screener` | Required | Optional | — | FINVIZ Elite used for RSI pre-screening |
| `pair-trade-screener` | Required | — | — | Historical prices for cointegration analysis |
| `options-strategy-advisor` | Optional | — | — | FMP used only for live stock price |
| `macro-regime-detector` | Required | — | — | ETF ratio analysis: RSP/SPY, HYG/LQD, IWM/SPY, SPY/TLT |
| `ftd-detector` | Required | — | — | Index price data for FTD detection |
| `theme-detector` | Optional | Optional | — | Core works with FINVIZ public + yfinance (no keys needed) |
| `portfolio-manager` | — | — | Required | Alpaca MCP Server; no direct Python API script |

Sources: [README.md:415-437](), [CLAUDE.md:121-142]()

---

## Financial Modeling Prep (FMP)

FMP is the primary data source for price history, fundamentals, economic calendars, earnings dates, and 13F institutional filings. All requests target `https://financialmodelingprep.com/api/v3` and authenticate via an `apikey` query parameter appended to each URL.

### Subscription Tiers

| Tier | Cost | Calls/Day | Suitable For |
|------|------|-----------|--------------|
| Free | $0 | 250 | Occasional use; most single-skill runs |
| Starter | $29.99/mo | 750 | CANSLIM full 40-stock screen (~283 calls) |
| Professional | $79.99/mo | 2,000 | Multiple concurrent daily screenings |

**Concrete quota example — CANSLIM Phase 3, 40 stocks:**

- 7 FMP calls/stock × 40 = 280 calls: `profile`, `quote`, `income-statement` (quarterly), `income-statement` (annual), `historical-price-full` (90-day), `historical-price-full` (365-day), `institutional-holder`
- 3 market data calls: `^GSPC` quote, `^VIX` quote, `^GSPC` 52-week history
- **Total: ~283 calls — exceeds the free 250-call limit.** Using `--max-candidates 35` reduces this to ~248 calls.

Sources: [README.md:178-188](), [skills/canslim-screener/SKILL.md:155-163]()

### API Key Setup

```bash
# Preferred: environment variable
export FMP_API_KEY=your_key_here

# Alternative: CLI argument (evaluated at script runtime)
python3 economic-calendar-fetcher/scripts/get_economic_calendar.py \
  --from 2025-11-01 --to 2025-11-30 \
  --api-key YOUR_KEY
```

Sources: [CLAUDE.md:145-155](), [CLAUDE.md:217-224]()

### FMPClient Wrapper

The CANSLIM screener defines `FMPClient` in [skills/canslim-screener/scripts/fmp_client.py]() — a centralized API client that other skills pattern-match when building their own FMP integrations.

| Method | Endpoint Called | Components / Skills Using It |
|--------|----------------|------------------------------|
| `get_profile(symbol)` | `/profile/{symbol}` | CANSLIM (company info), Institutional Flow Tracker |
| `get_quote(symbol)` | `/quote/{symbol}` | CANSLIM (N, M), VCP, FTD Detector, Options Advisor |
| `get_income_statement(symbol, period, limit)` | `/income-statement/{symbol}?period=...&limit=...` | CANSLIM (C, A), Dividend Screeners |
| `get_historical_prices(symbol, days)` | `/historical-price-full/{symbol}?timeseries=N` | CANSLIM (S, L), VCP, Macro Regime, Pair Trade |
| `get_institutional_holders(symbol)` | `/institutional-holder/{symbol}` | CANSLIM (I), Institutional Flow Tracker |

**Diagram: FMPClient and FinvizStockClient in the canslim-screener Pipeline**

```mermaid
flowchart TD
  main["screen_canslim.py::main()"]
  analyze["analyze_stock(symbol, client, market_data)"]
  FMPClient["fmp_client.FMPClient"]
  inst_calc["institutional_calculator.calculate_institutional_sponsorship()"]
  FinvizClient["finviz_stock_client.FinvizStockClient"]
  scorer["scorer.calculate_composite_score_phase3()"]
  report["report_generator.generate_markdown_report()"]

  main --> analyze
  analyze -->|"get_profile, get_quote, get_income_statement, get_historical_prices, get_institutional_holders"| FMPClient
  analyze --> inst_calc
  inst_calc -->|"ownership_pct is None and use_finviz_fallback=True"| FinvizClient
  analyze --> scorer
  scorer --> main
  main --> report
```

Sources: [skills/canslim-screener/scripts/screen_canslim.py:33-38](), [skills/canslim-screener/scripts/screen_canslim.py:124-263](), [skills/canslim-screener/SKILL.md:355-378](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:152-170]()

### Common FMP Endpoints

The following endpoints appear across the largest number of skills:

| Endpoint | Description | Key Consumers |
|----------|-------------|---------------|
| `/quote/{symbol}` | Real-time price, 52-week high/low, volume | VCP, CANSLIM, FTD Detector, Options Advisor |
| `/historical-price-full/{symbol}?timeseries=N` | Daily OHLCV history | VCP, CANSLIM, Pair Trade, Macro Regime |
| `/income-statement/{symbol}?period=quarter&limit=N` | Quarterly EPS and revenue | CANSLIM (C component), Dividend Screeners |
| `/income-statement/{symbol}?period=annual&limit=N` | Annual EPS and revenue | CANSLIM (A component) |
| `/profile/{symbol}` | Sector, market cap, shares outstanding | CANSLIM, Institutional Flow Tracker |
| `/institutional-holder/{symbol}` | 13F holder list with share counts | CANSLIM (I component), Institutional Flow Tracker |
| `/economic_calendar?from=DATE&to=DATE` | Economic events with High/Medium/Low impact ratings | Economic Calendar Fetcher |
| `/historical-price-full/{ETF}?timeseries=N` | ETF price history for ratio analysis | Macro Regime Detector (RSP, SPY, IWM, HYG, LQD, TLT, XLE, XLU) |

Index symbols such as `^GSPC` and `^VIX` are also valid `symbol` values and are used by `canslim-screener` for the M (Market Direction) component.

Sources: [skills/canslim-screener/references/fmp_api_endpoints.md:1-36](), [skills/canslim-screener/scripts/screen_canslim.py:124-213](), [CLAUDE.md:217-232]()

### Rate Limiting

| Behavior | Value | Details |
|----------|-------|---------|
| Inter-request delay | 0.3 s | Enforced inside `FMPClient` between all calls |
| 429 retry wait | 60 s | Automatic; re-sends the same request once |
| Daily quota reset | Midnight UTC | Free tier: 250 calls |
| Non-retryable errors | Return `None` | Logged to stderr; calling code handles `None` gracefully |

Scripts should validate API key presence and date ranges before issuing any requests, and return exit code 1 on unrecoverable errors.

Sources: [skills/canslim-screener/SKILL.md:355-360](), [skills/canslim-screener/SKILL.md:455-470](), [CLAUDE.md:543-550]()

---

## FINVIZ

FINVIZ data enters the codebase through two distinct paths: **FINVIZ Elite** (paid subscription, API key required) and **FINVIZ Public** (free HTML scraping via `beautifulsoup4`).

### FINVIZ Elite

Used by `value-dividend-screener`, `dividend-growth-pullback-screener`, and `theme-detector` as an optional pre-filter. It narrows the candidate pool before FMP detailed analysis, reducing execution time by 70–80% for the dividend screeners.

```bash
# Environment variable
export FINVIZ_API_KEY=your_key_here

# CLI argument — note the explicit --use-finviz flag to activate FINVIZ mode
python3 value-dividend-screener/scripts/screen_dividend_stocks.py \
  --use-finviz \
  --finviz-api-key YOUR_KEY
```

Without `--use-finviz`, these skills fall back to FMP-only screening — slower but no FINVIZ subscription required.

Sources: [README.md:447-450](), [CLAUDE.md:157-163](), [CLAUDE.md:237-244]()

### FINVIZ Public Scraping (`FinvizStockClient`)

`canslim-screener` ships `FinvizStockClient` in [skills/canslim-screener/scripts/finviz_stock_client.py]() for fetching institutional ownership when FMP cannot compute an ownership percentage from `sharesOutstanding`. No API key is required; `beautifulsoup4` and `lxml` parse the Finviz stock page HTML.

| Method | Returns | Use Case |
|--------|---------|----------|
| `get_institutional_ownership(symbol)` | `{"inst_own_pct": float}` | Ownership percentage when FMP `sharesOutstanding` is absent |
| `get_stock_data(symbol)` | Dict of stock statistics | General supplemental stock data |

The fallback is triggered inside `calculate_institutional_sponsorship()` [skills/canslim-screener/scripts/calculators/institutional_calculator.py:152-170]():

```python
if ownership_pct is None and use_finviz_fallback and FINVIZ_AVAILABLE and symbol:
    finviz_client = FinvizStockClient(rate_limit_seconds=1.0)
    finviz_data = finviz_client.get_institutional_ownership(symbol)
```

Improving the I component score from roughly 35/100 (FMP holder count only) to 60–100/100 (with ownership percentage).

**Rate limiting:** 2.0 s default between requests (`rate_limit_seconds` parameter). Going below ~1.0 s risks HTTP 403 from bot detection.

Sources: [skills/canslim-screener/scripts/finviz_stock_client.py:1-30](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:30-44](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:152-170](), [skills/canslim-screener/SKILL.md:368-378]()

---

## Alpaca

Alpaca provides brokerage account connectivity used exclusively by `portfolio-manager`. Unlike FMP and FINVIZ, Alpaca is not accessed through a standalone Python helper script. Instead, it is accessed through the **Alpaca MCP Server**, which Claude Code treats as a set of tool calls during a conversation.

### Environment Variables

```bash
export ALPACA_API_KEY="your_api_key_id"
export ALPACA_SECRET_KEY="your_secret_key"
export ALPACA_PAPER="true"    # "false" for live trading
```

When `ALPACA_PAPER="true"`, requests route to the paper trading endpoint. Paper accounts are free and recommended for testing.

### MCP Server Integration

The Alpaca MCP Server is configured separately in Claude Code's settings. `portfolio-manager` does not ship a direct API script — all data retrieval (holdings, positions, account balance) happens via MCP tool calls that Claude invokes during a conversation. Setup instructions are documented in `portfolio-manager/references/alpaca-mcp-setup.md`.

Sources: [README.md:454-461](), [CLAUDE.md:165-175](), [CLAUDE.md:337-344]()

---

## API Key Resolution Pattern

All API-consuming scripts in this repository share a standard two-step key resolution and retry flow, regardless of which external API is being called.

**Diagram: Key Resolution and HTTP Retry Flow**

```mermaid
flowchart TD
  start["Script starts"]
  checkenv{"env var set?"}
  checkcli{"CLI arg provided?"}
  useenv["Use env var value"]
  usecli["Use CLI arg value"]
  error["Print error to stderr / exit code 1"]
  request["Make API request"]
  process["Process JSON response"]
  wait["Wait 60 s (rate limit backoff)"]
  log["Log error to stderr / return None"]

  start --> checkenv
  checkenv -->|"yes"| useenv
  checkenv -->|"no"| checkcli
  checkcli -->|"yes"| usecli
  checkcli -->|"no"| error
  useenv --> request
  usecli --> request
  request -->|"HTTP 200"| process
  request -->|"HTTP 429"| wait
  wait --> request
  request -->|"Other 4xx or 5xx"| log
```

The specific variable names differ by API:

| API | Env Var | CLI Argument |
|-----|---------|-------------|
| FMP | `FMP_API_KEY` | `--api-key` |
| FINVIZ Elite | `FINVIZ_API_KEY` | `--finviz-api-key` |
| Alpaca | `ALPACA_API_KEY`, `ALPACA_SECRET_KEY` | *(MCP only — no direct CLI script)* |

Sources: [CLAUDE.md:145-165](), [CLAUDE.md:203-210](), [CLAUDE.md:543-550]()

---

# Page: Development Workflow and CI

# Development Workflow and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [launchd/com.trade-analysis.skill-improvement.plist](launchd/com.trade-analysis.skill-improvement.plist)
- [pyproject.toml](pyproject.toml)
- [scripts/run_skill_improvement.sh](scripts/run_skill_improvement.sh)
- [scripts/run_skill_improvement_loop.py](scripts/run_skill_improvement_loop.py)
- [scripts/tests/test_skill_improvement_loop.py](scripts/tests/test_skill_improvement_loop.py)
- [skills/backtest-expert/SKILL.md](skills/backtest-expert/SKILL.md)
- [skills/backtest-expert/references/methodology.md](skills/backtest-expert/references/methodology.md)
- [skills/backtest-expert/scripts/evaluate_backtest.py](skills/backtest-expert/scripts/evaluate_backtest.py)
- [skills/backtest-expert/scripts/tests/conftest.py](skills/backtest-expert/scripts/tests/conftest.py)
- [skills/backtest-expert/scripts/tests/test_evaluate_backtest.py](skills/backtest-expert/scripts/tests/test_evaluate_backtest.py)
- [skills/dual-axis-skill-reviewer/SKILL.md](skills/dual-axis-skill-reviewer/SKILL.md)
- [skills/dual-axis-skill-reviewer/references/llm_review_schema.md](skills/dual-axis-skill-reviewer/references/llm_review_schema.md)
- [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](skills/dual-axis-skill-reviewer/references/scoring_rubric.md)
- [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/__init__.py](skills/dual-axis-skill-reviewer/scripts/tests/__init__.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](skills/dual-axis-skill-reviewer/scripts/tests/conftest.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py)
- [skills/theme-detector/scripts/representative_stock_selector.py](skills/theme-detector/scripts/representative_stock_selector.py)
- [skills/theme-detector/scripts/tests/README.md](skills/theme-detector/scripts/tests/README.md)
- [skills/theme-detector/scripts/tests/test_representative_stock_selector.py](skills/theme-detector/scripts/tests/test_representative_stock_selector.py)
- [zip-packages/theme-detector.zip](zip-packages/theme-detector.zip)

</details>



This page describes the complete development lifecycle for creating, testing, and maintaining skills in the `claude-trading-skills` repository. It covers the GitHub Actions CI pipeline, the project configuration in `pyproject.toml`, per-skill pytest isolation, security scanning, and the automated skill review and improvement loop.

For information about what a skill is structurally (SKILL.md, scripts/, references/ layout), see [1.1](). For information about the Dual-Axis Skill Reviewer scoring system in depth, see [7.1](). For the Skill Improvement Loop orchestrator in depth, see [7.2]().

---

## Project Configuration

All tooling is declared in [pyproject.toml]().

| Section | Key settings |
|---|---|
| `[project]` | `requires-python = ">=3.9"`, runtime dep: `pyyaml>=6.0` |
| `[project.optional-dependencies] dev` | `pytest`, `pytest-cov`, `ruff==0.9.6`, `bandit[toml]`, `detect-secrets`, `codespell`, `pre-commit` |
| `[tool.ruff]` | `line-length = 100`, `target-version = "py39"`, rules: `E F I W UP B` |
| `[tool.pytest.ini_options]` | `testpaths` lists each skill directory individually |
| `[tool.bandit]` | `targets = ["skills"]`, `exclude = "*/tests/*"` |
| `[tool.codespell]` | Skips `.venv`, `.json`, `.csv`, `.baseline`, `zip-packages`; ignores ticker-like words (`trough`, `ore`, etc.) |
| `[tool.coverage.report]` | `fail_under = 40` |

Install the dev toolchain:

```bash
pip install -e ".[dev]"
```

Sources: [pyproject.toml]()

---

## GitHub Actions CI Pipeline

The CI workflow is defined in [.github/workflows/ci.yml](). It triggers on `pull_request` and `push` to `main`, with `cancel-in-progress` concurrency to discard stale runs.

**CI Job Overview**

```mermaid
flowchart TD
    PR["Pull Request / Push to main"]
    PR --> J1["Job: lint"]
    PR --> J2["Job: test"]
    PR --> J3["Job: security"]

    J1 --> L1["ruff check skills/ scripts/"]
    J1 --> L2["ruff format --check skills/ scripts/"]
    J1 --> L3["codespell --toml pyproject.toml skills/ scripts/"]

    J2 --> T1["pip install -e .[dev]"]
    T1 --> T2["Per-skill pytest (isolated)"]
    T2 --> T3["python -m coverage report"]

    J3 --> S1["bandit -c pyproject.toml -r skills/ --exclude */tests/*"]
    J3 --> S2["detect-secrets scan vs .secrets.baseline"]
```

Sources: [.github/workflows/ci.yml]()

### Lint Job

Runs on `ubuntu-latest`. Installs `ruff==0.9.6` and `codespell` (versions pinned to match `.pre-commit-config.yaml`).

- `ruff check skills/ scripts/` — style and import linting
- `ruff format --check skills/ scripts/` — formatting check (does not apply fixes)
- `codespell --toml pyproject.toml skills/ scripts/` — spell check using `[tool.codespell]` config

Sources: [.github/workflows/ci.yml:17-32]()

### Test Job

Runs on `ubuntu-latest` with Python 3.9. The key design constraint is **per-skill isolation**: each skill has its own `scorer.py`, `calculators/`, and `helpers.py`. Combining all test paths into a single `pytest` invocation causes Python's import system to resolve the wrong module.

**Why per-skill isolation is required**

```mermaid
flowchart LR
    A["pytest skills/"]
    A --> B["Python imports scorer"]
    B --> C["vcp-screener/scripts/scorer.py OR"]
    B --> D["canslim-screener/scripts/scorer.py"]
    C & D --> E["Collision: wrong scorer loaded"]

    F["pytest skills/vcp-screener/scripts/tests/"]
    F --> G["Python imports scorer"]
    G --> H["vcp-screener/scripts/scorer.py only"]
    H --> I["Correct module loaded"]
```

Each test step in CI targets one skill's test directory with coverage appended (using `--cov-append`). The full sequence in CI order:

| Step name | Test path |
|---|---|
| `backtest-expert` | `skills/backtest-expert/scripts/tests/` |
| `dual-axis-skill-reviewer` | `skills/dual-axis-skill-reviewer/scripts/tests/` |
| `ftd-detector` | `skills/ftd-detector/scripts/tests/` |
| `institutional-flow-tracker` | `skills/institutional-flow-tracker/scripts/tests/` |
| `macro-regime-detector` | `skills/macro-regime-detector/scripts/tests/` |
| `market-breadth-analyzer` | `skills/market-breadth-analyzer/scripts/tests/` |
| `market-top-detector` | `skills/market-top-detector/scripts/tests/` |
| `stanley-druckenmiller-investment` | `skills/stanley-druckenmiller-investment/scripts/tests/` |
| `uptrend-analyzer` | `skills/uptrend-analyzer/scripts/tests/` |
| `vcp-screener` | `skills/vcp-screener/scripts/tests/` |
| `repo-level scripts` | `scripts/tests/` |
| `theme-detector` | `skills/theme-detector/scripts/tests/` (`continue-on-error: true`) |

The `theme-detector` step is marked `continue-on-error: true` due to 27 pre-existing failures. `canslim-screener` is not currently in CI because it requires `beautifulsoup4` which is not in the dev extras.

After all test steps, a `Coverage summary` step runs `python -m coverage report`. On test failure, the `htmlcov/` directory is uploaded as an artifact with 7-day retention.

Sources: [.github/workflows/ci.yml:34-149](), [pyproject.toml:47-68]()

### Security Job

Runs two tools:

**Bandit (SAST)** — static analysis for common Python security issues. Config in `[tool.bandit]` in `pyproject.toml`. Key skips:

| Bandit rule | Reason skipped |
|---|---|
| `B101` | `assert` is normal in non-production code |
| `B310` | `urllib.urlopen` is used for FMP API with validated URLs |
| `B311` | `random` is used for skill selection, not cryptography |
| `B404` / `B603` | `subprocess` is intentionally used without `shell=True` |

**detect-secrets** — compares a fresh scan against the committed `.secrets.baseline` file. Only detects *new* secrets not already in the baseline. The comparison script extracts `(path, hashed_secret, line_number)` tuples and exits 1 if any new tuple appears.

Sources: [.github/workflows/ci.yml:152-185](), [pyproject.toml:70-80]()

---

## Skill Test Structure

Tests follow a consistent pattern across skills. Each skill has a `conftest.py` that loads the module under test using `importlib.util.spec_from_file_location`, bypassing Python's package import system so the test can import the standalone script without a package `__init__.py`.

Example pattern from `skills/backtest-expert/scripts/tests/conftest.py`:

```python
spec = importlib.util.spec_from_file_location("evaluate_backtest", script_path)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
```

The same pattern is used in `skills/dual-axis-skill-reviewer/scripts/tests/conftest.py` for `run_dual_axis_review.py`, and in `scripts/tests/test_skill_improvement_loop.py` for `run_skill_improvement_loop.py`.

The reviewer's `discover_test_dirs` function in `run_dual_axis_review.py` looks for tests in two locations: `skills/<name>/scripts/tests/` and `skills/<name>/tests/`.

Sources: [skills/backtest-expert/scripts/tests/conftest.py](), [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:187-194]()

---

## Creating a New Skill

From `CLAUDE.md`, the recommended workflow uses the skill-creator plugin inside Claude Code:

1. **Understanding** — Claude asks clarification questions about purpose and triggers
2. **Planning** — Determines required scripts, references, and assets
3. **Initializing** — Creates `<skill-name>/` directory with `SKILL.md`, `scripts/`, `references/`
4. **Editing** — Generates the SKILL.md template with correct YAML frontmatter
5. **Packaging** — Runs `package_skill.py` to produce the `.zip` for the web app
6. **Iterating** — Refines based on test invocations

After a skill is committed, both `README.md` and `README.ja.md` must be updated with a description and any API requirements.

The packaging command:
```bash
python3 ~/.claude/plugins/marketplaces/anthropic-agent-skills/skill-creator/scripts/package_skill.py <skill-name>
```

Output goes to `zip-packages/<skill-name>.zip`.

Sources: [CLAUDE.md:59-89]()

---

## TDD Workflow

`CLAUDE.md` mandates a TDD-first approach for code changes:

1. Write or update tests first (expected to fail initially)
2. Implement the minimal code change to pass tests
3. Refactor with tests green
4. Run the relevant per-skill test suite before finishing

If no test exists for changed behavior, add one when practical.

Sources: [CLAUDE.md:104-114]()

---

## Automated Skill Review and Improvement Loop

The improvement loop runs daily at 05:00 local time on macOS and is orchestrated by `scripts/run_skill_improvement_loop.py`. It picks one skill per run, scores it, applies improvements if the score is below 90, and opens a GitHub PR.

**Improvement Loop Flow**

```mermaid
flowchart TD
    PLIST["launchd plist (05:00 daily)"]
    SHELL["run_skill_improvement.sh"]
    ORCHESTRATOR["run_skill_improvement_loop.py"]
    
    PLIST --> SHELL --> ORCHESTRATOR

    ORCHESTRATOR --> A["acquire_lock(project_root)"]
    A -->|"locked"| EXIT1["exit"]
    A -->|"acquired"| B["git_safe_check(project_root)"]
    B -->|"dirty/not-main"| EXIT2["exit"]
    B -->|"clean"| C["load_state(project_root)"]
    C --> D["discover_skills(project_root)"]
    D --> E["pick_next_skill(skills, state)"]
    E --> F["run_auto_score(skill_name)"]
    F --> G{"score < SCORE_THRESHOLD (90)?"}
    G -->|"No"| H["write_daily_summary"]
    G -->|"Yes"| I["run_llm_review (optional)"]
    I --> J["apply_improvement(skill_name, report)"]
    J --> K["Quality gate: re-score with tests"]
    K -->|"re_score <= pre_score"| L["_rollback(project_root)"]
    K -->|"improved"| M["ruff fix + pre-commit"]
    M --> N["git commit + push + gh pr create"]
    N & L & H --> O["save_state + release_lock"]
```

Sources: [scripts/run_skill_improvement_loop.py:1-50](), [scripts/run_skill_improvement.sh](), [launchd/com.trade-analysis.skill-improvement.plist]()

### Key Constants and Files

| Constant / File | Value | Purpose |
|---|---|---|
| `SCORE_THRESHOLD` | `90` | Minimum score; below this triggers improvement |
| `HISTORY_LIMIT` | `60` | Max entries retained in state history |
| `CLAUDE_TIMEOUT` | `300` | Seconds before killing a `claude -p` subprocess |
| `CLAUDE_RETRIES` | `2` | Number of retry attempts for LLM calls |
| `CLAUDE_BUDGET_REVIEW` | `$0.50` | Max spend per LLM review call |
| `CLAUDE_BUDGET_IMPROVE` | `$2.00` | Max spend per improvement call |
| `IMPROVEMENT_TIMEOUT` | `600` | Seconds before killing an improvement subprocess |
| `STATE_FILE` | `logs/.skill_improvement_state.json` | Round-robin index + 60-entry history |
| `LOCK_FILE` | `logs/.skill_improvement.lock` | PID-based lock to prevent concurrent runs |
| `SUMMARY_DIR` | `reports/skill-improvement-log/` | Daily `YYYY-MM-DD_summary.md` files |
| `REVIEWER_SCRIPT` | `skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py` | Scoring engine |
| `SELF_SKILL_NAME` | `dual-axis-skill-reviewer` | Excluded from round-robin selection |

Sources: [scripts/run_skill_improvement_loop.py:23-37]()

### Function Responsibilities

**Code entity map for the orchestrator**

```mermaid
flowchart LR
    subgraph "scripts/run_skill_improvement_loop.py"
        AL["acquire_lock()"]
        RL["release_lock()"]
        GSC["git_safe_check()"]
        LS["load_state()"]
        SS["save_state()"]
        DS["discover_skills()"]
        PNS["pick_next_skill()"]
        RAS["run_auto_score()"]
        RLR["run_llm_review()"]
        EJC["_extract_json_from_claude()"]
        AI["apply_improvement()"]
        RB["_rollback()"]
        GSF["_get_staged_files()"]
        WDS["write_daily_summary()"]
    end

    subgraph "skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py"
        SS2["score_skill()"]
        RT["run_tests()"]
        DTD["discover_test_dirs()"]
        BLP["build_llm_prompt()"]
        LLR["load_llm_review()"]
        CR["combine_reviews()"]
    end

    RAS -->|"subprocess"| SS2
    RLR -->|"subprocess claude -p"| EJC
    AI -->|"subprocess claude -p --allowedTools Read,Edit,Write,Glob,Grep"| RB
    AI -->|"quality gate"| RAS
    DS -->|"skills/*/SKILL.md glob"| PNS
```

Sources: [scripts/run_skill_improvement_loop.py:42-648](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:197-440]()

### PID-Based Lock

`acquire_lock` writes the current PID to `logs/.skill_improvement.lock`. If the file exists, it reads the stored PID and calls `os.kill(old_pid, 0)` to test liveness. A stale lock (process not found) is removed automatically. This prevents concurrent launchd runs from overlapping.

Sources: [scripts/run_skill_improvement_loop.py:42-58]()

### Git Safety Checks

`git_safe_check` enforces three invariants before any file modification:

1. `git status --porcelain` must be empty (no uncommitted changes)
2. `git rev-parse --abbrev-ref HEAD` must return `main`
3. `git pull --ff-only` must succeed

If any check fails, the loop exits without modifying anything.

Sources: [scripts/run_skill_improvement_loop.py:69-111]()

### Round-Robin Selection

`discover_skills` scans `skills/*/SKILL.md` and returns sorted skill names excluding `dual-axis-skill-reviewer`. `pick_next_skill` increments `last_skill_index` modulo the list length and writes it back to `STATE_FILE`. This ensures every skill is reviewed before any skill is reviewed twice.

Sources: [scripts/run_skill_improvement_loop.py:137-154]()

### Auto-Scoring via run_dual_axis_review.py

`run_auto_score` invokes the reviewer script as a subprocess, preferring `uv run --extra dev python` when `uv` is available, falling back to `sys.executable`. It reads the most recent `reports/skill_review_<skill>_*.json` as output. The improvement trigger uses `auto_review.score` (deterministic) rather than `final_review.score` (LLM-blended) to avoid reproducibility issues.

Sources: [scripts/run_skill_improvement_loop.py:160-216]()

### LLM Review Integration

`run_llm_review` calls `claude -p --output-format json --json-schema <schema>` with the generated prompt text on stdin. The JSON schema enforces `{score, summary, findings[]}` shape. Up to `CLAUDE_RETRIES + 1` attempts are made. `_extract_json_from_claude` parses the response by first unwrapping the `claude --output-format json` envelope, then using `json.JSONDecoder.raw_decode` to find the first valid JSON object containing a `score` field.

Sources: [scripts/run_skill_improvement_loop.py:219-336]()

### Improvement and Quality Gate

`apply_improvement`:

1. Checks `gh pr list` for an existing open PR on the branch name — skips if one exists
2. Creates branch `skill-improvement/YYYY-MM-DD-<skill-name>`
3. Calls `claude -p --allowedTools Read,Edit,Write,Glob,Grep` with a prompt listing the top 10 improvement items
4. **Quality gate**: re-runs `run_auto_score` with `skip_tests=False`; if `re_score <= pre_score`, calls `_rollback`
5. Runs `ruff check --fix` and `ruff format` on the skill directory
6. Stages files, runs `pre-commit run --files` (two passes to verify auto-fixes resolved all issues)
7. Commits with message `Improve <skill> skill (score N -> M)`
8. Pushes and calls `gh pr create`

If any step fails, `_rollback` resets the skill directory and deletes the branch before returning to `main`.

Sources: [scripts/run_skill_improvement_loop.py:362-599]()

### launchd Scheduling

The loop is scheduled via `launchd/com.trade-analysis.skill-improvement.plist`. Key settings:

| Key | Value |
|---|---|
| `Label` | `com.trade-analysis.skill-improvement` |
| `ProgramArguments` | `/bin/bash scripts/run_skill_improvement.sh` |
| `StartCalendarInterval Hour` | `5` (05:00 local time) |
| `RunAtLoad` | `false` |
| `StandardOutPath` | `logs/launchd_skill_improvement.log` |

Install and manage:

```bash
cp launchd/com.trade-analysis.skill-improvement.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.trade-analysis.skill-improvement.plist
launchctl list | grep skill-improvement
```

Sources: [launchd/com.trade-analysis.skill-improvement.plist](), [scripts/run_skill_improvement.sh]()

---

## Manual Execution Reference

```bash
# Dry-run: score next skill without applying improvements or creating PRs
python3 scripts/run_skill_improvement_loop.py --dry-run

# Dry-run all skills
python3 scripts/run_skill_improvement_loop.py --dry-run --all

# Full run
python3 scripts/run_skill_improvement_loop.py

# Score a specific skill directly
uv run skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py \
  --project-root . --skill vcp-screener --output-dir reports/

# Score all skills
uv run skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py \
  --project-root . --all --output-dir reports/
```

Sources: [CLAUDE.md:346-388](), [scripts/run_skill_improvement_loop.py]()

---

# Page: Stock Screening Skills

# Stock Screening Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/canslim-screener/SKILL.md](skills/canslim-screener/SKILL.md)
- [skills/canslim-screener/references/fmp_api_endpoints.md](skills/canslim-screener/references/fmp_api_endpoints.md)
- [skills/canslim-screener/references/interpretation_guide.md](skills/canslim-screener/references/interpretation_guide.md)
- [skills/canslim-screener/references/scoring_system.md](skills/canslim-screener/references/scoring_system.md)
- [skills/canslim-screener/scripts/calculators/institutional_calculator.py](skills/canslim-screener/scripts/calculators/institutional_calculator.py)
- [skills/canslim-screener/scripts/calculators/leadership_calculator.py](skills/canslim-screener/scripts/calculators/leadership_calculator.py)
- [skills/canslim-screener/scripts/finviz_stock_client.py](skills/canslim-screener/scripts/finviz_stock_client.py)
- [skills/canslim-screener/scripts/report_generator.py](skills/canslim-screener/scripts/report_generator.py)
- [skills/canslim-screener/scripts/scorer.py](skills/canslim-screener/scripts/scorer.py)
- [skills/canslim-screener/scripts/screen_canslim.py](skills/canslim-screener/scripts/screen_canslim.py)
- [skills/canslim-screener/tests/__init__.py](skills/canslim-screener/tests/__init__.py)
- [skills/canslim-screener/tests/test_canslim_fixes.py](skills/canslim-screener/tests/test_canslim_fixes.py)
- [skills/earnings-trade-analyzer/SKILL.md](skills/earnings-trade-analyzer/SKILL.md)
- [skills/earnings-trade-analyzer/references/scoring_methodology.md](skills/earnings-trade-analyzer/references/scoring_methodology.md)
- [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py](skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py)
- [skills/earnings-trade-analyzer/scripts/calculators/__init__.py](skills/earnings-trade-analyzer/scripts/calculators/__init__.py)
- [skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py)
- [skills/theme-detector/scripts/calculators/industry_ranker.py](skills/theme-detector/scripts/calculators/industry_ranker.py)
- [skills/theme-detector/scripts/calculators/lifecycle_calculator.py](skills/theme-detector/scripts/calculators/lifecycle_calculator.py)
- [skills/theme-detector/scripts/etf_scanner.py](skills/theme-detector/scripts/etf_scanner.py)
- [skills/theme-detector/scripts/finviz_performance_client.py](skills/theme-detector/scripts/finviz_performance_client.py)
- [skills/theme-detector/scripts/scorer.py](skills/theme-detector/scripts/scorer.py)
- [skills/theme-detector/scripts/tests/test_etf_scanner.py](skills/theme-detector/scripts/tests/test_etf_scanner.py)
- [skills/theme-detector/scripts/theme_detector.py](skills/theme-detector/scripts/theme_detector.py)
- [skills/theme-detector/tests/__init__.py](skills/theme-detector/tests/__init__.py)
- [skills/vcp-screener/SKILL.md](skills/vcp-screener/SKILL.md)
- [skills/vcp-screener/scripts/calculators/relative_strength_calculator.py](skills/vcp-screener/scripts/calculators/relative_strength_calculator.py)
- [skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py](skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py)
- [skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py](skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py)
- [skills/vcp-screener/scripts/screen_vcp.py](skills/vcp-screener/scripts/screen_vcp.py)
- [skills/vcp-screener/scripts/tests/test_vcp_screener.py](skills/vcp-screener/scripts/tests/test_vcp_screener.py)
- [zip-packages/dividend-growth-pullback-screener.zip](zip-packages/dividend-growth-pullback-screener.zip)
- [zip-packages/value-dividend-screener.zip](zip-packages/value-dividend-screener.zip)

</details>



This page introduces the five stock screening skills in the `claude-trading-skills` repository and compares them at a high level. It covers their investment philosophy, data sources, screening pipeline structure, and output formats — enough to select the right skill for a given task. For implementation details of each individual skill, see the dedicated sub-pages: [VCP Screener](#2.1), [CANSLIM Screener](#2.2), [Dividend Screeners](#2.3), [Theme Detector](#2.4), and [Earnings Trade Analyzer](#2.5). For market-wide analysis skills (breadth, regime, bubble detection), see [Market Analysis Skills](#3).

---

## Skills at a Glance

| Skill | Entry Point | Style | Primary Signal | Universe |
|---|---|---|---|---|
| VCP Screener | `screen_vcp.py` | Technical momentum | Volatility contraction near pivot | S&P 500 or custom |
| CANSLIM Screener | `screen_canslim.py` | Fundamental + technical | Earnings growth + RS rank | Top 40 S&P 500 by market cap |
| Value Dividend Screener | `screen_dividend_stocks.py` | Income / value | Yield, payout ratio, FCF | Custom |
| Dividend Growth Pullback | `screen_dividend_growth_rsi.py` | Income + technical | Dividend growth + RSI oversold | Custom |
| Theme Detector | `theme_detector.py` | Macro / thematic | Industry momentum + ETF volume | FINVIZ industry universe |
| Earnings Trade Analyzer | `analyze_earnings_trades.py` | Event-driven | Post-earnings momentum | Custom |

Sources: [skills/vcp-screener/SKILL.md:1-8](), [skills/canslim-screener/SKILL.md:1-15](), [skills/theme-detector/scripts/theme_detector.py:1-15]()

---

## Data Source Dependencies

Each skill draws from a different combination of external APIs. Understanding these dependencies determines which API keys are required before invoking a skill.

**Skills and their data sources:**

| Skill | FMP API | FINVIZ Elite | yfinance | Web Scraping |
|---|---|---|---|---|
| VCP Screener | ✓ Required | — | — | — |
| CANSLIM Screener | ✓ Required | — | — | ✓ Finviz (I component fallback) |
| Value Dividend Screener | ✓ Required | — | — | — |
| Dividend Growth Pullback | ✓ Required | — | — | — |
| Theme Detector | Optional | Optional | ✓ Fallback | — |
| Earnings Trade Analyzer | ✓ Required | — | — | — |

The Theme Detector is the only skill that can operate without any paid API key (using `finvizfinance` public data + yfinance). All other skills require a valid `FMP_API_KEY` environment variable. See [API Integrations](#1.2) for rate limits and key management.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:409-414](), [skills/canslim-screener/SKILL.md:63-65](), [skills/theme-detector/scripts/theme_detector.py:437-446]()

---

## Skills Overview Diagram

**Mapping of skill names to script files, APIs, and output artifacts:**

```mermaid
flowchart LR
    subgraph "screening_skills"
        VCP["vcp-screener\nscreen_vcp.py"]
        CANSLIM["canslim-screener\nscreen_canslim.py"]
        DIVV["value-dividend-screener\nscreen_dividend_stocks.py"]
        DIVG["dividend-growth-pullback\nscreen_dividend_growth_rsi.py"]
        THEME["theme-detector\ntheme_detector.py"]
        EARN["earnings-trade-analyzer\nanalyze_earnings_trades.py"]
    end

    subgraph "external_apis"
        FMP["FMP API\nFMP_API_KEY"]
        FINVIZ_E["FINVIZ Elite\nFINVIZ_API_KEY"]
        YF["yfinance\nno key"]
        FVZ["finviz.com\nweb scrape"]
    end

    subgraph "outputs"
        JSON["screener_TIMESTAMP.json"]
        MD["screener_TIMESTAMP.md"]
    end

    FMP --> VCP & CANSLIM & DIVV & DIVG & EARN
    FMP --> THEME
    FINVIZ_E --> THEME
    YF --> THEME
    FVZ --> CANSLIM

    VCP & CANSLIM & DIVV & DIVG & THEME & EARN --> JSON & MD
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:617-653](), [skills/canslim-screener/scripts/screen_canslim.py:1-15](), [skills/theme-detector/scripts/theme_detector.py:418-430]()

---

## VCP Screener

The VCP Screener ([VCP Screener](#2.1)) identifies stocks forming Mark Minervini's Volatility Contraction Pattern — a Stage 2 uptrend base with successively tighter price swings approaching a breakout pivot.

### Three-Phase Pipeline

The main orchestrator in `screen_vcp.py` runs stocks through three sequentially narrowing phases. Each phase eliminates candidates before more expensive computations are applied.

**VCP Screener pipeline and code entities:**

```mermaid
flowchart TD
    UNIV["S&P 500 constituents\nor --universe custom list"]

    subgraph "phase1 [Phase 1: Pre-Filter]"
        direction LR
        BQ["FMPClient.get_batch_quotes()"]
        PF["pre_filter_stock()\nprice > 10, avg_vol > 200k\n20% above 52w low\nWithin 30% of 52w high"]
    end

    subgraph "phase2 [Phase 2: Trend Template]"
        direction LR
        SPY["FMPClient.get_historical_prices('SPY', 260)"]
        RS0["calculate_relative_strength()"]
        TT["calculate_trend_template()\nraw_score >= trend_min_score (85)"]
        STALE["is_stale_price()\nfilter acquired/pinned stocks"]
    end

    subgraph "phase3 [Phase 3: VCP Detection and Scoring]"
        direction TB
        RS["calculate_relative_strength()"]
        TT2["calculate_trend_template()"]
        VCP["calculate_vcp_pattern()\nZigZag swing detection"]
        VOL["calculate_volume_pattern()\ndry-up ratio, zone analysis"]
        PIV["calculate_pivot_proximity()\ntrade_status, risk_pct"]
        COMP["calculate_composite_score()\nvalid_vcp gate"]
        ENTRY["compute_entry_ready()\nmax_above_pivot, max_risk"]
    end

    subgraph "reporting"
        JRPT["generate_json_report()"]
        MRPT["generate_markdown_report()"]
    end

    UNIV --> phase1 --> phase2 --> phase3 --> reporting
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:185-226](), [skills/vcp-screener/scripts/screen_vcp.py:419-517](), [skills/vcp-screener/scripts/screen_vcp.py:524-613]()

### Composite Scoring and Rating Bands

The composite score in `scorer.py` weights five components and applies a `valid_vcp` gate: if `valid_vcp=False`, composite scores ≥ 70 are capped at `"Developing VCP"` rather than `"Good VCP"`.

| Component | Weight | Calculator Module |
|---|---|---|
| Trend Template | 25% | `trend_template_calculator.py` |
| VCP Contraction | 25% | `vcp_pattern_calculator.py` |
| Volume Pattern | 20% | `volume_pattern_calculator.py` |
| Pivot Proximity | 15% | `pivot_proximity_calculator.py` |
| Relative Strength | 15% | `relative_strength_calculator.py` |

| Score Range | Rating |
|---|---|
| 90–100 | Textbook VCP |
| 80–89 | Strong VCP |
| 70–79 | Good VCP |
| 60–69 | Developing VCP |
| 50–59 | Weak VCP |
| < 50 | No VCP |

The Relative Strength calculator uses Minervini's four-period weighting: 40% last 3 months, 20% each for 6, 9, and 12 months ([`relative_strength_calculator.py:27-32`]()).

Sources: [skills/vcp-screener/scripts/tests/test_vcp_screener.py:424-465](), [skills/vcp-screener/scripts/calculators/relative_strength_calculator.py:27-32]()

### Entry-Ready Condition

`compute_entry_ready()` ([`screen_vcp.py:363-392`]()) applies configurable thresholds to flag which VCP candidates are actionable:

- `valid_vcp` must be `True` (unless `--no-require-valid-vcp` is set)
- `distance_from_pivot_pct` must be between –8% and `--max-above-pivot` (default 3%)
- `dry_up_ratio` ≤ 1.0
- `risk_pct` ≤ `--max-risk` (default 15%)

---

## CANSLIM Screener

The CANSLIM Screener ([CANSLIM Screener](#2.2)) implements William O'Neil's seven-factor methodology, producing a 0–100 composite score from both fundamental and technical inputs.

### Seven-Component Architecture

**CANSLIM component mapping to calculator modules:**

```mermaid
flowchart LR
    subgraph "fmp_data [FMP Data Calls]"
        PROF["get_profile()"]
        QUOT["get_quote()"]
        INC["get_income_statement()"]
        HIST365["get_historical_prices(365d)"]
        HIST90["get_historical_prices(90d)"]
        INSTH["get_institutional_holders()"]
        MKTD["SP500 quote + history\n(market data)"]
    end

    subgraph "calculators [Calculator Modules]"
        C["earnings_calculator.py\nC: Quarterly EPS/Revenue YoY"]
        A["growth_calculator.py\nA: 3yr EPS CAGR"]
        N["new_highs_calculator.py\nN: Distance from 52w high"]
        S["supply_demand_calculator.py\nS: Up/Down Volume Ratio"]
        L["leadership_calculator.py\nL: 52wk RS vs SP500"]
        I_calc["institutional_calculator.py\nI: Holder count + ownership pct"]
        M["market_calculator.py\nM: SP500 vs 50d EMA + VIX"]
    end

    subgraph "scoring [Scoring and Output]"
        FINVIZ_FB["finviz_stock_client.py\nFallback for I component"]
        SCORER["calculate_composite_score_phase3()\nscorer.py"]
        RPTG["generate_json_report()\ngenerate_markdown_report()"]
    end

    INC --> C & A
    QUOT --> N
    HIST90 --> S
    HIST365 --> L
    INSTH --> I_calc
    FINVIZ_FB --> I_calc
    MKTD --> M
    PROF --> I_calc

    C & A & N & S & L & I_calc & M --> SCORER --> RPTG
```

Sources: [skills/canslim-screener/scripts/screen_canslim.py:26-38](), [skills/canslim-screener/SKILL.md:367-410](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:62-77]()

### Phase 3 Weights

| Component | Letter | Weight | Scoring Range |
|---|---|---|---|
| Current Earnings (QoQ EPS growth) | C | 15% | 50%+ EPS → 100 pts |
| Annual Growth (3yr EPS CAGR) | A | 20% | 40%+ CAGR → 90 pts |
| Newness (distance from 52w high) | N | 15% | At high + breakout → 100 pts |
| Supply/Demand (vol accumulation) | S | 15% | Up/down ratio ≥ 2.0 → 100 pts |
| Leadership (RS vs S&P 500) | L | 20% | RS rank 90+ → 100 pts |
| Institutional Sponsorship | I | 10% | 50–100 holders, 30–60% owned → 100 pts |
| Market Direction | M | 5% | S&P above 50d EMA → 100 pts |

The `finviz_stock_client.py` fallback triggers automatically when FMP `sharesOutstanding` is unavailable, scraping institutional ownership from Finviz.com at a 2-second rate limit. If both sources fail, the I component score is capped.

Sources: [skills/canslim-screener/scripts/scorer.py:8-26](), [skills/canslim-screener/SKILL.md:26-37](), [skills/canslim-screener/scripts/finviz_stock_client.py:1-30]()

### Rating Bands

| Score | Rating | Position Guidance |
|---|---|---|
| 90–100 | Exceptional+ | 15–20% of portfolio |
| 80–89 | Exceptional | 10–15% of portfolio |
| 70–79 | Strong | 8–12% of portfolio |
| 60–69 | Above Average | 5–8% on pullback |
| < 60 | Average / Weak | No action or flat |

A bear market (M = 0) overrides all other scores: `screen_canslim.py` emits a raise-cash warning regardless of composite score.

Sources: [skills/canslim-screener/references/interpretation_guide.md:13-20]()

---

## Dividend Screeners

The two dividend screening skills ([Dividend Screeners](#2.3)) serve income-oriented investors. They share FMP as their sole data source but differ in screening logic.

### Value Dividend Screener (`screen_dividend_stocks.py`)

Applies a single-stage filter across a custom universe. Criteria focus on yield floors, payout ratio ceilings, earnings coverage, and balance sheet health. Outputs a ranked list of dividend payers meeting value thresholds.

### Dividend Growth Pullback Screener (`screen_dividend_growth_rsi.py`)

Uses a two-stage pipeline:

1. **Stage 1 — Fundamental filter**: Screens for dividend growth history, yield sustainability, and consecutive dividend increases.
2. **Stage 2 — Technical filter**: Applies an RSI oversold filter to identify pullback entry points within the fundamentally qualified set.

This two-stage approach restricts the RSI scan to only quality dividend growers, avoiding the RSI-oversold trap of fundamentally weak stocks.

**Comparison of dividend screeners:**

| Attribute | Value Dividend Screener | Growth Pullback Screener |
|---|---|---|
| Script | `screen_dividend_stocks.py` | `screen_dividend_growth_rsi.py` |
| Stages | Single-stage | Two-stage |
| Entry signal | Value thresholds | RSI oversold on quality stocks |
| Primary use | Income portfolio construction | Tactical entry on pullbacks |
| Data source | FMP API | FMP API |

Sources: [zip-packages/value-dividend-screener.zip:1-5](), [zip-packages/dividend-growth-pullback-screener.zip:1-5]()

---

## Theme Detector

The Theme Detector ([Theme Detector](#2.4)) identifies macro investment themes by aggregating industry performance data from FINVIZ, matching it against a configurable theme taxonomy in `themes.yaml`, and scoring detected themes by heat, maturity, and confidence.

### Eight-Step Pipeline

**Theme Detector pipeline mapped to source modules:**

```mermaid
flowchart TD
    subgraph "step1 [Step 1: Industry Data]"
        FPERF["get_industry_performance()\nfinviz_performance_client.py\n(public or Elite mode)"]
        CAP["cap_outlier_performances()"]
    end

    subgraph "step2 [Step 2: Ranking]"
        RANK["rank_industries()\nindustry_ranker.py"]
        TOP["get_top_bottom_industries(n=15)"]
    end

    subgraph "step3 [Step 3: Theme Classification]"
        YAML["load_themes_config()\nconfig_loader.py\nthemes.yaml"]
        CLASSIFY["classify_themes()\ntheme_classifier.py"]
        ENRICH["enrich_vertical_themes()"]
        DEDUP["deduplicate_themes()"]
        DISCO["discover_themes()\ntheme_discoverer.py\n(--discover-themes flag)"]
    end

    subgraph "step4_6 [Steps 4-6: Stock and ETF Data]"
        REPSEL["RepresentativeStockSelector\n(--dynamic-stocks flag)\nor static_stocks fallback"]
        SCANSTK["ETFScanner.batch_stock_metrics()\nFMP preferred + yfinance fallback"]
        SCANETF["ETFScanner.batch_etf_volume_ratios()\nproxy ETFs per theme"]
    end

    subgraph "step7 [Step 7: Breadth Data]"
        UPTR["fetch_sector_uptrend_data()\nuptrend_client.py\nTraderMonty public CSV"]
    end

    subgraph "step8 [Step 8: Scoring]"
        HEAT["calculate_theme_heat()\nheat_calculator.py"]
        LIFE["calculate_lifecycle_maturity()\nlifecycle_calculator.py"]
        CONF["calculate_confidence()\nscorer.py"]
        MODE["determine_data_mode()\nscorer.py"]
        SCORE["score_theme()\nscorer.py"]
    end

    RPTG["generate_json_report()\ngenerate_markdown_report()\nreport_generator.py"]

    step1 --> step2 --> step3 --> step4_6
    step4_6 --> step8
    step7 --> step8
    YAML --> step3
    step8 --> RPTG
```

Sources: [skills/theme-detector/scripts/theme_detector.py:418-758](), [skills/theme-detector/scripts/etf_scanner.py:77-111](), [skills/theme-detector/scripts/finviz_performance_client.py:1-30]()

### Data Mode Detection

`determine_data_mode()` in `scorer.py` checks which APIs are available and adjusts scoring confidence accordingly. Three modes exist: full (FMP + FINVIZ Elite), partial (one API), and minimal (yfinance only). The mode is recorded in the report metadata under `data_mode`.

### Theme Configuration

Themes are defined in `themes.yaml` (loaded via `config_loader.py`). Each theme entry specifies:
- `theme_name` and `direction` (bullish or bearish)
- `matching_industries`: list of FINVIZ industry names
- `proxy_etfs`: ETF tickers used for volume confirmation
- `static_stocks`: fallback representative tickers
- `sector_weights`: for uptrend signal scoring

When `--discover-themes` is enabled, `discover_themes()` in `theme_discoverer.py` auto-creates additional themes from industries not matched by the YAML configuration.

Sources: [skills/theme-detector/scripts/theme_detector.py:431-433](), [skills/theme-detector/scripts/theme_detector.py:488-511]()

---

## Earnings Trade Analyzer

The Earnings Trade Analyzer ([Earnings Trade Analyzer](#2.5)) scans recent post-earnings stocks for momentum continuation setups. The main entry point is `analyze_earnings_trades.py`, which pulls earnings history via FMP, computes pre-earnings trend and volume trend scores, and grades each candidate. Output is a JSON + Markdown report with scored candidates ranked by setup quality.

---

## Output Format Comparison

All six skills produce a consistent pair of output files: a timestamped JSON file for programmatic use and a Markdown file for human review.

| Skill | JSON Key Structure | Markdown Sections |
|---|---|---|
| VCP Screener | `results[]`, `summary`, `metadata.funnel` | Pre-Breakout Watchlist, Extended VCP, Sector Distribution |
| CANSLIM Screener | `results[]`, `summary`, `metadata` | Market Condition, Top N Candidates, Component Breakdown |
| Value Dividend | `results[]`, `summary` | Screened Stocks, Methodology |
| Dividend Growth Pullback | `results[]`, `summary` | Fundamentally Qualified, RSI Oversold Candidates |
| Theme Detector | `themes[]`, `metadata.data_sources` | Top Themes, Industry Breakdown, Stock Lists |
| Earnings Trade Analyzer | `results[]`, `summary` | Graded Candidates, Setup Details |

The VCP report splits results into two Markdown sections: **Pre-Breakout Watchlist** (stocks with `entry_ready=True`) and **Extended / Quality VCP** (stocks with valid patterns but `entry_ready=False`). The CANSLIM report gates output on the M component: a bear market triggers a capital-preservation warning above the candidate table.

Sources: [skills/vcp-screener/scripts/tests/test_vcp_screener.py:588-613](), [skills/canslim-screener/scripts/report_generator.py:1-40](), [skills/canslim-screener/SKILL.md:282-342]()

---

# Page: VCP Screener

# VCP Screener

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vcp-screener/SKILL.md](skills/vcp-screener/SKILL.md)
- [skills/vcp-screener/references/fmp_api_endpoints.md](skills/vcp-screener/references/fmp_api_endpoints.md)
- [skills/vcp-screener/references/scoring_system.md](skills/vcp-screener/references/scoring_system.md)
- [skills/vcp-screener/references/vcp_methodology.md](skills/vcp-screener/references/vcp_methodology.md)
- [skills/vcp-screener/scripts/calculators/__init__.py](skills/vcp-screener/scripts/calculators/__init__.py)
- [skills/vcp-screener/scripts/calculators/pivot_proximity_calculator.py](skills/vcp-screener/scripts/calculators/pivot_proximity_calculator.py)
- [skills/vcp-screener/scripts/calculators/relative_strength_calculator.py](skills/vcp-screener/scripts/calculators/relative_strength_calculator.py)
- [skills/vcp-screener/scripts/calculators/trend_template_calculator.py](skills/vcp-screener/scripts/calculators/trend_template_calculator.py)
- [skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py](skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py)
- [skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py](skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py)
- [skills/vcp-screener/scripts/fmp_client.py](skills/vcp-screener/scripts/fmp_client.py)
- [skills/vcp-screener/scripts/report_generator.py](skills/vcp-screener/scripts/report_generator.py)
- [skills/vcp-screener/scripts/scorer.py](skills/vcp-screener/scripts/scorer.py)
- [skills/vcp-screener/scripts/screen_vcp.py](skills/vcp-screener/scripts/screen_vcp.py)
- [skills/vcp-screener/scripts/tests/conftest.py](skills/vcp-screener/scripts/tests/conftest.py)
- [skills/vcp-screener/scripts/tests/test_vcp_screener.py](skills/vcp-screener/scripts/tests/test_vcp_screener.py)

</details>



This page documents the VCP Screener skill (`skills/vcp-screener/`), which screens a universe of stocks for Mark Minervini's Volatility Contraction Pattern (VCP). It covers the three-phase pipeline, each calculator module, the composite scoring engine, the `entry_ready` classification, and the report outputs.

For background on how skills are structured and deployed, see [Skill System Architecture](#1.1). For the FMP API integration used for data fetching, see [API Integrations](#1.2). For a comparison with the other screening skills in this repository, see [Stock Screening Skills](#2).

---

## Purpose and Scope

The VCP Screener identifies Stage 2 uptrend stocks that are forming progressively tighter consolidation bases near a breakout pivot point. It is built around Minervini's methodology: stocks must first pass a structural uptrend filter (the "Trend Template") before the VCP pattern itself is evaluated.

The primary entry point is `skills/vcp-screener/scripts/screen_vcp.py`. Reference material is in `skills/vcp-screener/references/`.

---

## Three-Phase Pipeline

The screener processes stocks in three sequential phases. Each phase eliminates candidates before passing a smaller set to the next, minimizing API calls.

**Three-Phase Pipeline Overview**

```mermaid
flowchart TD
    A["S&P 500 universe\n(~503 stocks)"] --> B["Phase 1: Pre-Filter\npre_filter_stock()"]
    B -->|"price > $10\navgVolume > 200k\n20%+ above 52w low\nwithin 30% of 52w high"| C["~100 candidates\n(sorted by Stage 2 likelihood)"]
    C --> D["Phase 2: Trend Template\npasses_trend_filter()"]
    D -->|"raw_score >= 85\n(6 of 7 Minervini criteria)"| E["Trend-passed candidates"]
    E --> F["is_stale_price() check"]
    F -->|"avg daily range >= 1%"| G["Phase 3: analyze_stock()\nFull VCP analysis"]
    G --> H["compute_entry_ready()"]
    H --> I["generate_json_report()\ngenerate_markdown_report()"]
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:395-653](), [skills/vcp-screener/SKILL.md:89-103]()

### Phase 1 — Pre-Filter

`pre_filter_stock()` runs on quote data alone (no historical required), making it API-efficient. It returns a `(passed: bool, stage2_likelihood_score: float)` tuple.

| Criterion | Threshold |
|---|---|
| Price | > $10 |
| Average volume | > 200,000 |
| % above 52-week low | > 20% |
| % below 52-week high | < 30% |

The likelihood score is `pct_above_low * 50 + (1 - pct_below_high) * 50`. Candidates are sorted descending by this score and trimmed to `--max-candidates` (default 100) before Phase 2.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:185-226]()

### Phase 2 — Trend Template Filter

For each candidate, `calculate_trend_template()` is called (with an RS rank pre-calculated from SPY). `passes_trend_filter()` checks whether `raw_score >= trend_min_score` (default 85). The raw score is used for the gate decision, independent of the extended penalty (see [Trend Template Calculator](#trend-template-calculator)).

SPY 260-day history is fetched once and reused for all RS calculations in this phase.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:176-182](), [skills/vcp-screener/scripts/screen_vcp.py:474-517]()

### Phase 3 — VCP Detection and Scoring

`analyze_stock()` runs the full pipeline on pre-fetched historical data with no additional API calls. It calls all five calculators in sequence, feeds results to `calculate_composite_score()`, and returns a complete analysis dict.

After all stocks are analyzed, `rank_relative_strength_universe()` re-ranks RS scores across the screened universe as percentiles, then composite scores and ratings are recalculated.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:229-326](), [skills/vcp-screener/scripts/screen_vcp.py:570-601]()

---

## Calculator Modules

All calculators live under `skills/vcp-screener/scripts/calculators/`. Each returns a dict with a `score` (0–100) and component-specific fields.

**Calculator Call Chain within analyze_stock()**

```mermaid
flowchart LR
    AS["analyze_stock()"] --> RS["calculate_relative_strength()\nrelative_strength_calculator.py"]
    AS --> TT["calculate_trend_template()\ntrend_template_calculator.py"]
    AS --> VCP["calculate_vcp_pattern()\nvcp_pattern_calculator.py"]
    AS --> VOL["calculate_volume_pattern()\nvolume_pattern_calculator.py"]
    AS --> PIV["calculate_pivot_proximity()\npivot_proximity_calculator.py"]
    VCP -->|"pivot_price\ncontractions"| VOL
    VCP -->|"last contraction low"| PIV
    VOL -->|"breakout_volume_detected"| PIV
    RS -->|"rs_rank_estimate"| TT
    TT --> SCORE["calculate_composite_score()\nscorer.py"]
    VCP --> SCORE
    VOL --> SCORE
    PIV --> SCORE
    RS --> SCORE
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:229-326]()

### Relative Strength Calculator

**File:** `skills/vcp-screener/scripts/calculators/relative_strength_calculator.py`

Implements Minervini's weighted RS formula. Four time periods are computed; recent performance is weighted most heavily.

| Period | Weight |
|---|---|
| 3 months (63 days) | 40% |
| 6 months (126 days) | 20% |
| 9 months (189 days) | 20% |
| 12 months (252 days) | 20% |

The `weighted_rs` value is the stock's excess return vs. SPY, normalized by available weight. It maps to a score and `rs_rank_estimate` via `_score_rs()`.

`rank_relative_strength_universe()` is a second-pass function called after all stocks are analyzed. It assigns percentile ranks (`rs_percentile`) within the screened universe and recalculates scores. Small populations (< 20 valid stocks) have score caps applied via `_small_population_max_score()` to prevent inflated rankings.

Sources: [skills/vcp-screener/scripts/calculators/relative_strength_calculator.py:1-283]()

### Trend Template Calculator

**File:** `skills/vcp-screener/scripts/calculators/trend_template_calculator.py`

Evaluates Minervini's 7-point Stage 2 criteria. Each criterion contributes 14.3 points; `raw_score = passed_count * 14.3` (capped at 100).

| Criterion Key | Condition |
|---|---|
| `c1_price_above_sma150_200` | Price > SMA150 AND Price > SMA200 |
| `c2_sma150_above_sma200` | SMA150 > SMA200 |
| `c3_sma200_trending_up` | SMA200 today > SMA200 22 trading days ago |
| `c4_price_above_sma50` | Price > SMA50 |
| `c5_25pct_above_52w_low` | Price >= 25% above 52-week low |
| `c6_within_25pct_52w_high` | Price within 25% of 52-week high |
| `c7_rs_rank_above_70` | RS rank estimate > 70 |

**C3 edge case:** Checking the SMA200 trend requires 222+ days of data (200 + 22). With only 200–221 days, C3 fails conservatively.

**Extended penalty:** After the gate decision (`passed = raw_score >= 85`), an additional penalty is applied to the displayed `score` (not the gate) for stocks that are overextended above their SMA50. The threshold is configurable via `--ext-threshold` (default 8%).

| Distance above SMA50 | Penalty |
|---|---|
| < threshold | 0 |
| threshold to threshold+4% | −5 |
| threshold+4% to threshold+10% | −10 |
| threshold+10% to threshold+17% | −15 |
| > threshold+17% | −20 |

`score = max(0, raw_score + extended_penalty)`. The `passed` field always uses `raw_score`, never the penalized `score`.

Sources: [skills/vcp-screener/scripts/calculators/trend_template_calculator.py:1-234]()

### VCP Pattern Calculator

**File:** `skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py`

Detects and scores the VCP contraction structure within a lookback window (default 120 days).

**Detection algorithm:**

1. Reverse the historical slice to chronological order.
2. Compute ATR-based ZigZag swing points via `_zigzag_swing_points()`. Falls back to fixed-window `_find_swing_highs()` / `_find_swing_lows()` if insufficient ZigZag points.
3. Try the top 3 swing highs as starting points (`_build_contractions_from()`), pick the candidate with the best `_score_vcp()` result.
4. Validate the best candidate via `_validate_vcp()`.

**`_validate_vcp()` rules:**

- T1 depth must be >= `t1_depth_min` (default 8%) and is flagged (not invalidated) if > 35%.
- Each successive contraction must be <= `contraction_ratio` (default 0.75) times the prior contraction depth. A ratio > 0.75 invalidates the pattern.
- Successive swing highs must be within 5% of H1 (enforced in `_build_contractions_from()`).
- Pattern duration must be 15–325 trading days.

**Pivot price** is the high of the last detected contraction.

**`_score_vcp()` scoring:**

| # Contractions | Base Score |
|---|---|
| 4 | 90 |
| 3 | 80 |
| 2 | 60 |
| Invalid | min(40, contractions × 15) |

Modifiers: +10 for final contraction depth < 5%; +10 for average ratio < 0.4; −10 for T1 > 30%.

Sources: [skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py:1-586]()

### Volume Pattern Calculator

**File:** `skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py`

Measures volume behavior relative to the 50-day average. When `contractions` are provided, uses zone-based analysis; otherwise falls back to a 10-bar window.

**Zone-based analysis (when contractions available):**

| Zone | Definition | Purpose |
|---|---|---|
| Zone A | Last contraction period (high_idx → low_idx) | Volume during tightening |
| Zone B | Most recent 1–10 bars before current | Pivot approach dry-up |
| Zone C | Bar 0 if price > pivot | Breakout bar |

The **dry-up ratio** is `Zone B avg volume / 50d avg volume` (or the 10-bar window if zones are unavailable).

| Dry-up Ratio | Base Score |
|---|---|
| < 0.30 | 90 |
| 0.30–0.50 | 75 |
| 0.50–0.70 | 60 |
| 0.70–1.00 | 40 |
| > 1.00 | 20 |

Modifiers: +10 for breakout volume (current day > 50d avg × `breakout_volume_ratio` while price > pivot); ±10 for net accumulation/distribution in last 20 days; +5 if contraction volumes are monotonically declining.

Sources: [skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py:1-228]()

### Pivot Proximity Calculator

**File:** `skills/vcp-screener/scripts/calculators/pivot_proximity_calculator.py`

Calculates distance from the pivot and assigns a trade status. Distance-priority scoring means a large positive distance always receives a low score, regardless of volume.

| Distance from Pivot | Base Score | Trade Status |
|---|---|---|
| > 20% above | 20 | OVEREXTENDED - Do not chase |
| 10–20% above | 35 | EXTENDED - Very high chase risk |
| 5–10% above | 50 | EXTENDED - High chase risk |
| 3–5% above | 65 | EXTENDED - Moderate chase risk |
| 0–3% above | 90 | ABOVE PIVOT (within 3%) |
| 0 to −2% | 90 | AT PIVOT (within 2%) |
| −2% to −5% | 75 | NEAR PIVOT |
| −5% to −8% | 60 | APPROACHING |
| −8% to −10% | 45 | DEVELOPING |
| −10% to −15% | 30 | EARLY |
| < −15% | 10 | FAR FROM PIVOT |

**Volume confirmation bonus** (only for 0–5% above pivot):
- 0–3% above + `breakout_volume=True`: +10 → status = `BREAKOUT CONFIRMED`
- 3–5% above + `breakout_volume=True`: +10 → `"(vol confirmed)"` appended

The stop-loss is placed 1% below `last_contraction_low`. `risk_pct` is `(current_price - stop_loss) / current_price * 100`. If the price is already below the stop level, `risk_pct = 0` and the status overrides to `BELOW STOP LEVEL`.

Sources: [skills/vcp-screener/scripts/calculators/pivot_proximity_calculator.py:1-140]()

---

## Composite Scoring Engine

**File:** `skills/vcp-screener/scripts/scorer.py`

`calculate_composite_score()` combines the five component scores with fixed weights defined in `COMPONENT_WEIGHTS`.

| Component | Key | Weight |
|---|---|---|
| Trend Template | `trend_template` | 25% |
| Contraction Quality | `contraction_quality` | 25% |
| Volume Pattern | `volume_pattern` | 20% |
| Pivot Proximity | `pivot_proximity` | 15% |
| Relative Strength | `relative_strength` | 15% |

### Rating Bands

| Composite Score | Rating | Position Sizing Guidance |
|---|---|---|
| 90–100 | Textbook VCP | Buy at pivot, aggressive (1.5–2× normal) |
| 80–89 | Strong VCP | Buy at pivot, standard (1×) |
| 70–79 | Good VCP | Buy on volume confirmation |
| 60–69 | Developing VCP | Watchlist only |
| 50–59 | Weak VCP | Monitor only |
| < 50 | No VCP | Not actionable |

### valid_vcp Gate Rule

When `valid_vcp=False` (contraction ratios failed `_validate_vcp()`) and `composite >= 70`, the rating is forcibly overridden to `"Developing VCP"` with guidance `"Watchlist only - VCP pattern not validated, do not buy"`. Stocks with `composite < 70` are unaffected because they are already below the actionable threshold.

This override is implemented in `calculate_composite_score()` at [skills/vcp-screener/scripts/scorer.py:86-92]().

Sources: [skills/vcp-screener/scripts/scorer.py:1-153](), [skills/vcp-screener/references/scoring_system.md:106-124]()

---

## Entry-Ready Classification

`compute_entry_ready()` determines whether a stock is immediately actionable. All four conditions must be true simultaneously.

| Condition | Default | CLI Flag |
|---|---|---|
| `valid_vcp == True` | Required | `--no-require-valid-vcp` disables |
| `distance_from_pivot_pct` | −8% to +3% | `--max-above-pivot` (upper bound) |
| `dry_up_ratio` | <= 1.0 | — |
| `risk_pct` | <= 15.0% | `--max-risk` |

A `None` value for `distance_from_pivot_pct` or `risk_pct` (no pivot detected) always returns `False`.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:363-392](), [skills/vcp-screener/references/scoring_system.md:128-144]()

---

## Stale Price Detection

`is_stale_price()` runs before `analyze_stock()` on each trend-passed candidate. It computes the average daily high-low range as a percentage of close for the last `lookback` bars (default 10). If the average is below `threshold` (default 1%, configurable via `--min-atr-pct`), the stock is skipped with a console message.

This filters out stocks frozen at an acquisition price, where VCP analysis would produce meaningless results.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:329-360]()

---

## FMP Client

**File:** `skills/vcp-screener/scripts/fmp_client.py`

`FMPClient` wraps the FMP REST API with rate limiting and in-memory session caching.

| Method | Endpoint | Phase Used |
|---|---|---|
| `get_sp500_constituents()` | `GET /api/v3/sp500_constituent` | Phase 1 |
| `get_batch_quotes()` | `GET /api/v3/quote/{symbols}` (max 5/batch) | Phase 1 |
| `get_historical_prices()` | `GET /api/v3/historical-price-full/{symbol}` | Phase 2 |

Rate limiting: 300 ms between requests (`RATE_LIMIT_DELAY = 0.3`). On HTTP 429, the client waits 60 seconds and retries once. After `max_retries=1` failures, `rate_limit_reached=True` causes all subsequent calls to return `None`.

**API call budget (default run):**

| Phase | Operation | Calls |
|---|---|---|
| 1 | S&P 500 constituents | 1 |
| 1 | Batch quotes (~503 stocks / 5) | ~101 |
| 2 | SPY 260-day history | 1 |
| 2 | Candidate histories (max 100) | ≤ 100 |
| **Total** | | **~203** (free tier: 250/day) |

Sources: [skills/vcp-screener/scripts/fmp_client.py:1-165](), [skills/vcp-screener/references/fmp_api_endpoints.md:1-46]()

---

## Report Outputs

**File:** `skills/vcp-screener/scripts/report_generator.py`

Two output files are generated with a timestamp suffix: `vcp_screener_YYYY-MM-DD_HHMMSS.json` and `vcp_screener_YYYY-MM-DD_HHMMSS.md`.

Both functions accept a `top_results` list (the displayed candidates) and an `all_results` list (the full candidate set). Summary statistics and sector distribution always use `all_results` to avoid undercounting when `--top` is less than the total.

### JSON Report

`generate_json_report()` writes a single JSON object:

```
{
  "metadata": { generated_at, universe_description, funnel, tuning_params, api_stats, ... },
  "results": [ <top N stock analysis dicts> ],
  "summary": { total, textbook, strong, good, developing, weak },
  "sector_distribution": { "<Sector>": <count>, ... }
}
```

`_generate_summary()` counts by the `rating` field (string), not by `composite_score`, so that `valid_vcp`-capped stocks (e.g., composite=72 but rating=`"Developing VCP"`) are counted in the correct bucket.

### Markdown Report

`generate_markdown_report()` produces a human-readable report split into two sections based on `entry_ready`:

**Report Structure**

```mermaid
flowchart TD
    R["Markdown Report"] --> H["Header\n(generated_at, universe)"]
    R --> F["Screening Funnel Table\n(universe → pre-filter → trend → VCP counts)"]
    R --> SA["Section A: Pre-Breakout Watchlist\nentry_ready == True"]
    R --> SB["Section B: Extended / Quality VCP\nentry_ready == False"]
    R --> S["Summary Statistics\n(_generate_summary using all_results)"]
    R --> SD["Sector Distribution Table\n(from all_results)"]
    R --> M["Methodology Notes"]
    SA --> E1["_format_stock_entry()\ncomponent table + trade setup"]
    SB --> E2["_format_stock_entry()\ncomponent table + trade setup"]
```

Each stock entry rendered by `_format_stock_entry()` contains:
- A header with rating indicator (e.g., `[TEXTBOOK]`, `[PATTERN NOT CONFIRMED]`)
- Price, market cap, sector
- Component breakdown table (score per component + detail string)
- Trade setup block: pivot price, stop-loss, risk%, and distance-aware warnings

The trade setup block varies by `distance_from_pivot_pct`:
- `> 10%`: Shows original pivot, flags "TRADE MISSED", advises waiting for new base.
- `5–10%`: Chase warning, recommends waiting for pullback.
- `<= 5%` or below pivot: Normal setup with pivot, stop-loss, and risk%.

Sources: [skills/vcp-screener/scripts/report_generator.py:1-363]()

---

## CLI Reference

`parse_arguments()` in `screen_vcp.py` defines all tunable parameters. Bounds are validated immediately after parsing.

| Flag | Default | Range | Effect |
|---|---|---|---|
| `--api-key` | `$FMP_API_KEY` | — | FMP API key |
| `--max-candidates` | 100 | — | Phase 2 candidate cap |
| `--top` | 20 | — | Results in report |
| `--universe` | S&P 500 | — | Custom symbol list |
| `--full-sp500` | false | — | Skip candidate cap |
| `--mode` | `all` | `all`, `prebreakout` | Filter report to `entry_ready` only |
| `--max-above-pivot` | 3.0 | — | Entry-ready upper distance % |
| `--max-risk` | 15.0 | — | Entry-ready risk cap % |
| `--no-require-valid-vcp` | false | — | Disable `valid_vcp` gate in entry-ready |
| `--min-atr-pct` | 1.0 | — | Stale price threshold |
| `--ext-threshold` | 8.0 | (0, 50) | SMA50 distance where extended penalty begins |
| `--min-contractions` | 2 | 2–4 | Minimum contractions for valid VCP |
| `--t1-depth-min` | 8.0 | 1.0–50.0 | Minimum T1 depth % |
| `--breakout-volume-ratio` | 1.5 | 0.5–10.0 | Volume surge threshold |
| `--trend-min-score` | 85.0 | 0–100 | Phase 2 raw score gate |
| `--atr-multiplier` | 1.5 | 0.5–5.0 | ZigZag swing sensitivity |
| `--contraction-ratio` | 0.75 | 0.1–1.0 | Max successive contraction ratio |
| `--min-contraction-days` | 5 | 1–30 | Minimum contraction duration |
| `--lookback-days` | 120 | 30–365 | VCP pattern window |

Sources: [skills/vcp-screener/scripts/screen_vcp.py:45-173](), [skills/vcp-screener/SKILL.md:54-63]()

---

## File Map

```mermaid
graph TD
    SKILL["SKILL.md\n(skill descriptor)"] --> MAIN
    MAIN["screen_vcp.py\n(orchestrator)"] --> FMPC["fmp_client.py\nFMPClient"]
    MAIN --> RSC["calculators/relative_strength_calculator.py\ncalculate_relative_strength\nrank_relative_strength_universe"]
    MAIN --> TTC["calculators/trend_template_calculator.py\ncalculate_trend_template"]
    MAIN --> VCPC["calculators/vcp_pattern_calculator.py\ncalculate_vcp_pattern\n_validate_vcp\n_score_vcp"]
    MAIN --> VOLC["calculators/volume_pattern_calculator.py\ncalculate_volume_pattern"]
    MAIN --> PIVC["calculators/pivot_proximity_calculator.py\ncalculate_pivot_proximity"]
    MAIN --> SC["scorer.py\ncalculate_composite_score\nCOMPONENT_WEIGHTS"]
    MAIN --> RG["report_generator.py\ngenerate_json_report\ngenerate_markdown_report\n_generate_summary"]
    REF1["references/vcp_methodology.md"] -.->|"pattern theory"| SKILL
    REF2["references/scoring_system.md"] -.->|"scoring thresholds"| SKILL
    REF3["references/fmp_api_endpoints.md"] -.->|"API budget"| SKILL
    TESTS["scripts/tests/test_vcp_screener.py"] -.->|"tests all modules"| MAIN
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:1-50](), [skills/vcp-screener/SKILL.md:1-104](), [skills/vcp-screener/scripts/tests/test_vcp_screener.py:1-30]()

---

# Page: CANSLIM Screener

# CANSLIM Screener

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/canslim-screener/SKILL.md](skills/canslim-screener/SKILL.md)
- [skills/canslim-screener/references/canslim_methodology.md](skills/canslim-screener/references/canslim_methodology.md)
- [skills/canslim-screener/references/fmp_api_endpoints.md](skills/canslim-screener/references/fmp_api_endpoints.md)
- [skills/canslim-screener/references/interpretation_guide.md](skills/canslim-screener/references/interpretation_guide.md)
- [skills/canslim-screener/references/scoring_system.md](skills/canslim-screener/references/scoring_system.md)
- [skills/canslim-screener/scripts/calculators/earnings_calculator.py](skills/canslim-screener/scripts/calculators/earnings_calculator.py)
- [skills/canslim-screener/scripts/calculators/growth_calculator.py](skills/canslim-screener/scripts/calculators/growth_calculator.py)
- [skills/canslim-screener/scripts/calculators/institutional_calculator.py](skills/canslim-screener/scripts/calculators/institutional_calculator.py)
- [skills/canslim-screener/scripts/calculators/leadership_calculator.py](skills/canslim-screener/scripts/calculators/leadership_calculator.py)
- [skills/canslim-screener/scripts/calculators/market_calculator.py](skills/canslim-screener/scripts/calculators/market_calculator.py)
- [skills/canslim-screener/scripts/calculators/new_highs_calculator.py](skills/canslim-screener/scripts/calculators/new_highs_calculator.py)
- [skills/canslim-screener/scripts/calculators/supply_demand_calculator.py](skills/canslim-screener/scripts/calculators/supply_demand_calculator.py)
- [skills/canslim-screener/scripts/finviz_stock_client.py](skills/canslim-screener/scripts/finviz_stock_client.py)
- [skills/canslim-screener/scripts/fmp_client.py](skills/canslim-screener/scripts/fmp_client.py)
- [skills/canslim-screener/scripts/report_generator.py](skills/canslim-screener/scripts/report_generator.py)
- [skills/canslim-screener/scripts/scorer.py](skills/canslim-screener/scripts/scorer.py)
- [skills/canslim-screener/scripts/screen_canslim.py](skills/canslim-screener/scripts/screen_canslim.py)
- [skills/canslim-screener/tests/__init__.py](skills/canslim-screener/tests/__init__.py)
- [skills/canslim-screener/tests/test_canslim_fixes.py](skills/canslim-screener/tests/test_canslim_fixes.py)

</details>



This page documents the CANSLIM Screener skill located at `skills/canslim-screener/`. It covers the seven CANSLIM component calculators, the `FMPClient` API wrapper, the `FinvizStockClient` institutional data fallback, the composite scorer, and the JSON and Markdown report outputs. For context on how this skill compares to other screening skills (VCP, Dividend, Theme Detector), see [Stock Screening Skills](#2). For FMP API key management and rate-limiting conventions shared across skills, see [API Integrations](#1.2).

---

## Overview

The CANSLIM Screener implements William O'Neil's 7-factor growth stock methodology. The entry point is `screen_canslim.py`, which orchestrates data collection from FMP (and Finviz as fallback), delegates scoring to per-component calculators, aggregates with `scorer.py`, and writes results via `report_generator.py`.

**Phase 3** is the current implementation — all 7 components active, using O'Neil's original weights.

| Component | Letter | Weight | Calculator File |
|-----------|--------|--------|-----------------|
| Current Earnings | C | 15% | `calculators/earnings_calculator.py` |
| Annual Growth | A | 20% | `calculators/growth_calculator.py` |
| Newness / New Highs | N | 15% | `calculators/new_highs_calculator.py` |
| Supply & Demand | S | 15% | `calculators/supply_demand_calculator.py` |
| Leadership / RS Rank | L | 20% | `calculators/leadership_calculator.py` |
| Institutional Sponsorship | I | 10% | `calculators/institutional_calculator.py` |
| Market Direction | M | 5% | `calculators/market_calculator.py` |

Sources: [skills/canslim-screener/SKILL.md:26-34](), [skills/canslim-screener/scripts/scorer.py:46-55]()

---

## Execution Pipeline

**Figure: Top-level execution flow in `screen_canslim.py`**

```mermaid
flowchart TD
    A["main()"] --> B["FMPClient()"]
    A --> C["Determine universe\n(--universe or DEFAULT_UNIVERSE)"]
    C --> D["calculate_market_direction()\nM component, shared once"]
    D --> E["get_historical_prices('^GSPC', days=365)\nshared S&P 500 data"]
    E --> F["Loop: analyze_stock() per symbol"]
    F --> G["calculate_composite_score_phase3()"]
    F --> H["check_minimum_thresholds_phase3()"]
    G --> I["results.sort() by composite_score"]
    I --> J["generate_json_report()"]
    I --> K["generate_markdown_report()"]
```

Sources: [skills/canslim-screener/scripts/screen_canslim.py:266-415]()

**Figure: `analyze_stock()` per-symbol data collection**

```mermaid
flowchart LR
    sym["symbol"] --> prof["get_profile()"]
    sym --> qt["get_quote()"]
    sym --> qi["get_income_statement(period=quarter)"]
    sym --> ai["get_income_statement(period=annual)"]
    sym --> h90["get_historical_prices(days=90)"]
    sym --> h365["get_historical_prices(days=365)"]
    sym --> inst["get_institutional_holders()"]

    prof --> C_calc["calculate_quarterly_growth()\nC component"]
    qi --> C_calc
    ai --> A_calc["calculate_annual_growth()\nA component"]
    qt --> N_calc["calculate_newness()\nN component"]
    h90 --> S_calc["calculate_supply_demand()\nS component"]
    h365 --> L_calc["calculate_leadership()\nL component"]
    inst --> I_calc["calculate_institutional_sponsorship()\nI component"]
    pre["market_data (pre-calc)"] --> M_comp["m_result (Market Direction)"]

    C_calc & A_calc & N_calc & S_calc & L_calc & I_calc & M_comp --> scorer["calculate_composite_score_phase3()"]
```

Sources: [skills/canslim-screener/scripts/screen_canslim.py:124-263]()

---

## API Clients

### FMPClient

`FMPClient` ([skills/canslim-screener/scripts/fmp_client.py:27-261]()) is the primary data source. It wraps FMP REST endpoints with:

- **Rate limiting**: 0.3 s between requests (`RATE_LIMIT_DELAY = 0.3`)
- **429 retry**: Waits 60 s and retries once (`max_retries = 1`) before setting `rate_limit_reached = True` and halting further calls
- **Session caching**: `self.cache` dict keyed by `f"{endpoint}_{symbol}_{params}"` — duplicate calls within a run are served from memory

| Method | FMP Endpoint | Used By |
|--------|-------------|---------|
| `get_profile(symbol)` | `/profile/{symbol}` | company name, sector, market cap, `sharesOutstanding` |
| `get_quote(symbol)` | `/quote/{symbol}` | current price, `yearHigh`, `yearLow`, volume — used by N, M |
| `get_income_statement(symbol, period, limit)` | `/income-statement/{symbol}` | C (quarter, limit=8), A (annual, limit=5) |
| `get_historical_prices(symbol, days)` | `/historical-price-full/{symbol}?timeseries={days}` | S (90 days), L (365 days), M (365 days for S&P 500) |
| `get_institutional_holders(symbol)` | `/institutional-holder/{symbol}` | I component |

API budget for 40 stocks at Phase 3: `40 stocks × 7 calls + 3 market calls = 283 calls`. Free tier cap is 250/day; use `--max-candidates 35` to stay within budget.

Sources: [skills/canslim-screener/scripts/fmp_client.py:27-261](), [skills/canslim-screener/SKILL.md:157-162](), [skills/canslim-screener/references/fmp_api_endpoints.md:541-561]()

### FinvizStockClient (Institutional Fallback)

`FinvizStockClient` ([skills/canslim-screener/scripts/finviz_stock_client.py:33-234]()) scrapes `finviz.com/quote.ashx` using `BeautifulSoup` and `lxml`. It requires no API key.

- **Rate limit**: 2.0 s between requests (configurable via `rate_limit_seconds`)
- **Cache**: `self.cache` dict, keyed by `finviz_inst_{symbol}` or `finviz_full_{symbol}`
- **Output**: `get_institutional_ownership()` returns `{ inst_own_pct: float | None, inst_trans_pct: float | None, error: str | None }`

The fallback is triggered inside `calculate_institutional_sponsorship()` ([skills/canslim-screener/scripts/calculators/institutional_calculator.py:152-170]()) when `sharesOutstanding` is absent from the FMP profile and `mktCap / price` cannot be calculated. If Finviz also fails, the I score is capped at 70/100.

**Data source priority for I component:**
1. FMP: `sharesOutstanding` from `get_profile()` → compute ownership %
2. FMP fallback: derive shares from `mktCap / price`
3. Finviz: scrape `Inst Own` field from stock page
4. Holder count only (50% penalty applied)

Sources: [skills/canslim-screener/scripts/finviz_stock_client.py:33-234](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:129-177]()

---

## Component Calculators

### C — Current Earnings (`earnings_calculator.py`)

`calculate_quarterly_growth(income_statements)` compares the most recent quarter (index 0) against the same quarter one year prior (index 4) from FMP's quarterly income statement list.

Scoring in `score_current_earnings()`:

| EPS Growth (YoY) | Revenue Growth (YoY) | Score |
|-----------------|---------------------|-------|
| ≥ 50% | ≥ 25% | 100 |
| 30–49% | ≥ 15% | 80 |
| 18–29% | ≥ 10% | 60 |
| 10–17% | any | 40 |
| < 10% or negative | any | 0 |

EPS field resolution order: `eps` → `epsdiluted` → `netIncomePerShare`. Turnaround (negative-to-positive EPS) is capped at 999.9% growth and scores 100.

Sources: [skills/canslim-screener/scripts/calculators/earnings_calculator.py:1-130]()

### A — Annual Growth (`growth_calculator.py`)

`calculate_annual_growth(income_statements)` requires 4 annual statements. It calculates a 3-year EPS CAGR and checks for growth stability (no down years).

```
CAGR = ((EPS_current / EPS_3yr_ago) ^ (1/3) - 1) * 100
```

Scoring base from CAGR, then modifiers:
- **Stability bonus**: +10 points if all 3 years showed positive YoY growth
- **Revenue penalty**: ×0.8 if revenue CAGR < 50% of EPS CAGR (suspected buyback-driven growth)

Returns `quality_warning` string when revenue-EPS CAGR divergence is detected.

Sources: [skills/canslim-screener/scripts/calculators/growth_calculator.py:22-130]()

### N — Newness / New Highs (`new_highs_calculator.py`)

`calculate_newness(quote)` reads directly from the FMP quote object — no separate historical price call needed.

- `distance_from_high_pct = (current_price / yearHigh - 1) * 100`
- `breakout_detected`: True when `current_price >= yearHigh * 0.995` AND `volume > avgVolume * 1.4`

Scoring in `score_newness()`:

| Distance from 52-wk High | Breakout? | Score |
|--------------------------|-----------|-------|
| ≥ −5% | Yes | 100 |
| ≥ −10% | Yes | 80 |
| ≥ −15% OR | Yes | 60 |
| ≥ −25% | No | 40 |
| < −25% | No | 20 |

Sources: [skills/canslim-screener/scripts/calculators/new_highs_calculator.py:22-92]()

### S — Supply & Demand (`supply_demand_calculator.py`)

`calculate_supply_demand(historical_prices)` analyzes 60 days of daily OHLCV data. Days are classified chronologically as up-days (close > prev close) or down-days (close < prev close). Volume on unchanged-price days is excluded.

```
ratio = avg(up_day_volumes) / avg(down_day_volumes)
```

Scoring in `score_supply_demand()`:

| Ratio | Score | Label |
|-------|-------|-------|
| ≥ 2.0 | 100 | Strong Accumulation |
| 1.5–2.0 | 80 | Accumulation |
| 1.0–1.5 | 60 | Neutral / Weak Accumulation |
| 0.7–1.0 | 40 | Neutral / Weak Distribution |
| 0.5–0.7 | 20 | Distribution |
| < 0.5 | 0 | Strong Distribution |

`accumulation_detected` is set to `True` when ratio ≥ 1.5.

> This calculator reuses the 90-day `get_historical_prices()` response already fetched for the N component analysis; no extra FMP call is made.

Sources: [skills/canslim-screener/scripts/calculators/supply_demand_calculator.py:24-173](), [skills/canslim-screener/references/fmp_api_endpoints.md:407-440]()

### L — Leadership / RS Rank (`leadership_calculator.py`)

`calculate_leadership(historical_prices, sp500_historical)` computes 52-week relative performance. Both the stock and S&P 500 price lists support either ascending or descending date order — the function checks `historical_prices[0]["date"]` vs `historical_prices[-1]["date"]` to determine ordering.

```
stock_perf = (end_price / start_price - 1) * 100
relative_perf = stock_perf - sp500_perf
```

`score_leadership(relative_performance, has_benchmark)` maps relative performance to score and RS rank estimate:

| Relative Performance | Score | RS Rank Estimate |
|---------------------|-------|-----------------|
| ≥ +50% | 100 | 99 |
| +30–50% | 95 | 95 |
| +20–30% | 90 | 90 |
| +10–20% | 80 | 80 |
| +5–10% | 70 | 70 |
| 0–+5% | 60 | 60 |
| −5–0% | 50 | 50 |
| −10–−5% | 40 | 40 |
| −20–−10% | 20 | 25 |
| < −20% | 0 | 10 |

When S&P 500 data is unavailable, a 20% score penalty is applied (`score = int(score * 0.8)`).

The S&P 500 365-day historical data fetched for the M component is reused here — both share the `sp500_historical` variable passed from `main()`.

Sources: [skills/canslim-screener/scripts/calculators/leadership_calculator.py:36-219]()

### I — Institutional Sponsorship (`institutional_calculator.py`)

`calculate_institutional_sponsorship(institutional_holders, profile, symbol, use_finviz_fallback)` counts holders, detects superinvestors, and computes ownership %.

**Superinvestor detection**: The `SUPERINVESTORS` list ([skills/canslim-screener/scripts/calculators/institutional_calculator.py:48-59]()) includes names like `"BERKSHIRE HATHAWAY"`, `"BAUPOST GROUP"`, `"RENAISSANCE TECHNOLOGIES"`. Presence of any superinvestor is checked via substring match against `.upper()` of each `holder` field.

Scoring in `score_institutional_sponsorship()`:

| Condition | Score |
|-----------|-------|
| 50–100 holders AND 30–60% ownership | 100 |
| Superinvestor present AND 30–150 holders | 90 |
| 30–50 holders AND 20–40% ownership | 80 |
| 50–150 holders AND 20–70% ownership | 60 |
| < 20% or > 80% ownership | 40 |
| < 10% or > 90% ownership | 20 |
| No ownership data available | capped at 70 |

Superinvestor presence adds +10 points when the base score is < 100.

When ownership % is unavailable from all sources (FMP + Finviz), scoring falls back to holder-count-only bands, capped at 70.

Sources: [skills/canslim-screener/scripts/calculators/institutional_calculator.py:62-200](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:203-272]()

### M — Market Direction (`market_calculator.py`)

`calculate_market_direction(sp500_quote, sp500_prices, vix_quote)` is called once per screening run — not per stock.

**50-day EMA calculation** via `calculate_ema(prices, period=50)` ([skills/canslim-screener/scripts/calculators/market_calculator.py:121-149]()):
- Requires ≥ 50 data points
- Initializes with SMA of first 50 points
- Applies standard EMA formula: `EMA = price × k + EMA_prev × (1 − k)` where `k = 2 / (50 + 1)`
- Fallback when historical data unavailable: `EMA = sp500_price × 0.98` (always yields `distance ≈ +2%` → `strong_uptrend`)

Trend classification:

| Distance from 50-EMA | Trend |
|----------------------|-------|
| ≥ +2% | `strong_uptrend` |
| 0 to +2% | `uptrend` |
| −2% to 0% | `choppy` |
| −5% to −2% | `downtrend` |
| < −5% | `bear_market` |

VIX adjustments: +10 points if VIX < 15; score forced to 0 if VIX > 30. Bear market (score = 0) triggers a `warning` string in the return dict.

Sources: [skills/canslim-screener/scripts/calculators/market_calculator.py:22-149]()

---

## Composite Scorer (`scorer.py`)

**Figure: Scorer module structure**

```mermaid
flowchart LR
    c["c_score"] & a["a_score"] & n["n_score"] & s["s_score"] & l["l_score"] & i["i_score"] & m["m_score"] --> csp3["calculate_composite_score_phase3()"]
    csp3 --> ics["interpret_composite_score()"]
    ics --> rating["rating / rating_description / guidance"]
    csp3 --> weak["weakest_component + weakest_score"]
    c & a & n & s & l & i & m --> thresh["check_minimum_thresholds_phase3()"]
    thresh --> rec["recommendation: buy / watchlist / avoid"]
```

### `WEIGHTS_PHASE3`

Defined at [skills/canslim-screener/scripts/scorer.py:47-55]():

```python
WEIGHTS_PHASE3 = {
    "C": 0.15, "A": 0.20, "N": 0.15,
    "S": 0.15, "L": 0.20, "I": 0.10, "M": 0.05,
}
```

### `calculate_composite_score_phase3()`

Returns a dict with `composite_score` (0–100, rounded to 1 decimal), `rating`, `rating_description`, `guidance`, `weakest_component`, and `weakest_score`.

### `interpret_composite_score(composite)`

Maps composite to rating bands:

| Score | Rating | Guidance |
|-------|--------|---------|
| 90–100 | Exceptional+ | Immediate buy, 15–20% position |
| 80–89 | Exceptional | Strong buy, 10–15% position |
| 70–79 | Strong | Buy, 8–12% position |
| 60–69 | Above Average | Buy on pullback, 5–8% position |
| 50–59 | Average | Watchlist only |
| 40–49 | Below Average | Monitor, do not buy |
| < 40 | Weak | Avoid |

### `check_minimum_thresholds_phase3()`

Minimum threshold per component for a `"buy"` recommendation:

| Component | Minimum Score |
|-----------|--------------|
| C | 60 |
| A | 50 |
| N | 40 |
| S | 40 |
| L | 50 |
| I | 40 |
| M | 40 |

Two special-case overrides:
- **M = 0** (bear market): Immediately returns `recommendation = "avoid"` regardless of all other scores.
- **L < 40** (major laggard): Also forces `recommendation = "avoid"`.

If one component fails: `recommendation = "watchlist"`. Two or more: `"avoid"`.

Sources: [skills/canslim-screener/scripts/scorer.py:356-525]()

---

## Report Generator (`report_generator.py`)

`generate_json_report()` and `generate_markdown_report()` both receive `results` (list of stock dicts) and `metadata` (run parameters, market condition).

**JSON output structure:**
```
{
  "metadata": { generated_at, phase, components_included, candidates_analyzed, market_condition },
  "results": [ { symbol, composite_score, rating, c_component, a_component, ... } ],
  "summary": { total_stocks, exceptional, strong, above_average, average, below_average }
}
```

**Markdown report sections:**
1. **Header** — generation timestamp, phase, stock count
2. **Market Condition Summary** — trend, M score, bear market warning if applicable
3. **Top N Candidates** — one `format_stock_entry()` block per stock (default `--top 20`)
4. **Summary Statistics** — rating distribution counts
5. **Methodology** — component weights table
6. **Disclaimer**

Each stock entry from `format_stock_entry()` ([skills/canslim-screener/scripts/report_generator.py:131-279]()) includes:
- Price, market cap, sector header
- A Markdown table of all 7 component scores with inline details (EPS growth %, CAGR, distance from high, volume ratio, RS rank estimate, holder count + ownership %, trend)
- Rating + guidance interpretation
- Weakest component callout
- Any `quality_warning` strings from individual calculators

Rating emojis assigned by `get_rating_emoji()`: ⭐⭐⭐ (≥90), ⭐⭐ (≥80), ⭐ (≥70), ✓ (≥60), blank (<60).

Output filenames: `canslim_screener_YYYY-MM-DD_HHMMSS.json` and `canslim_screener_YYYY-MM-DD_HHMMSS.md` in the directory specified by `--output-dir` (default: current directory).

Sources: [skills/canslim-screener/scripts/report_generator.py:16-322]()

---

## CLI Interface

Entry point: `skills/canslim-screener/scripts/screen_canslim.py`

```
python3 screen_canslim.py [OPTIONS]

Options:
  --api-key KEY          FMP API key (default: $FMP_API_KEY env var)
  --max-candidates N     Stocks to analyze (default: 40; use 35 for free tier)
  --top N                Stocks to include in report (default: 20)
  --output-dir DIR       Output directory (default: current dir)
  --universe SYM [SYM…]  Custom ticker list (overrides DEFAULT_UNIVERSE)
```

`DEFAULT_UNIVERSE` ([skills/canslim-screener/scripts/screen_canslim.py:41-82]()) is a hardcoded list of 40 large-cap S&P 500 tickers.

API key resolution order: `--api-key` argument → `FMP_API_KEY` environment variable → `ValueError` raised by `FMPClient.__init__()`.

Sources: [skills/canslim-screener/scripts/screen_canslim.py:85-121]()

---

## Module Dependency Map

**Figure: File-level dependency graph**

```mermaid
flowchart TD
    scr["screen_canslim.py\nmain()"] --> fmp["fmp_client.py\nFMPClient"]
    scr --> ec["calculators/earnings_calculator.py\ncalculate_quarterly_growth()"]
    scr --> gc["calculators/growth_calculator.py\ncalculate_annual_growth()"]
    scr --> nhc["calculators/new_highs_calculator.py\ncalculate_newness()"]
    scr --> sdc["calculators/supply_demand_calculator.py\ncalculate_supply_demand()"]
    scr --> lc["calculators/leadership_calculator.py\ncalculate_leadership()"]
    scr --> ic["calculators/institutional_calculator.py\ncalculate_institutional_sponsorship()"]
    scr --> mc["calculators/market_calculator.py\ncalculate_market_direction()"]
    scr --> sc["scorer.py\ncalculate_composite_score_phase3()\ncheck_minimum_thresholds_phase3()"]
    scr --> rg["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]
    ic --> fsc["finviz_stock_client.py\nFinvizStockClient\n(optional import)"]
```

Sources: [skills/canslim-screener/scripts/screen_canslim.py:26-38](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:33-44]()

---

## Rate Limiting and API Budget

| Client | Delay | Retry Behavior |
|--------|-------|----------------|
| `FMPClient` | 0.3 s (`RATE_LIMIT_DELAY`) | On HTTP 429: sleep 60 s, retry once; then sets `rate_limit_reached = True` |
| `FinvizStockClient` | 2.0 s default (`rate_limit_seconds`) | No retry; logs warning to stderr and returns `None` |

S&P 500 historical data (`^GSPC`, 365 days) is fetched **once** and shared between the M component (EMA calculation) and the L component (RS benchmark). This avoids one extra API call per stock.

Session-level caching in `FMPClient.cache` means that if the same endpoint is requested for the same symbol twice within one run (e.g., from repeated calls), only the first is a live HTTP call.

Sources: [skills/canslim-screener/scripts/fmp_client.py:57-111](), [skills/canslim-screener/scripts/finviz_stock_client.py:54-86](), [skills/canslim-screener/scripts/screen_canslim.py:296-327]()

---

## Tests

The test file `skills/canslim-screener/tests/test_canslim_fixes.py` covers four documented bugs:

| Test Class | Bug | What Is Verified |
|------------|-----|------------------|
| `TestMComponentEMA` | B1 | `calculate_ema()` uses real historical data; fallback (no data) always yields `strong_uptrend` |
| `TestIComponentConditionOrdering` | B2 | Extreme ownership (<10% or >90%) scores 20, not 40 |
| `TestIComponentMktCapKey` | B3 | `mktCap` key (not `marketCap`) used for share-count derivation |
| `TestReportGeneratorTopParameter` | C1 | `generate_markdown_report()` respects `len(results)` as report length |

Sources: [skills/canslim-screener/tests/test_canslim_fixes.py:1-250]()

---

## Reference Documents

Located in `skills/canslim-screener/references/`:

| File | Purpose |
|------|---------|
| `canslim_methodology.md` | O'Neil's original criteria for all 7 components with historical examples |
| `scoring_system.md` | Exact scoring formulas and threshold tables for all components |
| `fmp_api_endpoints.md` | FMP endpoint specs, response field definitions, API budget tables |
| `interpretation_guide.md` | Portfolio sizing by rating, entry/exit rules, weakest-component risk analysis |

---

# Page: Dividend Screeners

# Dividend Screeners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py](skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py)
- [zip-packages/dividend-growth-pullback-screener.zip](zip-packages/dividend-growth-pullback-screener.zip)
- [zip-packages/value-dividend-screener.zip](zip-packages/value-dividend-screener.zip)

</details>



This page documents two income-focused stock screening skills: the **Value Dividend Screener** (`screen_dividend_stocks.py`) and the **Dividend Growth Pullback Screener** (`screen_dividend_growth_rsi.py`). Both are standalone skills that use the Financial Modeling Prep (FMP) API, with the growth pullback screener optionally using FINVIZ Elite as a pre-filter. For broader context on API key management and FMP endpoint patterns shared across skills, see [API Integrations](#1.2). For dividend portfolio management (hold/sell decisions, tax accounting), see the [Kanchi Dividend System](#5).

---

## Skill Overview

| Attribute | Value Dividend Screener | Dividend Growth Pullback Screener |
|---|---|---|
| Script | `screen_dividend_stocks.py` | `screen_dividend_growth_rsi.py` |
| Skill folder | `value-dividend-screener/` | `dividend-growth-pullback-screener/` |
| Focus | Value-priced dividend stocks | High-growth dividend stocks in RSI pullbacks |
| Primary API | FMP | FMP + optional FINVIZ Elite pre-screen |
| Key metric | Yield and valuation | 3-year dividend CAGR + RSI ≤ 40 |
| Output | JSON + Markdown | JSON + Markdown |

Sources: [zip-packages/value-dividend-screener.zip:1-117](), [zip-packages/dividend-growth-pullback-screener.zip:1-131]()

---

## Value Dividend Screener

The Value Dividend Screener (`screen_dividend_stocks.py`) identifies dividend-paying stocks trading at attractive valuations. It is a single-stage FMP-only screener oriented around yield, payout sustainability, and price value metrics.

### References

The skill bundles two reference documents used to inform its methodology:

- `value-dividend-screener/references/screening_methodology.md` — documents the value-oriented filter logic and threshold rationale.
- `value-dividend-screener/references/fmp_api_guide.md` — documents the FMP endpoints and response shapes used by the script.

Sources: [zip-packages/value-dividend-screener.zip:1-6]()

---

## Dividend Growth Pullback Screener

This screener targets a specific opportunity: high-quality dividend **growth** stocks (12%+ 3-year CAGR) that are temporarily oversold (RSI ≤ 40). The investment thesis is that a dividend growing at 15%/year becomes a 4% yielder in 6 years and a 9% yielder in 12 years, so buying during technical pullbacks improves the yield-on-cost basis.

### Two-Stage Pipeline

**Two-Stage Screening Pipeline**

```mermaid
flowchart TD
    A["CLI: screen_dividend_growth_rsi.py"] --> B{"--use-finviz?"}
    B -->|"Yes"| C["FINVIZClient.screen_stocks()"]
    B -->|"No"| D["FMPClient.screen_stocks()\nstock-screener endpoint"]
    C --> E["Set of ticker symbols\nfrom FINVIZ CSV export"]
    D --> F["List of dicts\nfrom FMP stock screener"]
    E --> G["FMPClient.get_quote_with_profile()\nper symbol"]
    F --> H["candidates list"]
    G --> H
    H --> I["Per-candidate loop:\nscreen_dividend_growth_pullbacks()"]
    I --> J["FMPClient.get_dividend_history()"]
    J --> K["StockAnalyzer.analyze_dividend_growth()\nCAGR + consistency + years"]
    K -->|"CAGR < min_div_growth"| L["Skip"]
    K -->|"CAGR >= min_div_growth"| M["FMPClient.get_historical_prices()"]
    M --> N["RSICalculator.calculate_rsi()"]
    N -->|"RSI > rsi_max"| L
    N -->|"RSI <= rsi_max"| O["Fetch: income_statement\nbalance_sheet\ncash_flow\nkey_metrics"]
    O --> P["StockAnalyzer.analyze_growth_metrics()\nStockAnalyzer.analyze_financial_health()"]
    P -->|"Negative growth or unhealthy"| L
    P --> Q["StockAnalyzer.calculate_payout_ratios()\nis_reit check"]
    Q --> R["StockAnalyzer.calculate_composite_score()"]
    R --> S["results list"]
    S --> T["generate_markdown_report()\nJSON dump to logs/"]
```

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:627-895]()

---

### Class Structure

**Code Entity Map**

```mermaid
classDiagram
    class FINVIZClient {
        +BASE_URL: str
        +api_key: str
        +screen_stocks() Set~str~
    }
    class FMPClient {
        +BASE_URL: str
        +api_key: str
        +rate_limit_reached: bool
        +retry_count: int
        +_get(endpoint, params) Optional~dict~
        +screen_stocks(min_market_cap, exchange) list~dict~
        +get_historical_prices(symbol, days) Optional~list~
        +get_dividend_history(symbol) Optional~dict~
        +get_income_statement(symbol, limit) Optional~list~
        +get_balance_sheet(symbol, limit) Optional~list~
        +get_cash_flow(symbol, limit) Optional~list~
        +get_key_metrics(symbol, limit) Optional~list~
        +get_company_profile(symbol) Optional~dict~
        +get_quote_with_profile(symbol) Optional~dict~
    }
    class RSICalculator {
        +calculate_rsi(prices, period) Optional~float~
    }
    class StockAnalyzer {
        +calculate_cagr(start, end, years) Optional~float~
        +analyze_dividend_growth(history) tuple
        +is_reit(stock_data) bool
        +calculate_ffo(cash_flows) Optional~float~
        +calculate_ffo_payout_ratio(cash_flows) Optional~float~
        +calculate_payout_ratios(income, cashflow, is_reit) dict
        +get_payout_ratio_from_metrics(key_metrics) Optional~float~
        +analyze_financial_health(balance_sheet) dict
        +analyze_growth_metrics(income_stmts) dict
        +calculate_composite_score(stock_data) float
    }
    FINVIZClient ..> FMPClient : "pre-screen symbols fed to"
    FMPClient --> StockAnalyzer : "data fed to"
    FMPClient --> RSICalculator : "prices fed to"
```

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:37-625]()

---

### Screening Criteria (Defaults)

| Parameter | CLI Flag | Default | Description |
|---|---|---|---|
| Minimum dividend yield | `--min-yield` | `1.5%` | Actual yield computed from historical dividends ÷ price |
| Minimum dividend CAGR | `--min-div-growth` | `12.0%` | 3-year dividend CAGR from `analyze_dividend_growth()` |
| RSI maximum | `--rsi-max` | `40.0` | 14-period RSI from `RSICalculator.calculate_rsi()` |
| Market cap minimum | (hardcoded) | `$2B` | Passed to `FMPClient.screen_stocks()` |
| Revenue growth | (hardcoded) | `≥ 0%` | 3-year revenue CAGR from `analyze_growth_metrics()` |
| EPS growth | (hardcoded) | `≥ 0%` | 3-year EPS CAGR from `analyze_growth_metrics()` |
| Debt-to-equity | (hardcoded) | `< 2.0` | From `analyze_financial_health()` |
| Current ratio | (hardcoded) | `> 1.0` | From `analyze_financial_health()` |

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:627-662]()

---

### FINVIZ Pre-Screen Filters

When `--use-finviz` is passed, `FINVIZClient.screen_stocks()` sends the following filter string to the FINVIZ Elite export endpoint before FMP analysis begins:

```
cap_midover,fa_div_0.5to3,fa_divgrowth_3yo10,fa_eps3years_o5,fa_sales3years_o5,geo_usa,ta_rsi_os40
```

| FINVIZ Filter Token | Meaning |
|---|---|
| `cap_midover` | Mid-cap or larger |
| `fa_div_0.5to3` | Dividend yield 0.5%–3% |
| `fa_divgrowth_3yo10` | 3-year dividend growth ≥ 10% |
| `fa_eps3years_o5` | 3-year EPS growth ≥ 5% |
| `fa_sales3years_o5` | 3-year sales growth ≥ 5% |
| `geo_usa` | US-listed stocks only |
| `ta_rsi_os40` | RSI < 40 |

The FINVIZ thresholds are intentionally looser than FMP thresholds (e.g., 10% dividend growth vs. 12%) to avoid false negatives in the pre-filter. FMP analysis then applies the strict thresholds.

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:46-108]()

---

### FMP API Endpoints

`FMPClient` calls the following endpoints (all under `https://financialmodelingprep.com/api/v3`):

| Method | Endpoint Pattern | Used For |
|---|---|---|
| `screen_stocks()` | `stock-screener` | Initial market-cap filtered universe |
| `get_quote_with_profile()` | `quote/{symbol}` + `profile/{symbol}` | Price and sector data (FINVIZ mode) |
| `get_dividend_history()` | `historical-price-full/stock_dividend/{symbol}` | Annual dividend aggregation |
| `get_historical_prices()` | `historical-price-full/{symbol}` | 30 days of closes for RSI |
| `get_income_statement()` | `income-statement/{symbol}` | Revenue, EPS, net income |
| `get_balance_sheet()` | `balance-sheet-statement/{symbol}` | Debt, equity, current assets/liabilities |
| `get_cash_flow()` | `cash-flow-statement/{symbol}` | Dividends paid, FCF |
| `get_key_metrics()` | `key-metrics/{symbol}` | P/E, P/B, ROE, payout ratio (fallback) |

Rate limiting: `_get()` sleeps 0.3 seconds between successful requests. On a 429 response, it waits 60 seconds and retries once. A second 429 sets `rate_limit_reached = True`, which causes the candidate loop to break and return partial results.

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:111-236]()

---

### Dividend Growth Analysis

`StockAnalyzer.analyze_dividend_growth()` consumes the `historical-price-full/stock_dividend/{symbol}` response:

1. Aggregates payments into annual totals keyed by year string.
2. Drops the current calendar year to avoid partial-year distortion.
3. Requires at least 4 complete years of data.
4. Takes the last 4 years to compute a **3-year CAGR** using `calculate_cagr()`.
5. Flags `dividend_consistent = True` if no year-over-year decrease exceeds 5%.
6. Counts consecutive years of growth from the most recent year backward (5% tolerance).

Returns: `(cagr, consistent, latest_annual_dividend, years_of_growth)`

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:293-350]()

---

### REIT Handling

`StockAnalyzer.is_reit()` checks `sector` for `"real estate"` and `industry` for `"reit"` (case-insensitive). When a stock is flagged as a REIT:

- `calculate_payout_ratios()` switches from net-income-based payout to `calculate_ffo_payout_ratio()`.
- FFO = Net Income + Depreciation & Amortization (from cash flow statement).
- The FCF payout ratio is computed identically for both REITs and non-REITs.

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:353-427]()

---

### Composite Score (0–100)

`StockAnalyzer.calculate_composite_score()` weights four components:

| Component | Weight | Key Input Fields |
|---|---|---|
| Dividend Growth | 40 pts + 5 consistency bonus | `dividend_cagr_3y`, `dividend_consistent` |
| Financial Quality | 30 pts | `roe` (12), `profit_margin` (10), `debt_to_equity` (8) |
| Technical Setup | 20 pts | `rsi` (lower = higher score) |
| Valuation | 10 pts | `pe_ratio` (5), `pb_ratio` (5) |

**Dividend Growth Tiers:**

| CAGR | Points |
|---|---|
| ≥ 20% | 40 |
| ≥ 15% | 35 |
| ≥ 12% | 30 |
| < 12% | 20 |

**RSI Tiers:**

| RSI | Points | Label |
|---|---|---|
| ≤ 25 | 20 | Extreme Oversold |
| ≤ 30 | 18 | Strong Oversold |
| ≤ 35 | 15 | Early Pullback |
| ≤ 40 | 12 | Oversold |
| > 40 | 5 | — |

Results are sorted descending by `composite_score` before output.

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:542-624]()

---

### CLI Interface

```
python3 screen_dividend_growth_rsi.py [OPTIONS]
```

| Argument | Type | Default | Notes |
|---|---|---|---|
| `--fmp-api-key` | str | `$FMP_API_KEY` | Required |
| `--finviz-api-key` | str | `$FINVIZ_API_KEY` | Required when `--use-finviz` |
| `--use-finviz` | flag | off | Enables two-stage mode |
| `--min-yield` | float | `1.5` | Minimum dividend yield % |
| `--min-div-growth` | float | `12.0` | Minimum 3-year CAGR % |
| `--rsi-max` | float | `40.0` | RSI upper bound |
| `--max-candidates` | int | None | FMP-only mode limit |

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:1117-1215]()

---

### Output Files

Both outputs are written to `logs/` at the project root:

| File | Contents |
|---|---|
| `logs/dividend_growth_pullback_results_{date}.json` | JSON with `metadata` (criteria, total_results, timestamp) and `stocks` array |
| `logs/dividend_growth_pullback_screening_{date}.md` | Markdown report with per-stock tables, RSI interpretation, 10-year dividend projection, entry strategy |

**JSON `stocks` array — per-record fields:**

| Field | Source |
|---|---|
| `symbol`, `company_name`, `sector` | FMP quote/profile |
| `market_cap`, `price` | FMP quote |
| `dividend_yield`, `annual_dividend`, `dividend_cagr_3y` | `analyze_dividend_growth()` |
| `dividend_consistent`, `dividend_years_of_growth` | `analyze_dividend_growth()` |
| `rsi` | `RSICalculator.calculate_rsi()` |
| `pe_ratio`, `pb_ratio`, `roe`, `profit_margin` | `key-metrics` endpoint |
| `revenue_cagr_3y`, `eps_cagr_3y` | `analyze_growth_metrics()` |
| `payout_ratio`, `fcf_payout_ratio`, `dividend_sustainable` | `calculate_payout_ratios()` |
| `debt_to_equity`, `current_ratio`, `financially_healthy` | `analyze_financial_health()` |
| `composite_score` | `calculate_composite_score()` |

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:855-895](), [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:1228-1262]()

---

### Markdown Report Structure

`generate_markdown_report()` emits a section per qualified stock containing:

- Header with symbol, company name, sector, market cap, price, composite score.
- **Dividend Growth Profile** table: yield, annual dividend, 3Y CAGR, consistency, payout ratio.
- **Technical Setup** table: RSI, entry timing suggestion, stop-loss suggestion.
- **Business Fundamentals** table: revenue CAGR, EPS CAGR, ROE, net profit margin.
- **Financial Health** table: D/E, current ratio.
- **Investment Thesis** block: 10-year dividend projection (Year 5 and Year 10 yield-on-cost at current CAGR), entry strategy, risk factors.

If no stocks qualify, the report includes market-condition reasoning and threshold relaxation suggestions.

Sources: [skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py:898-1114]()

---

### Reference Documents

The skill includes three reference documents in `dividend-growth-pullback-screener/references/`:

| File | Content |
|---|---|
| `dividend_growth_compounding.md` | Compounding math behind the high-CAGR low-yield thesis |
| `rsi_oversold_strategy.md` | RSI threshold justification and pullback timing methodology |
| `fmp_api_guide.md` | FMP endpoint reference specific to dividend and financial data |

Sources: [zip-packages/dividend-growth-pullback-screener.zip:2-65]()

---

# Page: Theme Detector

# Theme Detector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)
- [skills/theme-detector/references/theme_detection_methodology.md](skills/theme-detector/references/theme_detection_methodology.md)
- [skills/theme-detector/scripts/calculators/industry_ranker.py](skills/theme-detector/scripts/calculators/industry_ranker.py)
- [skills/theme-detector/scripts/calculators/lifecycle_calculator.py](skills/theme-detector/scripts/calculators/lifecycle_calculator.py)
- [skills/theme-detector/scripts/calculators/theme_classifier.py](skills/theme-detector/scripts/calculators/theme_classifier.py)
- [skills/theme-detector/scripts/calculators/theme_discoverer.py](skills/theme-detector/scripts/calculators/theme_discoverer.py)
- [skills/theme-detector/scripts/config_loader.py](skills/theme-detector/scripts/config_loader.py)
- [skills/theme-detector/scripts/default_theme_config.py](skills/theme-detector/scripts/default_theme_config.py)
- [skills/theme-detector/scripts/etf_scanner.py](skills/theme-detector/scripts/etf_scanner.py)
- [skills/theme-detector/scripts/finviz_performance_client.py](skills/theme-detector/scripts/finviz_performance_client.py)
- [skills/theme-detector/scripts/report_generator.py](skills/theme-detector/scripts/report_generator.py)
- [skills/theme-detector/scripts/representative_stock_selector.py](skills/theme-detector/scripts/representative_stock_selector.py)
- [skills/theme-detector/scripts/scorer.py](skills/theme-detector/scripts/scorer.py)
- [skills/theme-detector/scripts/tests/README.md](skills/theme-detector/scripts/tests/README.md)
- [skills/theme-detector/scripts/tests/test_config_loader.py](skills/theme-detector/scripts/tests/test_config_loader.py)
- [skills/theme-detector/scripts/tests/test_etf_scanner.py](skills/theme-detector/scripts/tests/test_etf_scanner.py)
- [skills/theme-detector/scripts/tests/test_report_generator.py](skills/theme-detector/scripts/tests/test_report_generator.py)
- [skills/theme-detector/scripts/tests/test_representative_stock_selector.py](skills/theme-detector/scripts/tests/test_representative_stock_selector.py)
- [skills/theme-detector/scripts/tests/test_theme_detector_e2e.py](skills/theme-detector/scripts/tests/test_theme_detector_e2e.py)
- [skills/theme-detector/scripts/tests/test_theme_discoverer.py](skills/theme-detector/scripts/tests/test_theme_discoverer.py)
- [skills/theme-detector/scripts/theme_detector.py](skills/theme-detector/scripts/theme_detector.py)
- [skills/theme-detector/scripts/themes.yaml](skills/theme-detector/scripts/themes.yaml)
- [skills/theme-detector/tests/__init__.py](skills/theme-detector/tests/__init__.py)
- [uv.lock](uv.lock)

</details>



The Theme Detector skill identifies leading and lagging macro-economic themes across the equity market by aggregating FINVIZ industry performance data, ETF volume signals, and sector uptrend ratios into a scored, ranked report. It covers the full pipeline from raw data acquisition through scoring and report generation.

For information on other screening skills (VCP, CANSLIM, Dividend), see pages [2.1](#2.1), [2.2](#2.2), and [2.3](#2.3). For market-level analysis skills that complement this output, see [3](#3).

---

## Architecture Overview

The skill is structured as a nine-step linear pipeline executed by the main orchestrator `theme_detector.py`. Heavy dependencies (pandas, numpy, yfinance, finvizfinance) are imported lazily inside `main()` so lightweight helpers can be tested without them.

**Pipeline Overview diagram**

```mermaid
flowchart TD
  A["CLI args (parse_args)"] --> B["load_themes_config\n(themes.yaml / fallback)"]
  B --> C["get_industry_performance\n(FinvizPerformanceClient)"]
  C --> D["rank_industries\n(industry_ranker)"]
  D --> E["classify_themes\n(theme_classifier)"]
  E --> E2["enrich_vertical_themes\ndeduplicate_themes"]
  E2 --> E3["discover_themes\n(optional --discover-themes)"]
  E3 --> F["RepresentativeStockSelector\n(optional --dynamic-stocks)"]
  F --> G["ETFScanner.batch_stock_metrics\n(FMP / yfinance)"]
  G --> H["ETFScanner.batch_etf_volume_ratios\n(FMP / yfinance)"]
  H --> I["fetch_sector_uptrend_data\n(uptrend_client)"]
  I --> J["score_theme loop\nheat + maturity + confidence"]
  J --> K["generate_json_report\ngenerate_markdown_report\n(report_generator)"]
  K --> L["save_reports to --output-dir"]
```

Sources: [skills/theme-detector/scripts/theme_detector.py:418-816]()

---

## CLI Interface

The entry point is `theme_detector.py` invoked via `python3 theme_detector.py`.

| Argument | Default | Description |
|---|---|---|
| `--fmp-api-key` | `$FMP_API_KEY` | FMP API key (enables FMP backend in ETFScanner) |
| `--finviz-api-key` | `$FINVIZ_API_KEY` | FINVIZ Elite key (enables elite screener mode) |
| `--finviz-mode` | auto-detected | `public` or `elite` |
| `--output-dir` | `reports/` | Directory for JSON and Markdown outputs |
| `--top` | `3` | Number of themes shown in detail sections |
| `--max-themes` | `10` | Total themes retained after priority sort |
| `--max-stocks-per-theme` | `10` | Stock list cap per theme |
| `--themes-config` | bundled | Path to custom `themes.yaml` |
| `--discover-themes` | off | Enable automatic theme discovery for unmatched industries |
| `--dynamic-stocks` | off | Enable `RepresentativeStockSelector` instead of static lists |
| `--dynamic-min-cap` | `small` | Min market cap filter: `micro`, `small`, `mid` |

The **data mode** (`determine_data_mode` in `scorer.py`) is derived from the combination of `fmp_available` and `finviz_elite` flags. It is stored in the report metadata and can affect scoring.

Sources: [skills/theme-detector/scripts/theme_detector.py:229-295](), [skills/theme-detector/scripts/scorer.py:1-80]()

---

## Data Acquisition Layer

### FinvizPerformanceClient

`finviz_performance_client.py` wraps `finvizfinance.group.performance` to fetch FINVIZ industry performance across six timeframes (1W, 1M, 3M, 6M, 1Y, YTD).

Key functions:

| Function | Role |
|---|---|
| `get_industry_performance()` | Fetches raw industry performance; returns list of dicts |
| `cap_outlier_performances(industries)` | Applies hard caps (e.g. ±30% for 1W, ±100% for 3M) to suppress corrupted data |

After fetching, `theme_detector.py` calls `_convert_perf_to_pct()` (converts finvizfinance's decimal fractions to percentages) and `_add_sector_info()` (maps each industry to a sector using the `INDUSTRY_TO_SECTOR` dict, which covers ~145 industries across 11 GICS sectors).

Sources: [skills/theme-detector/scripts/finviz_performance_client.py:1-100](), [skills/theme-detector/scripts/theme_detector.py:61-216](), [skills/theme-detector/scripts/theme_detector.py:460-474]()

### ETFScanner

`ETFScanner` in `etf_scanner.py` provides batch metrics for both stocks and ETFs. It prefers the FMP API and falls back to yfinance per-symbol when FMP data is missing.

**ETFScanner backend diagram**

```mermaid
flowchart LR
  subgraph "batch_stock_metrics(symbols)"
    SM1["_batch_stock_metrics_fmp\n(quote + historical)"] -- "FMP failure" --> SM2["_batch_stock_metrics_yfinance\n(yf.download)"]
  end
  subgraph "batch_etf_volume_ratios(symbols)"
    EV1["_batch_etf_volume_ratios_fmp\n(historical 60d)"] -- "FMP failure" --> EV2["_get_etf_volume_ratio_yfinance\n(6mo period)"]
  end
  subgraph "FMP endpoints (_FMP_ENDPOINTS)"
    FE1["stable/quote"] -- "fallback" --> FE2["api/v3/quote/SYMBOLS"]
    FH1["stable/historical-price-full"] -- "fallback" --> FH2["api/v3/historical-price-full/SYMBOLS"]
  end
  SM1 --> FE1
  EV1 --> FH1
```

Computed stock metrics per symbol:

| Field | Source |
|---|---|
| `rsi_14` | 14-period RSI from 20 daily closes (FMP) or 1y closes (yfinance) |
| `dist_from_52w_high` | `(yearHigh - price) / yearHigh` from FMP quote |
| `dist_from_52w_low` | `(price - yearLow) / price` from FMP quote |
| `pe_ratio` | FMP quote `pe` field |

ETF volume metrics per symbol: `vol_20d`, `vol_60d`, `vol_ratio` (20d avg / 60d avg volume).

The scanner exposes `backend_stats()` returning both flat and nested (`stock.*`, `etf.*`) call/failure counts, recorded in `metadata["data_sources"]["scanner_backend"]`.

Symbol normalization: `_normalize_symbol_for_fmp()` converts `BRK-B` → `BRK.B`. Cache key is always the normalized form; result is mapped back to the original symbol.

Sources: [skills/theme-detector/scripts/etf_scanner.py:77-560]()

### RepresentativeStockSelector

`representative_stock_selector.py` implements `RepresentativeStockSelector`, which selects theme stocks via a four-source fallback chain. Activated only when `--dynamic-stocks` is passed.

```mermaid
flowchart TD
  A["select_stocks(theme, max_stocks)"] --> B{"FINVIZ Elite\navailable?"}
  B -- "yes" --> C["_query_finviz_elite\n(CSV export endpoint)"]
  B -- "no" --> D["_query_finviz_public\n(finvizfinance Overview)"]
  C -- "failure / disabled" --> D
  D -- "failure / disabled" --> E["_query_fmp_etf_holdings\n(FMP /etf/holder endpoint)"]
  E -- "failure / disabled" --> F["static_stocks from config"]
  F --> G["return stock_details list"]
```

Each source has a `_SourceState` that tracks consecutive failures. After `_MAX_CONSECUTIVE_FAILURES` (3) failures, the source is disabled for that run. `status` on the selector reports `ok`, `degraded`, or `failed`.

Each returned `stock_detail` dict includes `symbol`, `source` (`finviz_elite`, `finviz_public`, `etf_holdings`, or `static`), `market_cap`, `matched_industries`, `reasons`, and `composite_score`.

Sources: [skills/theme-detector/scripts/representative_stock_selector.py:1-100](), [skills/theme-detector/scripts/theme_detector.py:530-573]()

### Uptrend Client

`uptrend_client.py` (referenced in `theme_detector.py` imports) fetches Monty's sector uptrend ratio CSV from GitHub. It provides per-sector `ratio`, `ma_10`, `slope`, `trend`, and `latest_date`. `is_data_stale()` checks if the latest date is more than 2 business days old.

Sources: [skills/theme-detector/scripts/theme_detector.py:425-641]()

---

## Theme Configuration

### themes.yaml

`themes.yaml` is the primary configuration file for cross-sector theme definitions. It is loaded by `config_loader.py` via `load_themes_config()`.

```yaml
cross_sector_min_matches: 2
vertical_min_industries: 3

cross_sector:
  - theme_name: "AI & Semiconductors"
    matching_keywords:
      - Semiconductors
      - Software - Application
      ...
    proxy_etfs: [SMH, SOXX, AIQ, BOTZ]
    static_stocks: [NVDA, AVGO, AMD, ...]
    etf_count: 8
```

The `etf_count` field is extracted into a separate `etf_catalog` dict by `_extract_etf_catalog()` and stripped from the config before it reaches `classify_themes()`. This count feeds the `etf_proliferation_score` in lifecycle maturity.

### config_loader.py

`load_themes_config(yaml_path)` loads with a three-tier fallback:

1. Explicit `yaml_path` (fail-fast on error)
2. Bundled `themes.yaml` (same directory as the module)
3. Inline `DEFAULT_THEMES_CONFIG` and `ETF_CATALOG` from `default_theme_config.py`

**config_loader data flow diagram**

```mermaid
flowchart TD
  A["load_themes_config(yaml_path)"] --> B{"yaml_path\nprovided?"}
  B -- "yes" --> C["_load_yaml(yaml_path)\nfail-fast"]
  B -- "no" --> D["_get_bundled_yaml_path()\nthemes.yaml"]
  D --> E{"Parse OK?"}
  E -- "yes" --> F["_extract_etf_catalog\n_strip_etf_count"]
  E -- "no (any error)" --> G["DEFAULT_THEMES_CONFIG\nETF_CATALOG\n(default_theme_config.py)"]
  C --> F
  F --> H["return (themes_config, etf_catalog)"]
  G --> H
```

Sources: [skills/theme-detector/scripts/config_loader.py:1-140](), [skills/theme-detector/scripts/themes.yaml:1-60](), [skills/theme-detector/scripts/default_theme_config.py:1-30]()

---

## Processing Pipeline

### Step 1 – Industry Ranking

`rank_industries(industries)` in `calculators/industry_ranker.py` computes a `weighted_return` for each industry using fixed timeframe weights, then derives a `momentum_score` via sigmoid, and assigns a `direction` label.

**Timeframe weights:**

| Timeframe | Weight |
|---|---|
| 1W (`perf_1w`) | 10% |
| 1M (`perf_1m`) | 25% |
| 3M (`perf_3m`) | 35% |
| 6M (`perf_6m`) | 30% |

**Sigmoid formula** (from `momentum_strength_score`):

```
score = 100 / (1 + exp(-0.15 × (|weighted_return| − 5.0)))
```

This produces a direction-neutral 0–100 score with midpoint at |5%| weighted return.

Direction assignment: the top half of ranked industries get `direction = "bullish"` (leading); the bottom half get `direction = "bearish"` (lagging). Direction is **relative**, not absolute — a lagging industry can still have positive returns.

`get_top_bottom_industries(ranked, n=15)` returns the top 15 and bottom 15 for display in the report.

Sources: [skills/theme-detector/scripts/calculators/industry_ranker.py:1-80]()

### Step 2 – Theme Classification

`classify_themes(ranked_industries, themes_config, top_n=30)` in `calculators/theme_classifier.py` produces two types of themes.

**Classification diagram**

```mermaid
flowchart TD
  A["classify_themes(ranked, themes_config)"] --> B["Build active_set\ntop_n + bottom_n ranked industries"]
  B --> C["Cross-sector matching\nfor each theme_def in cross_sector"]
  C --> C1{"keywords matched\n>= cross_sector_min_matches?"}
  C1 -- "yes" --> C2["Append theme\ntheme_origin=seed\nname_confidence=high"]
  B --> D["Vertical detection\ngroup industries by sector"]
  D --> D1{">= vertical_min_industries\nin top_n or bottom_n?"}
  D1 -- "yes" --> D2["Append sector theme\ntheme_origin=vertical\nname_confidence=high"]
  C2 --> E["themes list"]
  D2 --> E
```

**Cross-sector themes** match industries by exact `matching_keywords` strings from `themes.yaml`. At least `cross_sector_min_matches` (default 2) must match from the active set.

**Vertical themes** detect when `vertical_min_industries` (default 3) or more industries from the same sector appear in the top N or bottom N. The theme name is auto-generated as `"{Sector} Sector Concentration"`.

After initial classification:

- `enrich_vertical_themes(themes)` adds ETFs and stocks to vertical themes: first tries inheriting from an overlapping seed theme (≥50% industry overlap), then falls back to `SECTOR_ETFS` mapping.
- `deduplicate_themes(themes)` removes themes whose industry sets substantially overlap.

Sources: [skills/theme-detector/scripts/calculators/theme_classifier.py:1-310]()

### Step 3 – Theme Discovery (optional)

When `--discover-themes` is set, `discover_themes(ranked, matched_names, existing_themes, top_n=30)` in `calculators/theme_discoverer.py` clusters unmatched industries.

**Algorithm:**

1. Extract unmatched industries from top N (bullish) and bottom N (bearish).
2. Sort each group by `weighted_return`.
3. Cluster adjacent industries where **both** conditions hold:
   - `weighted_return` gap ≤ `_GAP_THRESHOLD_PCT` (3.0%)
   - Normalized Euclidean distance of `[perf_1w, perf_1m, perf_3m]` vector ≤ `_VECTOR_THRESHOLD` (0.5)
4. Discard clusters smaller than `_MIN_CLUSTER_SIZE` (2).
5. Skip clusters that overlap significantly with existing themes (Jaccard ≥ 0.5 or overlap coefficient ≥ 0.5).
6. Auto-name clusters from top-frequency non-stop-word tokens in industry names.

Discovered themes get `theme_origin = "discovered"` and `name_confidence = "medium"`. Their `proxy_etfs` is always `[]`.

Sources: [skills/theme-detector/scripts/calculators/theme_discoverer.py:1-290]()

### Step 4 – Theme Priority and Limiting

Before proceeding to scoring, themes are sorted by a composite priority:

```python
priority = min(n_industries / 10, 1.0) * 0.5 + min(avg_strength / 30, 1.0) * 0.5
```

Only `--max-themes` (default 10) themes are retained.

Sources: [skills/theme-detector/scripts/theme_detector.py:513-523]()

---

## Scoring

Each retained theme is scored across three independent dimensions: **Heat**, **Lifecycle Maturity**, and **Confidence**.

### Theme Heat (0–100)

Computed by `calculate_theme_heat(momentum, volume, uptrend, breadth)` in `calculators/heat_calculator.py`.

| Sub-score | Function | Weight | Data source |
|---|---|---|---|
| Momentum strength | `momentum_strength_score(weighted_return)` | 35% | FINVIZ industry perf |
| Volume intensity | `volume_intensity_score(vol_20d, vol_60d)` | 20% | ETF volume ratios |
| Uptrend signal | `uptrend_signal_score(sector_data, is_bearish)` | 25% | Uptrend client CSV |
| Breadth signal | `breadth_signal_score(ratio, industry_count)` | 20% | Matching industries direction ratio |

When a sub-score source is unavailable (e.g. no ETF data), its value defaults to 50 (neutral).

Heat is labeled by `get_heat_label()` in `scorer.py`:

| Score | Label |
|---|---|
| ≥ 80 | Hot |
| ≥ 60 | Warm |
| ≥ 40 | Neutral |
| ≥ 20 | Cool |
| < 20 | Cold |

Sources: [skills/theme-detector/scripts/theme_detector.py:655-693](), [skills/theme-detector/scripts/scorer.py:15-60]()

### Lifecycle Maturity (0–100)

Computed by `calculate_lifecycle_maturity(duration, extremity, price_extreme, valuation, etf_prolif)` in `calculators/lifecycle_calculator.py`.

| Sub-score | Function | Weight | Description |
|---|---|---|---|
| Duration | `estimate_duration_score(perf_1m, perf_3m, perf_6m, perf_1y, is_bearish)` | 25% | Active trend horizons; 25 pts each |
| Extremity clustering | `extremity_clustering_score(stock_metrics, is_bearish)` | 25% | % stocks near 52w extreme |
| Price extreme saturation | `price_extreme_saturation_score(stock_metrics, is_bearish)` | 25% | % stocks within 5% of 52w extreme |
| Valuation premium | `valuation_premium_score(stock_metrics)` | 15% | Avg PE relative to ~20 baseline |
| ETF proliferation | `etf_proliferation_score(etf_count)` | 10% | Number of thematic ETFs |

Maturity maps to a lifecycle stage via `classify_stage(maturity)`:

| Maturity | Stage |
|---|---|
| 0–20 | Emerging |
| 20–40 | Accelerating |
| 40–60 | Trending |
| 60–80 | Mature |
| 80–100 | Exhausting |

When no stock metrics are available for a theme, `lifecycle_data_quality = "insufficient"` is recorded and maturity sub-scores rely on defaults.

Sources: [skills/theme-detector/scripts/calculators/lifecycle_calculator.py:1-150](), [skills/theme-detector/scripts/theme_detector.py:695-738]()

### Confidence

`calculate_confidence(quant_confirmed, breadth_confirmed, narrative_confirmed, stale_data)` in `scorer.py` returns `"Low"`, `"Medium"`, or `"High"`.

| Condition | Effect |
|---|---|
| `momentum > 50` | `quant_confirmed = True` |
| `uptrend > 55` | `breadth_confirmed = True` |
| `narrative_confirmed` | Always `False` from script |
| `stale_data` | Penalty applied |

`narrative_confirmed` is hard-coded to `False` in the script. Maximum script-generated confidence is `"Medium"`. After Claude performs WebSearch narrative confirmation, confidence can reach `"High"`.

Sources: [skills/theme-detector/scripts/scorer.py:1-80](), [skills/theme-detector/scripts/theme_detector.py:741-756]()

### Scoring Summary

**Scoring architecture diagram**

```mermaid
flowchart LR
  subgraph "heat_calculator.py"
    MS["momentum_strength_score"] --> CH["calculate_theme_heat"]
    VS["volume_intensity_score"] --> CH
    US["uptrend_signal_score"] --> CH
    BS["breadth_signal_score"] --> CH
  end
  subgraph "lifecycle_calculator.py"
    DS["estimate_duration_score"] --> CM["calculate_lifecycle_maturity"]
    ES["extremity_clustering_score"] --> CM
    PS["price_extreme_saturation_score"] --> CM
    VL["valuation_premium_score"] --> CM
    EP["etf_proliferation_score"] --> CM
    CM --> CS["classify_stage"]
  end
  subgraph "scorer.py"
    CC["calculate_confidence"] --> ST["score_theme"]
    DM["determine_data_mode"] --> ST
    CH --> ST
    CS --> ST
  end
```

Sources: [skills/theme-detector/scripts/theme_detector.py:648-784]()

---

## Report Outputs

`report_generator.py` produces both formats via `generate_json_report()` and `generate_markdown_report()`.

### JSON Structure

```
{
  "report_type": "theme_detector",
  "generated_at": "...",
  "metadata": { data_mode, finviz_mode, fmp_available, data_sources: {...} },
  "summary": { total_themes, bullish_count, bearish_count, top_bullish, top_bearish },
  "themes": {
    "all": [...],
    "bullish": [...],   // sorted by heat desc
    "bearish": [...]    // sorted by heat desc
  },
  "industry_rankings": { "top": [...], "bottom": [...] },
  "sector_uptrend": { sector_name: { ratio, ma_10, slope, trend, latest_date } },
  "data_quality": { "status": "ok"|"warning", "flags": [...] }
}
```

Each theme object in the JSON contains: `name`, `direction`, `heat`, `maturity`, `stage`, `confidence`, `heat_label`, `heat_breakdown`, `maturity_breakdown`, `lifecycle_data_quality`, `representative_stocks`, `stock_details`, `proxy_etfs`, `industries`, `sector_weights`, `theme_origin`, `name_confidence`.

### Markdown Sections

| Section | Content |
|---|---|
| 1. Theme Dashboard | All-themes table with heat bar, origin, direction (LEAD/LAG), maturity, stage, confidence |
| 2. Leading Themes | Detailed breakdown for top N bullish themes (heat, maturity, breakdowns, stocks, ETFs) |
| 3. Lagging Themes | Same detail for top N bearish themes |
| 4. All Themes Summary | Compact ranked table with industry list |
| 5. Industry Rankings | Top 15 and Bottom 15 industries by momentum score |
| 6. Sector Uptrend Ratios | Per-sector ratio, 10MA, slope, trend, date |
| 7. Methodology & Data Quality | Scoring methodology notes, direction definition note, data quality flags |

Direction is displayed as **LEAD** (bullish) and **LAG** (bearish) rather than BULL/BEAR, because the classification is relative rank within the industry universe, not absolute return.

Stock source labels in Markdown:

| Source | Label |
|---|---|
| `finviz_elite` | `[Fe]` |
| `finviz_public` | `[Fp]` |
| `etf_holdings` | `[E]` |
| `static` | `[S]` |

Files are saved as `theme_detector_{YYYY-MM-DD_HHMMSS}.json` and `.md` in the output directory.

Sources: [skills/theme-detector/scripts/report_generator.py:14-413]()

---

## Data Quality Flags

`_assess_data_quality()` in `report_generator.py` checks multiple conditions and populates the `data_quality.flags` list:

- No themes detected (FINVIZ connectivity issue)
- Missing industry rankings
- Sector uptrend data unavailable or stale (> 3 days old)
- FMP API failure rate > 20% (stock or ETF context)
- yfinance fallback usage count

When FMP failure rate is ≥ 40%, an additional note explains the dual-endpoint fallback pattern (stable → v3), which typically causes ~50% call counts without proportional data loss.

Sources: [skills/theme-detector/scripts/report_generator.py:336-412]()

---

## Testing

Theme detector tests are run in isolation (due to module name collision rules described in [1.3](#1.3)) via:

```
python -m pytest skills/theme-detector/scripts/tests/ -v
```

This test job runs with `continue-on-error: true` in CI due to 27 pre-existing failures unrelated to core functionality.

Test modules:

| File | Coverage |
|---|---|
| `test_industry_ranker.py` | `rank_industries`, `momentum_strength_score` |
| `test_theme_classifier.py` | `classify_themes`, vertical/cross-sector logic |
| `test_heat_calculator.py` | All heat sub-scores and `calculate_theme_heat` |
| `test_lifecycle_calculator.py` | Maturity sub-scores and `classify_stage` |
| `test_scorer.py` | `score_theme`, `calculate_confidence`, `determine_data_mode` |
| `test_report_generator.py` | JSON/Markdown structure, stock source labels, data quality flags |
| `test_etf_scanner.py` | FMP endpoint fallback, symbol normalization, caching, batching |
| `test_theme_discoverer.py` | Clustering, distance, auto-naming, deduplication |
| `test_representative_stock_selector.py` | Fallback chain, circuit breaker, market cap parsing |
| `test_config_loader.py` | YAML load, validation, ETF catalog, fallback |
| `test_theme_detector_e2e.py` | Full pipeline with mocked I/O |

Sources: [skills/theme-detector/scripts/tests/README.md:1-20](), [.github/workflows/ci.yml:129-138]()

---

# Page: Earnings Trade Analyzer

# Earnings Trade Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/earnings-trade-analyzer/SKILL.md](skills/earnings-trade-analyzer/SKILL.md)
- [skills/earnings-trade-analyzer/references/scoring_methodology.md](skills/earnings-trade-analyzer/references/scoring_methodology.md)
- [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py](skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py)
- [skills/earnings-trade-analyzer/scripts/calculators/__init__.py](skills/earnings-trade-analyzer/scripts/calculators/__init__.py)
- [skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/pre_earnings_trend_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/pre_earnings_trend_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/volume_trend_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/volume_trend_calculator.py)
- [skills/earnings-trade-analyzer/scripts/report_generator.py](skills/earnings-trade-analyzer/scripts/report_generator.py)
- [skills/earnings-trade-analyzer/scripts/scorer.py](skills/earnings-trade-analyzer/scripts/scorer.py)

</details>



This page documents the Earnings Trade Analyzer skill, which screens recent earnings announcements and scores each stock using a 5-factor weighted system to identify post-earnings momentum candidates. It covers the 4-phase execution pipeline, all five calculator modules, the composite scorer, the FMP API client integration, the entry quality filter, and the JSON and Markdown report outputs.

For general context on how skills are structured and deployed, see [Skill System Architecture](#1.1). For information on the FMP API key configuration shared across skills, see [API Integrations](#1.2). For a comparison of all stock screening skills, see [Stock Screening Skills](#2).

---

## Overview

The skill is located at `skills/earnings-trade-analyzer/`. Its entry point is `scripts/analyze_earnings_trades.py`. Given a lookback window (default: 2 days), it fetches all companies that reported earnings in that window, filters by market cap and US exchange, retrieves 250 days of historical price data per stock, and scores each stock across 5 factors. Results are sorted by composite score and written to timestamped JSON and Markdown files.

The theoretical basis for the scoring weights is Post-Earnings Announcement Drift (PEAD): stocks that gap up on earnings while exhibiting prior momentum and institutional volume accumulation tend to continue drifting higher.

Sources: [skills/earnings-trade-analyzer/SKILL.md:1-78](), [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:1-26]()

---

## 4-Phase Execution Pipeline

**Pipeline overview: `analyze_earnings_trades.py` phases**

```mermaid
flowchart TD
    P1["Phase 1\nFetch earnings calendar\nFetch company profiles\nFilter by market cap + US exchange"]
    P15["Phase 1.5\nBudget check\nTrim candidates by market cap\nif API calls would be exceeded"]
    P2["Phase 2\nFetch 250 days of daily prices\nper candidate via get_historical_prices"]
    P3["Phase 3\nScore 5 factors per stock\ncalculate_composite_score\nApply min_gap filter\nOptional apply_entry_filter"]
    P4["Phase 4\ngenerate_json_report\ngenerate_markdown_report"]

    P1 --> P15 --> P2 --> P3 --> P4
```

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:118-393]()

### Phase 1: Earnings Calendar and Filtering

`FMPClient.get_earnings_calendar(from_date, to_date)` retrieves all earnings announcements in the lookback window. `FMPClient.get_company_profiles(symbols)` fetches profile data in batch.

Candidates are retained only when:
- `mktCap >= --min-market-cap` (default: $500M)
- `exchangeShortName` is in `FMPClient.US_EXCHANGES`

Duplicates by symbol are removed, keeping the first occurrence.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:168-239]()

### Phase 1.5: API Budget Check

The script tracks `client.api_calls_made` against `--max-api-calls` (default: 200). Each candidate requires one historical price call. If `len(candidates) > remaining_calls`, the list is trimmed to the top candidates by market cap (descending) to fit within budget.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:247-266]()

### Phase 2: Historical Price Fetch

For each candidate, `FMPClient.get_historical_prices(symbol, days=250)` is called. Stocks with fewer than 50 days of data are skipped. The `ApiCallBudgetExceeded` exception halts further fetches and the script proceeds with results collected so far.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:269-296]()

### Phase 3: Scoring

`analyze_stock(daily_prices, earnings_date, timing)` runs all five calculators and `calculate_composite_score`. The `--min-gap` filter is applied per stock. If `--apply-entry-filter` is set, `apply_entry_filter(results)` runs after all stocks are scored.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:58-115](), [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:297-343]()

### Phase 4: Report Generation

`generate_json_report` and `generate_markdown_report` write timestamped files to `--output-dir`. The timestamp format is `YYYY-MM-DD_HHMMSS`.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:362-391]()

---

## CLI Interface

`analyze_earnings_trades.py` is the sole entry point.

| Argument | Default | Description |
|---|---|---|
| `--api-key` | `FMP_API_KEY` env | FMP API key |
| `--lookback-days` | `2` | Days back to search for earnings |
| `--min-market-cap` | `500000000` | Minimum market cap in dollars |
| `--min-gap` | `0` | Minimum absolute gap % to include |
| `--max-api-calls` | `200` | Hard cap on FMP API calls |
| `--apply-entry-filter` | off | Enable entry quality filter |
| `--top` | `20` | Number of top results to include in reports |
| `--output-dir` | `reports/` | Directory for output files |

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:119-153]()

---

## 5-Factor Scoring System

Each stock is scored across five independent factors. A raw score (0–100) is computed for each factor; the composite is a weighted sum.

**Composite score formula** (from `scorer.py`):

```
composite_score = (gap_score × 0.25)
                + (trend_score × 0.30)
                + (volume_score × 0.20)
                + (ma200_score × 0.15)
                + (ma50_score × 0.10)
```

**Factor-to-module mapping**

```mermaid
flowchart LR
    AP["analyze_stock()"]

    AP --> GC["calculate_gap()\ngap_size_calculator.py\nWeight: 25%"]
    AP --> TC["calculate_pre_earnings_trend()\npre_earnings_trend_calculator.py\nWeight: 30%"]
    AP --> VC["calculate_volume_trend()\nvolume_trend_calculator.py\nWeight: 20%"]
    AP --> M2["calculate_ma200_position()\nma200_calculator.py\nWeight: 15%"]
    AP --> M5["calculate_ma50_position()\nma50_calculator.py\nWeight: 10%"]

    GC --> CS["calculate_composite_score()\nscorer.py"]
    TC --> CS
    VC --> CS
    M2 --> CS
    M5 --> CS
```

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:58-90](), [skills/earnings-trade-analyzer/scripts/scorer.py:22-28]()

### Factor 1: Gap Size (25%)

Module: `calculators/gap_size_calculator.py`, function `calculate_gap`.

The gap direction depends on the earnings timing field normalized by `normalize_timing()`:

| `timing` value | Gap formula |
|---|---|
| `bmo` | `(open[earnings_date] / close[prev_day]) - 1` |
| `amc` or `unknown` | `(open[next_day] / close[earnings_date]) - 1` |

In the most-recent-first price list, "previous day" is at `earnings_idx + 1` and "next day" is at `earnings_idx - 1`.

| Absolute Gap | Score |
|---|---|
| ≥ 10% | 100 |
| ≥ 7% | 85 |
| ≥ 5% | 70 |
| ≥ 3% | 55 |
| ≥ 1% | 35 |
| < 1% | 15 |

Sources: [skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py:1-152]()

### Factor 2: Pre-Earnings Trend (30%)

Module: `calculators/pre_earnings_trend_calculator.py`, function `calculate_pre_earnings_trend`.

Calculates the 20-trading-day return ending at the earnings date close:

```
return_20d_pct = (close[earnings_idx] / close[earnings_idx + 20]) - 1
```

This is the highest-weighted factor because prior price momentum is considered the strongest predictor of post-earnings continuation.

| 20-Day Return | Score |
|---|---|
| ≥ 15% | 100 |
| ≥ 10% | 85 |
| ≥ 5% | 70 |
| ≥ 0% | 50 |
| ≥ -5% | 30 |
| < -5% | 15 |

Sources: [skills/earnings-trade-analyzer/scripts/calculators/pre_earnings_trend_calculator.py:1-110]()

### Factor 3: Volume Trend (20%)

Module: `calculators/volume_trend_calculator.py`, function `calculate_volume_trend`.

Computes the ratio of the 20-day average volume to the 60-day average volume, both measured starting from `earnings_idx` in the most-recent-first list. A ratio above 1.0 indicates elevated institutional activity around the earnings event.

| Volume Ratio (20d/60d) | Score |
|---|---|
| ≥ 2.0x | 100 |
| ≥ 1.5x | 80 |
| ≥ 1.2x | 60 |
| ≥ 1.0x | 40 |
| < 1.0x | 20 |

A minimum of 5 days is required for the 20-day window and 20 days for the 60-day window; otherwise a `warning` key is populated and score is 0.

Sources: [skills/earnings-trade-analyzer/scripts/calculators/volume_trend_calculator.py:1-132]()

### Factor 4: MA200 Position (15%)

Module: `calculators/ma200_calculator.py`, function `calculate_ma200_position`.

Computes SMA200 from the first 200 close prices in the most-recent-first list (i.e., the 200 most recent closes). Returns a `distance_pct` representing how far the current price is above or below the SMA200.

Requires ≥ 200 days of data; otherwise score is 0 with a warning.

| Distance from SMA200 | Score |
|---|---|
| ≥ 20% | 100 |
| ≥ 10% | 85 |
| ≥ 5% | 70 |
| ≥ 0% | 55 |
| ≥ -5% | 35 |
| < -5% | 15 |

Sources: [skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py:1-91]()

### Factor 5: MA50 Position (10%)

Module: `calculators/ma50_calculator.py`, function `calculate_ma50_position`.

Same structure as the MA200 calculator but uses 50 close prices. Requires ≥ 50 days of data.

| Distance from SMA50 | Score |
|---|---|
| ≥ 10% | 100 |
| ≥ 5% | 80 |
| ≥ 0% | 60 |
| ≥ -5% | 35 |
| < -5% | 15 |

Sources: [skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py:1-87]()

---

## Composite Scorer

Module: `scripts/scorer.py`, function `calculate_composite_score`.

Inputs: five raw scores (0–100). Output: a dict containing:

| Field | Type | Description |
|---|---|---|
| `composite_score` | `float` | Weighted sum, rounded to 1 decimal |
| `grade` | `str` | `A`, `B`, `C`, or `D` |
| `grade_description` | `str` | Short description of the grade |
| `guidance` | `str` | Actionable text for the grade |
| `weakest_component` | `str` | Name of the lowest-scoring factor |
| `strongest_component` | `str` | Name of the highest-scoring factor |
| `component_breakdown` | `dict` | Per-factor score, weight, and weighted score |

### Grade Thresholds

| Grade | Score Range | Description |
|---|---|---|
| A | 85–100 | Strong earnings reaction with institutional accumulation |
| B | 70–84 | Good earnings reaction worth monitoring |
| C | 55–69 | Mixed signals, use caution |
| D | 0–54 | Weak setup, avoid |

`GRADE_THRESHOLDS` and `GRADE_GUIDANCE` are defined as module-level constants in `scorer.py` at [skills/earnings-trade-analyzer/scripts/scorer.py:30-42]().

Sources: [skills/earnings-trade-analyzer/scripts/scorer.py:45-122]()

---

## Entry Quality Filter

`apply_entry_filter(results)` in `analyze_earnings_trades.py` is activated by `--apply-entry-filter`. It runs after all stocks are scored and applies two exclusion rules derived from backtest analysis:

| Rule | Condition | Reason |
|---|---|---|
| Low-price exclusion | `current_price < $30` | Win rate 40.6% for $10–$30 range vs. 54.5% baseline |
| High-gap paradox | `abs(gap_pct) >= 10% AND composite_score >= 85` | Win rate 33.3% — gap exhaustion pattern |

Note: the `SKILL.md` documentation describes Rule 1 as `< $10` (penny stock exclusion), but the actual code threshold is `< $30` as determined by backtest analysis.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:93-115]()

---

## FMP Client Integration

The script uses `FMPClient` (from `scripts/fmp_client.py`) as the sole data source. Three endpoints are called:

| Method | FMP Endpoint | Usage |
|---|---|---|
| `get_earnings_calendar(from_date, to_date)` | Earnings Calendar | Phase 1: retrieve announced tickers |
| `get_company_profiles(symbols)` | Company Profiles (batch) | Phase 1: market cap + exchange filter |
| `get_historical_prices(symbol, days=250)` | Historical Daily Prices | Phase 2: price/volume data for scoring |

`FMPClient` tracks `api_calls_made` against a configurable `max_api_calls` ceiling and raises `ApiCallBudgetExceeded` when the ceiling is reached.

`FMPClient.US_EXCHANGES` is a class-level constant used to restrict candidates to US-listed stocks.

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:40-41](), [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:156-161](), [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:176-200](), [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:281]()

---

## Data Flow Through the System

**End-to-end data flow: API → calculators → reports**

```mermaid
flowchart TD
    FMPAPI["FMP API"]

    FMPAPI -->|"get_earnings_calendar"| EC["earnings list\n(symbol, date, time)"]
    FMPAPI -->|"get_company_profiles"| PRO["profiles\n(mktCap, exchangeShortName)"]
    FMPAPI -->|"get_historical_prices\n(250 days)"| HP["daily_prices\n(date, open, close, volume)"]

    EC --> FILT["Market cap + US exchange filter\nDedup by symbol"]
    PRO --> FILT
    FILT --> BUDGET["Budget check\nTrim by market cap"]
    BUDGET --> HP

    HP --> GC["calculate_gap"]
    HP --> TC["calculate_pre_earnings_trend"]
    HP --> VC["calculate_volume_trend"]
    HP --> M2["calculate_ma200_position"]
    HP --> M5["calculate_ma50_position"]

    GC --> SC["calculate_composite_score\ngrade + guidance + breakdown"]
    TC --> SC
    VC --> SC
    M2 --> SC
    M5 --> SC

    SC --> EF["apply_entry_filter\n(optional)"]
    EF --> SORT["Sort by composite_score DESC\nTop N selection"]
    SORT --> JR["generate_json_report\nearnings_trade_analyzer_TIMESTAMP.json"]
    SORT --> MR["generate_markdown_report\nearnings_trade_analyzer_TIMESTAMP.md"]
```

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:118-393]()

---

## Report Outputs

Both reports are written to `--output-dir` with the filename pattern `earnings_trade_analyzer_YYYY-MM-DD_HHMMSS.{json,md}`.

### JSON Report

Generated by `generate_json_report` in `scripts/report_generator.py`. Schema version is `"1.0"`.

Top-level structure:

| Field | Description |
|---|---|
| `schema_version` | Always `"1.0"` |
| `metadata` | Run parameters: `generated_at`, `lookback_days`, `min_market_cap`, `min_gap`, `entry_filter_applied`, `api_stats` |
| `results` | Array of top-N stock objects with symbol, score, grade, components |
| `summary` | Counts by grade: `grade_a`, `grade_b`, `grade_c`, `grade_d`, `total` |
| `sector_distribution` | Sector → count map across all screened stocks |

Each entry in `results` includes the full `components` dict with the raw output from each calculator (gap, pre-earnings trend, volume trend, MA200, MA50).

Sources: [skills/earnings-trade-analyzer/scripts/report_generator.py:59-117]()

### Markdown Report

Generated by `generate_markdown_report` in `scripts/report_generator.py`. Contains four sections:

1. **Header** — generation timestamp, lookback window, total screened count
2. **Summary table** — grade counts (A/B/C/D and total)
3. **Top Results table** — rank, symbol, grade, score, gap%, trend%, volume ratio, MA200 distance, MA50 distance, market cap
4. **Grade A & B Details** — one card per qualifying stock with earnings date, timing, gap, sector, strongest/weakest factor, guidance text, and a per-component score breakdown table
5. **Sector Distribution** — sector frequency table across all results

Sources: [skills/earnings-trade-analyzer/scripts/report_generator.py:120-268]()

---

## Module Reference

**Module dependency map: all scripts**

```mermaid
flowchart LR
    MAIN["analyze_earnings_trades.py\nmain()"]

    MAIN --> FMP["fmp_client.py\nFMPClient\nApiCallBudgetExceeded"]
    MAIN --> RG["report_generator.py\ngenerate_json_report\ngenerate_markdown_report"]
    MAIN --> SC["scorer.py\ncalculate_composite_score"]

    MAIN --> GC["calculators/\ngap_size_calculator.py\ncalculate_gap"]
    MAIN --> TC["calculators/\npre_earnings_trend_calculator.py\ncalculate_pre_earnings_trend"]
    MAIN --> VC["calculators/\nvolume_trend_calculator.py\ncalculate_volume_trend"]
    MAIN --> M2["calculators/\nma200_calculator.py\ncalculate_ma200_position"]
    MAIN --> M5["calculators/\nma50_calculator.py\ncalculate_ma50_position"]
```

| File | Key Exports |
|---|---|
| `scripts/analyze_earnings_trades.py` | `main`, `analyze_stock`, `apply_entry_filter`, `normalize_timing` |
| `scripts/scorer.py` | `calculate_composite_score`, `COMPONENT_WEIGHTS`, `GRADE_THRESHOLDS`, `GRADE_GUIDANCE` |
| `scripts/fmp_client.py` | `FMPClient`, `ApiCallBudgetExceeded` |
| `scripts/report_generator.py` | `generate_json_report`, `generate_markdown_report` |
| `scripts/calculators/gap_size_calculator.py` | `calculate_gap` |
| `scripts/calculators/pre_earnings_trend_calculator.py` | `calculate_pre_earnings_trend` |
| `scripts/calculators/volume_trend_calculator.py` | `calculate_volume_trend` |
| `scripts/calculators/ma200_calculator.py` | `calculate_ma200_position` |
| `scripts/calculators/ma50_calculator.py` | `calculate_ma50_position` |
| `references/scoring_methodology.md` | Human-readable factor weights, thresholds, and entry filter documentation |

Sources: [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py:33-42](), [skills/earnings-trade-analyzer/scripts/calculators/__init__.py:1-1]()

---

# Page: Market Analysis Skills

# Market Analysis Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/revisions/bubble-detector-v2.0-revision.md](docs/revisions/bubble-detector-v2.0-revision.md)
- [skills/economic-calendar-fetcher/SKILL.md](skills/economic-calendar-fetcher/SKILL.md)
- [skills/economic-calendar-fetcher/scripts/tests/__init__.py](skills/economic-calendar-fetcher/scripts/tests/__init__.py)
- [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py](skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py)
- [skills/macro-regime-detector/scripts/report_generator.py](skills/macro-regime-detector/scripts/report_generator.py)
- [skills/macro-regime-detector/scripts/scorer.py](skills/macro-regime-detector/scripts/scorer.py)
- [skills/macro-regime-detector/scripts/tests/test_report_generator.py](skills/macro-regime-detector/scripts/tests/test_report_generator.py)
- [skills/macro-regime-detector/scripts/tests/test_scorer.py](skills/macro-regime-detector/scripts/tests/test_scorer.py)
- [skills/market-breadth-analyzer/scripts/calculators/__init__.py](skills/market-breadth-analyzer/scripts/calculators/__init__.py)
- [skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py](skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py](skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py](skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py)
- [skills/market-breadth-analyzer/scripts/csv_client.py](skills/market-breadth-analyzer/scripts/csv_client.py)
- [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py](skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py)
- [skills/market-top-detector/SKILL.md](skills/market-top-detector/SKILL.md)
- [skills/market-top-detector/scripts/breadth_csv_client.py](skills/market-top-detector/scripts/breadth_csv_client.py)
- [skills/market-top-detector/scripts/market_top_detector.py](skills/market-top-detector/scripts/market_top_detector.py)
- [skills/market-top-detector/scripts/report_generator.py](skills/market-top-detector/scripts/report_generator.py)
- [skills/market-top-detector/scripts/tests/conftest.py](skills/market-top-detector/scripts/tests/conftest.py)
- [skills/market-top-detector/scripts/tests/test_breadth.py](skills/market-top-detector/scripts/tests/test_breadth.py)
- [skills/market-top-detector/scripts/tests/test_breadth_csv_client.py](skills/market-top-detector/scripts/tests/test_breadth_csv_client.py)
- [skills/market-top-detector/scripts/tests/test_index_technical.py](skills/market-top-detector/scripts/tests/test_index_technical.py)
- [zip-packages/us-market-bubble-detector.zip](zip-packages/us-market-bubble-detector.zip)

</details>



## Purpose and Scope

This page covers the five skills in the repository that evaluate aggregate market conditions rather than individual stocks. They span a range of analytical timeframes—from upcoming event risk (days) to structural macro regime transitions (years)—and are designed to be used in combination.

For stock-level screening skills (VCP, CANSLIM, dividend, themes, earnings), see [Stock Screening Skills](#2). For the edge strategy pipeline that ingests market observations as structured inputs, see [Edge Strategy Pipeline](#4). Full documentation for each skill is in the child pages: [Market Breadth Analyzer](#3.1), [Market Top Detector](#3.2), [Macro Regime Detector](#3.3), [US Market Bubble Detector](#3.4), and [Economic Calendar Fetcher](#3.5).

---

## Skill Overview

| Skill | Score | Timeframe | Components | API Dependency |
|-------|-------|-----------|------------|----------------|
| Market Breadth Analyzer | 0–100 | Days–Weeks | 6 weighted | None (TraderMonty CSV) |
| Market Top Detector | 0–100 | 2–8 Weeks | 6 weighted | FMP API + TraderMonty CSV (auto) + WebSearch |
| Macro Regime Detector | 0–100 | 1–2 Years | 6 weighted | FMP API |
| US Market Bubble Detector | 0–17 pts | Months–Years | 3-phase | FMP API + qualitative judgment |
| Economic Calendar Fetcher | Calendar | Days–Weeks | N/A | FMP API |

**Diagram: Market Analysis Skills by Analytical Layer**

```mermaid
graph LR
    subgraph long["Long Horizon - Months to Years"]
        UBD["US Market Bubble Detector\n0-17 point score\nMinsky/Kindleberger framework\nbubble_framework.md"]
        MRD["Macro Regime Detector\n0-100 transition score\nclassify_regime() - 5 regimes\nREGIME_DESCRIPTIONS dict"]
    end
    subgraph medium["Medium Horizon - 2 to 8 Weeks"]
        MTD["Market Top Detector\n0-100 composite\nmarket_top_detector.py\nO'Neil + Minervini + Monty"]
        MBA["Market Breadth Analyzer\n0-100 composite\nmarket_breadth_analyzer.py\nTraderMonty CSV only"]
    end
    subgraph short["Short Horizon - Days to Weeks"]
        ECF["Economic Calendar Fetcher\nget_economic_calendar.py\nFMP economic_calendar endpoint\nHigh / Medium / Low impact"]
    end
```

Sources: [skills/market-top-detector/SKILL.md:36-45](), [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:1-24](), [skills/macro-regime-detector/scripts/scorer.py:1-25](), [skills/economic-calendar-fetcher/SKILL.md:1-20]()

---

## Data Sources and Dependencies

**Diagram: Data Sources to Skill Script Dependencies**

```mermaid
graph TD
    CSV["TraderMonty CSV\nmarket_breadth_data.csv\nmarket_breadth_summary.csv\npublic GitHub Pages - no auth"]
    FMP["FMP API\nFMP_API_KEY env var\nor --api-key argument"]
    WS["WebSearch (manual)\nbreadth pct and sentiment\npassed as CLI arguments"]

    MBA_s["market_breadth_analyzer.py\ncalls csv_client.fetch_detail_csv()\ncalls csv_client.fetch_summary_csv()"]
    MTD_s["market_top_detector.py\nbreadth_csv_client.fetch_breadth_200dma()\nfmp_client.FMPClient"]
    MRD_s["macro-regime-detector\nFMPClient - ETF ratio data"]
    UBD_s["us-market-bubble-detector\nFMP API + qualitative inputs"]
    ECF_s["get_economic_calendar.py\nFMP_API_KEY via get_api_key()"]

    CSV --> MBA_s
    CSV -->|"auto-fetches 200DMA breadth"| MTD_s
    FMP --> MTD_s
    WS -->|"--breadth-50dma\n--put-call\n--margin-debt-yoy"| MTD_s
    FMP --> MRD_s
    FMP --> UBD_s
    FMP --> ECF_s
```

Sources: [skills/market-breadth-analyzer/scripts/csv_client.py:1-40](), [skills/market-top-detector/scripts/breadth_csv_client.py:1-50](), [skills/market-top-detector/scripts/market_top_detector.py:61-100](), [skills/economic-calendar-fetcher/SKILL.md:56-59]()

Key notes:
- **Market Breadth Analyzer** requires no API key. `csv_client.py` reads two public URLs under `tradermonty.github.io/market-breadth-analysis/`.
- **Market Top Detector** auto-fetches `Breadth_Index_Raw × 100` (% stocks above 200DMA) via `breadth_csv_client.fetch_breadth_200dma()`. Pass `--no-auto-breadth` to disable; use `--breadth-200dma` to override with a manual value.
- All FMP-connected skills read `FMP_API_KEY` from the environment or a `--api-key` CLI flag.

---

## Common Architecture Pattern

The three scored skills (Market Breadth Analyzer, Market Top Detector, Macro Regime Detector) share an identical structural pattern.

**Diagram: Common 6-Component Scoring Architecture**

```mermaid
graph LR
    ext["External Data\nCSV rows or FMP API responses"]
    calcs["calculators/*.py\none module per component\ncalculate_*(rows) -> score dict\nfields: score, signal, data_available"]
    scorer_f["scorer.py\ncalculate_composite_score(\n  component_scores,\n  data_availability\n)"]
    zone_f["Zone Classification\ninside scorer.py\nmaps 0-100 to named zone"]
    rpt["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]
    json_out["Timestamped .json"]
    md_out["Timestamped .md"]

    ext --> calcs
    calcs --> scorer_f
    scorer_f --> zone_f
    scorer_f --> rpt
    zone_f --> rpt
    rpt --> json_out
    rpt --> md_out
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:149-244](), [skills/macro-regime-detector/scripts/scorer.py:48-137](), [skills/macro-regime-detector/scripts/report_generator.py:11-15]()

Each `calculate_*()` function returns a dict with at minimum `score` (int, 0–100), `signal` (str), and `data_available` (bool). When `data_available` is `False` for any component, `calculate_composite_score()` redistributes that component's weight proportionally among the remaining available components.

---

## Market Breadth Analyzer

> Full documentation: [Market Breadth Analyzer](#3.1)

**Entry point:** `skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py`  
**Outputs:** `market_breadth_YYYY-MM-DD_HHMMSS.json`, `market_breadth_YYYY-MM-DD_HHMMSS.md`, `market_breadth_history.json`

**Diagram: Market Breadth Analyzer Module Map**

```mermaid
graph TD
    mba_main["market_breadth_analyzer.py\nmain()"]
    csv_c["csv_client.py\nfetch_detail_csv()\nfetch_summary_csv()\ncheck_data_freshness()"]
    comp1["trend_level_calculator.py\ncalculate_breadth_level_trend()"]
    comp2["ma_crossover_calculator.py\ncalculate_ma_crossover()"]
    comp3["cycle_calculator.py\ncalculate_cycle_position()"]
    comp4["bearish_signal_calculator.py\ncalculate_bearish_signal()"]
    comp5["historical_context_calculator.py\ncalculate_historical_percentile()"]
    comp6["divergence_calculator.py\ncalculate_divergence()"]
    scorer_mba["scorer.py\ncalculate_composite_score()"]
    hist_mba["history_tracker.py\nappend_history()\nget_trend_summary()"]
    report_mba["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]

    mba_main --> csv_c
    mba_main --> comp1
    mba_main --> comp2
    mba_main --> comp3
    mba_main --> comp4
    mba_main --> comp5
    mba_main --> comp6
    mba_main -->|"component_scores dict"| scorer_mba
    mba_main --> hist_mba
    mba_main --> report_mba
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:33-50](), [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:85-204]()

**6 Components:**

| # | Component | Weight | Calculator Module | Key CSV Columns |
|---|-----------|--------|-------------------|-----------------|
| 1 | Breadth Level & Trend | 25% | `trend_level_calculator.py` | `Breadth_Index_8MA`, `Breadth_Index_Raw` |
| 2 | 8MA vs 200MA Crossover | 20% | `ma_crossover_calculator.py` | `Breadth_Index_8MA`, `Breadth_Index_200MA` |
| 3 | Peak/Trough Cycle Position | 20% | `cycle_calculator.py` | `Is_Peak`, `Is_Trough`, `Is_Trough_8MA_Below_04` |
| 4 | Bearish Signal Status | 15% | `bearish_signal_calculator.py` | `Bearish_Signal`, `Breadth_200MA_Trend` |
| 5 | Historical Percentile | 10% | `historical_context_calculator.py` | All `Breadth_Index_8MA` rows + summary CSV |
| 6 | S&P 500 vs Breadth Divergence | 10% | `divergence_calculator.py` | `S&P500_Price`, `Breadth_Index_8MA` |

Notable behaviors:
- The **Pink Zone** (detected inside `calculate_bearish_signal()`) activates when `Breadth_200MA_Trend == -1` AND `Breadth_Index_8MA < Breadth_Index_200MA`. It applies a −10 point adjustment to component 4's score even when `Bearish_Signal` is `False`, flagging structural weakness without a formal bearish signal.
- `history_tracker.append_history()` appends composite scores to `market_breadth_history.json`, enabling `get_trend_summary()` to report trend direction and delta across runs.

Sources: [skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py:50-100](), [skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py:21-75](), [skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py:22-82]()

---

## Market Top Detector

> Full documentation: [Market Top Detector](#3.2)

**Entry point:** `skills/market-top-detector/scripts/market_top_detector.py`  
**Outputs:** `market_top_YYYY-MM-DD_HHMMSS.json`, `market_top_YYYY-MM-DD_HHMMSS.md`

The skill combines three methodologies: O'Neil (distribution days), Minervini (leading stock deterioration), and Monty (defensive sector rotation).

**Workflow:** Before running the script, Claude uses WebSearch to collect 50DMA breadth, CBOE equity put/call ratio, and optionally margin debt YoY % and VIX term structure. These are passed as CLI arguments. The 200DMA breadth is auto-fetched from the TraderMonty CSV by the script itself.

**Diagram: Market Top Detector Module Map**

```mermaid
graph TD
    mtd_main["market_top_detector.py\nmain()"]
    fmp_c["fmp_client.py\nFMPClient\nget_quote()\nget_historical_prices()\nget_batch_quotes()\nget_batch_historical()\nget_vix_term_structure()"]
    bcsv_c["breadth_csv_client.py\nfetch_breadth_200dma()"]
    calcs_grp["calculators/ - 6 modules\ndistribution_day_calculator\nleading_stock_calculator\ndefensive_rotation_calculator\nbreadth_calculator\nindex_technical_calculator\nsentiment_calculator"]
    scorer_mtd["scorer.py\ncalculate_composite_score()\ndetect_follow_through_day()"]
    extras["historical_comparator.py\ncompare_to_historical()\nscenario_engine.py\ngenerate_scenarios()\n_compute_deltas()\n_load_previous_report()"]
    report_mtd["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]

    mtd_main --> fmp_c
    mtd_main --> bcsv_c
    mtd_main --> calcs_grp
    mtd_main --> scorer_mtd
    mtd_main --> extras
    mtd_main --> report_mtd
```

Sources: [skills/market-top-detector/scripts/market_top_detector.py:36-58](), [skills/market-top-detector/scripts/market_top_detector.py:266-542](), [skills/market-top-detector/scripts/breadth_csv_client.py:24-50]()

**6 Components:**

| # | Component | Weight | Calculator | Primary Data |
|---|-----------|--------|------------|--------------|
| 1 | Distribution Day Count | 25% | `distribution_day_calculator.py` | S&P 500 + QQQ price/volume (FMP) |
| 2 | Leading Stock Health | 20% | `leading_stock_calculator.py` | Growth ETF basket via `select_dynamic_basket()` (FMP) |
| 3 | Defensive Sector Rotation | 15% | `defensive_rotation_calculator.py` | `DEFENSIVE_ETFS` vs `OFFENSIVE_ETFS` returns (FMP) |
| 4 | Market Breadth Divergence | 15% | `breadth_calculator.py` | 200DMA auto-fetch + `--breadth-50dma` CLI |
| 5 | Index Technical Condition | 15% | `index_technical_calculator.py` | S&P 500 + QQQ history (FMP) |
| 6 | Sentiment & Speculation | 10% | `sentiment_calculator.py` | VIX (FMP), `--put-call`, `--margin-debt-yoy` |

**Risk Zone Mapping:**

| Score | Zone | Risk Budget | Action |
|-------|------|-------------|--------|
| 0–20 | Green (Normal) | 100% | Normal operations |
| 21–40 | Yellow (Early Warning) | 80–90% | Tighten stops |
| 41–60 | Orange (Elevated Risk) | 60–75% | Profit-taking on weak positions |
| 61–80 | Red (High Probability Top) | 40–55% | Aggressive profit-taking |
| 81–100 | Critical (Top Formation) | 20–35% | Maximum defense, hedging |

Additional capabilities beyond the basic score:
- **Delta tracking:** `_load_previous_report()` finds the most recent `market_top_*.json` by lexicographic sort. `_compute_deltas()` produces per-component direction labels (`worsening` / `improving` / `stable` / `first_run`) using a ±3-point dead band.
- **Historical comparison:** `historical_comparator.compare_to_historical()` computes sum-of-squared-distances against 2000, 2007, 2018, and 2022 tops.
- **Scenario engine:** `scenario_engine.generate_scenarios()` produces a what-if table showing score changes under hypothetical input changes.
- **Follow-Through Day:** `scorer.detect_follow_through_day()` monitors the O'Neil FTD pattern during attempted market rallies.

Sources: [skills/market-top-detector/SKILL.md:129-147](), [skills/market-top-detector/scripts/market_top_detector.py:193-264](), [skills/market-top-detector/scripts/report_generator.py:35-170]()

---

## Macro Regime Detector

> Full documentation: [Macro Regime Detector](#3.3)

**Data:** Monthly FMP API data for six cross-asset ETF ratio pairs  
**Outputs:** Timestamped JSON + Markdown reports

**Diagram: Macro Regime Detector Scoring and Classification**

```mermaid
graph TD
    mrd_comps["6 Component Results\ndicts with score, direction,\ncrossover, roc_3m, data_available"]
    composite_f["calculate_composite_score()\nCOMPONENT_WEIGHTS dict\nWeighted sum 0-100\n_interpret_zone() for zone label"]
    classify_f["classify_regime()\n_score_concentration_regime()\n_score_broadening_regime()\n_score_contraction_regime()\n_score_inflationary_regime()"]
    regimes["REGIME_DESCRIPTIONS dict\nconcentration / broadening /\ncontraction / inflationary /\ntransitional\nwith portfolio_posture per regime"]
    trans_f["_calculate_transition_probability()\nlevel: minimal/low/moderate/high\nprobability_range percent\nfrom_regime and to_regime"]
    consist_f["check_regime_consistency()\nREGIME_CONSISTENCY dict\nconsistent / contradicting / neutral\nper component"]
    report_mrd["report_generator.py\ngenerate_markdown_report()\n5-section structured report"]

    mrd_comps --> composite_f
    mrd_comps --> classify_f
    classify_f --> regimes
    classify_f --> trans_f
    regimes --> consist_f
    composite_f --> report_mrd
    regimes --> report_mrd
    trans_f --> report_mrd
    consist_f --> report_mrd
```

Sources: [skills/macro-regime-detector/scripts/scorer.py:29-137](), [skills/macro-regime-detector/scripts/scorer.py:140-277](), [skills/macro-regime-detector/scripts/scorer.py:280-466](), [skills/macro-regime-detector/scripts/report_generator.py:18-369]()

**6 Components (from `COMPONENT_WEIGHTS` in `scorer.py`):**

| Component Key | Weight | Ratio / Instrument | Direction Values |
|---------------|--------|--------------------|-----------------|
| `concentration` | 25% | RSP/SPY | `concentrating` / `broadening` |
| `yield_curve` | 20% | 10Y–2Y spread (SHY/TLT proxy if unavailable) | `steepening` / `flattening` / `inverted` |
| `credit_conditions` | 15% | HYG/LQD | `easing` / `stable` / `tightening` |
| `size_factor` | 15% | IWM/SPY | `small_cap_leading` / `large_cap_leading` |
| `equity_bond` | 15% | SPY/TLT + 6M/12M correlation | `risk_on` / `risk_off` |
| `sector_rotation` | 10% | XLY/XLP | `risk_on` / `risk_off` |

**5 Regimes (from `REGIME_DESCRIPTIONS` in `scorer.py`):**

| Regime Key | Classification Criteria | Portfolio Posture |
|------------|------------------------|-------------------|
| `concentration` | RSP/SPY concentrating + IWM/SPY large-cap leading + credit stable | Mega-cap tech/growth |
| `broadening` | RSP/SPY broadening + IWM/SPY small-cap leading + credit easing/stable | Small/mid-cap, equal-weight, value |
| `contraction` | HYG/LQD tightening + XLY/XLP risk-off + SPY/TLT risk-off | Raise cash, Treasuries, defensives |
| `inflationary` | `correlation_regime == "positive"` for SPY/TLT | Real assets, short-duration, TIPS |
| `transitional` | 3+ components signaling but no clear pattern; or tied top two at low composite | Diversify, gradual repositioning |

`_score_contraction_regime()` applies a −1 penalty when `size_dir == "small_cap_leading"` (small-cap strength contradicts contraction). Regime confidence (`high` / `moderate` / `low` / `very_low`) is capped to `very_low` when fewer than 4 of 6 components have `data_available == True`.

**Transition Zones:**

| Composite Score | Zone | Monitoring Cadence |
|----------------|------|-------------------|
| 0–20 | Stable (No Transition) | Monthly |
| 21–40 | Early Signal (Monitoring) | Bi-weekly |
| 41–60 | Transition Zone (Preparing) | Weekly |
| 61–80 | Active Transition (Repositioning) | Daily |
| 81–100 | Confirmed Transition (Completing) | Daily |

Sources: [skills/macro-regime-detector/scripts/scorer.py:319-378](), [skills/macro-regime-detector/scripts/scorer.py:530-593]()

---

## US Market Bubble Detector

> Full documentation: [US Market Bubble Detector](#3.4)

**Framework:** Minsky / Kindleberger bubble lifecycle  
**Scoring:** 0–12 mechanical points (Phase 2) + capped 0–5 qualitative (Phase 3) = 0–17 max  
**Key reference:** `skills/us-market-bubble-detector/references/bubble_framework.md`

| Phase | Description | Subjectivity |
|-------|-------------|-------------|
| 1 — Data Collection | Gather quantitative bubble indicators via FMP API | None |
| 2 — Mechanical Scoring | Apply fixed numeric thresholds; total 0–12 pts | None |
| 3 — Qualitative Adjustment | Context-sensitive additions, strictly capped at +5 | Limited |

The v2.0 revision (documented in `docs/revisions/bubble-detector-v2.0-revision.md`) addressed four identified problems in v1: confirmation bias in narrative construction, anchoring to prior scores, selective indicator use, and recency bias. The qualitative score can only add to the mechanical total—it cannot mask genuine quantitative signals—and the +5 cap prevents it from dominating the result.

Sources: `skills/us-market-bubble-detector/SKILL.md` (in `zip-packages/us-market-bubble-detector.zip`), [docs/README.md:24-29]()

---

## Economic Calendar Fetcher

> Full documentation: [Economic Calendar Fetcher](#3.5)

**Entry point:** `skills/economic-calendar-fetcher/scripts/get_economic_calendar.py`  
**API endpoint:** `https://financialmodelingprep.com/api/v3/economic_calendar`  
**Output:** Markdown report (optionally JSON via `--format json`)

**CLI interface** (uses only Python standard library — no third-party packages):

| Argument | Default | Validation in `validate_date_range()` |
|----------|---------|---------------------------------------|
| `--from` | Today | Must be YYYY-MM-DD; must be ≤ `--to` |
| `--to` | Today + 7 days | Must be YYYY-MM-DD; max 90 days from `--from` |
| `--api-key` | `$FMP_API_KEY` | `get_api_key()` reads env var |
| `--format` | `json` | `json` or `text`; dispatched in `format_event_output()` |
| `--output` | stdout | Optional file path |

`validate_date_range()` raises `ValueError` for invalid formats, date inversions, and ranges exceeding 90 days. It emits a stderr warning when both dates are in the past.

**FMP `impact` field classification:**

| Impact Level | Representative Events | Typical Market Effect |
|---|---|---|
| `High` | FOMC decisions, NFP, CPI, GDP | 0.5–2%+ intraday moves |
| `Medium` | Retail Sales, PMI, Durable Goods, Consumer Confidence | Moderate |
| `Low` | Regional surveys, weekly jobless claims, minor auctions | Minor |

After the script produces raw JSON, the SKILL.md workflow (Steps 4–6) instructs Claude to filter events by impact, country, or event type, and to produce an enhanced Markdown report with market implication analysis beyond what `format_event_output()` alone generates.

Sources: [skills/economic-calendar-fetcher/SKILL.md:103-145](), [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:13-17](), [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:56-95]()

---

## Using the Skills Together

The five skills form a natural layered analysis sequence.

**Diagram: Layered Market Analysis Workflow**

```mermaid
graph TD
    s1["1. Macro Regime Detector\nclassify_regime()\ncheck_regime_consistency()\nEstablish structural regime and posture"]
    s2["2. US Market Bubble Detector\nPhase 2 mechanical 0-12 pt score\nPhase 3 qualitative cap +5\nCheck valuation and sentiment extremes"]
    s3["3. Market Breadth Analyzer\ncalculate_composite_score()\nHealth Zone + equity exposure guidance\nStrong breadth undermines top signals"]
    s4["4. Market Top Detector\ncalculate_composite_score()\ndetect_follow_through_day()\ncompare_to_historical()\nTactical 2-8 week risk and delta"]
    s5["5. Economic Calendar Fetcher\nget_economic_calendar.py\nvalidate_date_range()\nformat_event_output()\nEvent timing and impact filter"]

    s1 -->|"regime posture context"| s2
    s2 -->|"baseline risk level"| s3
    s3 -->|"breadth filter"| s4
    s4 -->|"position timing"| s5
```

Sources: [skills/macro-regime-detector/scripts/scorer.py:140-180](), [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:76-200](), [skills/market-top-detector/scripts/market_top_detector.py:461-541](), [skills/economic-calendar-fetcher/SKILL.md:174-213]()

Practical guidance:
- A **high Macro Regime transition score**

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

# Page: Market Breadth Analyzer

# Market Breadth Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/market-breadth-analyzer/SKILL.md](skills/market-breadth-analyzer/SKILL.md)
- [skills/market-breadth-analyzer/references/breadth_analysis_methodology.md](skills/market-breadth-analyzer/references/breadth_analysis_methodology.md)
- [skills/market-breadth-analyzer/scripts/calculators/__init__.py](skills/market-breadth-analyzer/scripts/calculators/__init__.py)
- [skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py](skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/cycle_calculator.py](skills/market-breadth-analyzer/scripts/calculators/cycle_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/divergence_calculator.py](skills/market-breadth-analyzer/scripts/calculators/divergence_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py](skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py](skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/trend_level_calculator.py](skills/market-breadth-analyzer/scripts/calculators/trend_level_calculator.py)
- [skills/market-breadth-analyzer/scripts/csv_client.py](skills/market-breadth-analyzer/scripts/csv_client.py)
- [skills/market-breadth-analyzer/scripts/history_tracker.py](skills/market-breadth-analyzer/scripts/history_tracker.py)
- [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py](skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py)
- [skills/market-breadth-analyzer/scripts/report_generator.py](skills/market-breadth-analyzer/scripts/report_generator.py)
- [skills/market-breadth-analyzer/scripts/scorer.py](skills/market-breadth-analyzer/scripts/scorer.py)
- [skills/market-breadth-analyzer/scripts/tests/__init__.py](skills/market-breadth-analyzer/scripts/tests/__init__.py)
- [skills/market-breadth-analyzer/scripts/tests/conftest.py](skills/market-breadth-analyzer/scripts/tests/conftest.py)
- [skills/market-breadth-analyzer/scripts/tests/test_bearish_signal_calculator.py](skills/market-breadth-analyzer/scripts/tests/test_bearish_signal_calculator.py)
- [skills/market-breadth-analyzer/scripts/tests/test_historical_context_calculator.py](skills/market-breadth-analyzer/scripts/tests/test_historical_context_calculator.py)
- [skills/market-breadth-analyzer/scripts/tests/test_ma_crossover_calculator.py](skills/market-breadth-analyzer/scripts/tests/test_ma_crossover_calculator.py)
- [skills/market-breadth-analyzer/scripts/tests/test_report_generator.py](skills/market-breadth-analyzer/scripts/tests/test_report_generator.py)

</details>



This page documents the **Market Breadth Analyzer** skill: its data sources, six-component scoring system, composite scoring engine, history tracker, and report outputs. It covers how the skill quantifies market participation health as a 0–100 score with no external API key required.

For the full collection of market-level analysis skills and how they relate to each other (including the Market Top Detector, which consumes this skill's breadth data), see [Market Analysis Skills](#3).

---

## Overview

The Market Breadth Analyzer fetches TraderMonty's publicly hosted breadth CSV data, runs six independent calculators, combines their outputs into a weighted composite score, and writes timestamped JSON and Markdown reports. The composite score ranges from 0 (critical weakness) to 100 (maximum health), and maps to an equity exposure guidance level.

**No API key is required.** All data is sourced from freely available GitHub Pages CSVs.

---

## High-Level Architecture

**Diagram: Component layout and data flow**

```mermaid
flowchart TD
    CLI["market_breadth_analyzer.py\n(main / parse_arguments)"]
    csv_client["csv_client.py\n(fetch_detail_csv\nfetch_summary_csv\ncheck_data_freshness)"]
    detail_csv["market_breadth_data.csv\n(~2500 rows, 2016-present)"]
    summary_csv["market_breadth_summary.csv\n(8 aggregate metrics)"]

    c1["calculators/trend_level_calculator.py\ncalculate_breadth_level_trend (25%)"]
    c2["calculators/ma_crossover_calculator.py\ncalculate_ma_crossover (20%)"]
    c3["calculators/cycle_calculator.py\ncalculate_cycle_position (20%)"]
    c4["calculators/bearish_signal_calculator.py\ncalculate_bearish_signal (15%)"]
    c5["calculators/historical_context_calculator.py\ncalculate_historical_percentile (10%)"]
    c6["calculators/divergence_calculator.py\ncalculate_divergence (10%)"]

    scorer["scorer.py\ncalculate_composite_score"]
    history["history_tracker.py\nappend_history / get_trend_summary"]
    report["report_generator.py\ngenerate_json_report\ngenerate_markdown_report"]

    outputs["market_breadth_YYYY-MM-DD_HHMMSS.json\nmarket_breadth_YYYY-MM-DD_HHMMSS.md\nmarket_breadth_history.json"]

    CLI --> csv_client
    detail_csv --> csv_client
    summary_csv --> csv_client
    csv_client --> c1
    csv_client --> c2
    csv_client --> c3
    csv_client --> c4
    csv_client --> c5
    csv_client --> c6
    c1 --> scorer
    c2 --> scorer
    c3 --> scorer
    c4 --> scorer
    c5 --> scorer
    c6 --> scorer
    scorer --> history
    scorer --> report
    history --> report
    report --> outputs
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:1-329]()

---

## CLI Interface

The entry point is `market_breadth_analyzer.py`, invoked via `parse_arguments()`:

| Argument | Default | Description |
|---|---|---|
| `--detail-url` | TraderMonty GitHub Pages URL | URL for `market_breadth_data.csv` |
| `--summary-url` | TraderMonty GitHub Pages URL | URL for `market_breadth_summary.csv` |
| `--output-dir` | `.` (current directory) | Directory for output files |

```bash
python3 skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py \
  --detail-url "https://tradermonty.github.io/market-breadth-analysis/market_breadth_data.csv" \
  --summary-url "https://tradermonty.github.io/market-breadth-analysis/market_breadth_summary.csv" \
  --output-dir ./reports
```

The `main()` function runs five sequential steps: fetch CSV data, calculate components, calculate composite score, track history, and generate reports.

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:52-73]()

---

## Data Sources

Data is fetched by `csv_client.py` using the `requests` library with a 30-second timeout. No authentication is needed.

### Detail CSV (`market_breadth_data.csv`)

Fetched by `fetch_detail_csv()`. Returns a list of typed dicts sorted ascending by `Date`. Column schema defined in `DETAIL_COLUMNS`:

| Column | Type | Description |
|---|---|---|
| `Date` | `str` | Trading date (YYYY-MM-DD) |
| `S&P500_Price` | `float` | S&P 500 closing price |
| `Breadth_Index_Raw` | `float` | Proportion of S&P 500 stocks above their 200DMA |
| `Breadth_Index_200MA` | `float` | 200-period EMA of `Breadth_Index_Raw` |
| `Breadth_Index_8MA` | `float` | 8-period EMA of `Breadth_Index_Raw` |
| `Breadth_200MA_Trend` | `int` | `1` = 200MA rising, `-1` = 200MA falling |
| `Bearish_Signal` | `bool` | Backtested bearish signal flag |
| `Is_Peak` | `bool` | Cyclical breadth peak marker |
| `Is_Trough` | `bool` | Cyclical breadth trough marker |
| `Is_Trough_8MA_Below_04` | `bool` | Extreme trough marker (8MA < 0.4) |

> **Note:** Both moving averages use EMA (`ewm(span=N, adjust=False)`), not SMA. Peaks and troughs are detected with `scipy.signal.find_peaks` using `distance=50, prominence=0.015`.

### Summary CSV (`market_breadth_summary.csv`)

Fetched by `fetch_summary_csv()`. Returns a `dict[str, str]` mapping metric name to value. Key metrics consumed by Component 5:

| Metric key | Typical value | Used by |
|---|---|---|
| `Average Peaks (200MA)` | ~0.729 | `calculate_historical_percentile` overheated check |
| `Average Troughs (8MA < 0.4)` | ~0.232 | `calculate_historical_percentile` oversold check |

### Data Freshness

`check_data_freshness()` compares the latest `Date` value in the detail rows against the current date. If more than 5 days old, a warning string is set. It also issues an HTTP `HEAD` request (`_check_last_modified`) to read the `Last-Modified` header for additional freshness context.

Sources: [skills/market-breadth-analyzer/scripts/csv_client.py:1-226]()

---

## Six-Component Scoring System

Each calculator receives the full sorted list of detail rows and returns a dict containing at minimum: `score` (0–100), `signal` (human-readable string), and `data_available` (bool).

**Diagram: Calculator functions mapped to CSV columns they consume**

```mermaid
graph LR
    subgraph "Detail CSV columns"
        ma8["Breadth_Index_8MA"]
        ma200["Breadth_Index_200MA"]
        trend["Breadth_200MA_Trend"]
        bear["Bearish_Signal"]
        peak["Is_Peak"]
        trough["Is_Trough"]
        xtrough["Is_Trough_8MA_Below_04"]
        sp500["S&P500_Price"]
    end

    subgraph "calculators/"
        c1["calculate_breadth_level_trend\nWeight 25%"]
        c2["calculate_ma_crossover\nWeight 20%"]
        c3["calculate_cycle_position\nWeight 20%"]
        c4["calculate_bearish_signal\nWeight 15%"]
        c5["calculate_historical_percentile\nWeight 10%"]
        c6["calculate_divergence\nWeight 10%"]
    end

    ma8 --> c1
    ma200 --> c1
    trend --> c1
    ma8 --> c2
    ma200 --> c2
    ma8 --> c3
    peak --> c3
    trough --> c3
    xtrough --> c3
    bear --> c4
    trend --> c4
    ma8 --> c4
    ma200 --> c4
    ma8 --> c5
    sp500 --> c6
    ma8 --> c6
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:115-144]()

---

### Component 1: Current Breadth Level & Trend (25%)

**File:** `calculators/trend_level_calculator.py` → `calculate_breadth_level_trend()`

Combines an 8MA level score (70% weight within component), a 200MA trend score (30% weight), and a direction modifier based on 5-day 8MA movement.

**8MA level scoring:**

| 8MA Value | Level Score |
|---|---|
| ≥ 0.70 | 95 |
| ≥ 0.60 | 80 |
| ≥ 0.50 | 65 |
| ≥ 0.40 | 50 |
| ≥ 0.30 | 35 |
| ≥ 0.20 | 20 |
| < 0.20 | 5 |

**200MA trend scoring:** `Breadth_200MA_Trend == 1` → 80; `-1` → 20.

**8MA direction modifier** (`_direction_modifier()`): Compares current 8MA against `rows[-6]` (5 trading days ago):

| Condition | Modifier |
|---|---|
| 8MA falling AND level > 0.60 | −10 (deceleration from high) |
| 8MA falling AND level < 0.40 | +5 (near-bottom, limited downside) |
| 8MA rising AND level < 0.60 | +5 (early recovery bonus) |
| Otherwise | 0 |

**Formula:** `score = clamp(0.70 × level_score + 0.30 × trend_score + modifier, 0, 100)`

Sources: [skills/market-breadth-analyzer/scripts/calculators/trend_level_calculator.py:1-144]()

---

### Component 2: 8MA vs 200MA Crossover Dynamics (20%)

**File:** `calculators/ma_crossover_calculator.py` → `calculate_ma_crossover()`

Scores the gap `gap = Breadth_Index_8MA − Breadth_Index_200MA`:

| Gap | Gap Score |
|---|---|
| ≥ +0.15 | 95 |
| ≥ +0.10 | 80 |
| ≥ +0.05 | 65 |
| ≥ 0.00 | 50 |
| ≥ −0.05 | 35 |
| ≥ −0.10 | 20 |
| < −0.10 | 5 |

**Direction modifier** (5-day 8MA lookback via `rows[-6]`):

- `gap < 0` AND 8MA rising → +10 (recovery signal)
- `gap > 0` AND 8MA falling → −10 (deterioration signal)

Requires at least 6 rows; returns `data_available: False` otherwise.

Sources: [skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py:1-114]()

---

### Component 3: Peak/Trough Cycle Position (20%)

**File:** `calculators/cycle_calculator.py` → `calculate_cycle_position()`

Scans the last 120 rows backward (`_find_latest_marker()`) to locate the most recent `Is_Peak`, `Is_Trough`, or `Is_Trough_8MA_Below_04` flag. Scores based on marker type, days elapsed, and current 8MA trend direction:

**Post-trough scoring:**

| Days since trough | 8MA trend | Score |
|---|---|---|
| ≤ 20 | Rising | 85 (early recovery) |
| ≤ 20 | Falling | 30 (failed reversal) |
| 21–60 | Rising | 75 (sustained recovery) |
| 21–60 | Falling | 35 |
| > 60 | Rising | 65 (mature recovery) |
| > 60 | Falling | 40 |

**Post-peak scoring:**

| Days since peak | 8MA trend | Score |
|---|---|---|
| ≤ 20 | Rising | 60 (high-level consolidation) |
| ≤ 20 | Falling | 20 (post-peak decline) |
| 21–60 | Rising | 45 |
| 21–60 | Falling | 15 (sustained decline) |
| > 60 | Rising | 50 (possible bottom) |
| > 60 | Falling | 10 (prolonged decline) |

**Extreme trough bonus:** If `Is_Trough_8MA_Below_04` is `True` at the trough, +10 is added to the base score. When no marker is found in 120 days, `data_available` is set to `False` and the score defaults to 50.

Sources: [skills/market-breadth-analyzer/scripts/calculators/cycle_calculator.py:1-171]()

---

### Component 4: Bearish Signal Status (15%)

**File:** `calculators/bearish_signal_calculator.py` → `calculate_bearish_signal()`

**Base score matrix (`_base_score()`):**

| `Bearish_Signal` | `Breadth_200MA_Trend` | Base Score |
|---|---|---|
| False | 1 (uptrend) | 85 — all clear |
| False | −1 (downtrend) | 50 — no signal but downtrend |
| True | 1 (uptrend) | 30 — warning in uptrend |
| True | −1 (downtrend) | 10 — fully bearish |

**Context adjustment** (when signal is active):

- 8MA > 0.50 → +15 (signal amid strong breadth)
- 8MA < 0.25 → −5 (signal amid extreme weakness)

#### Pink Zone

The Pink Zone is a structural bearish condition defined as:

```
Pink Zone = (Breadth_200MA_Trend == -1) AND (Breadth_Index_8MA < Breadth_Index_200MA)
```

When in the Pink Zone **without** an active bearish signal, a −10 adjustment is applied to reflect underlying structural weakness. The calculator also counts `pink_zone_days` (consecutive rows satisfying the Pink Zone condition) by iterating backward through `rows`.

Sources: [skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py:1-148](), [skills/market-breadth-analyzer/references/breadth_analysis_methodology.md:37-45]()

---

### Component 5: Historical Percentile (10%)

**File:** `calculators/historical_context_calculator.py` → `calculate_historical_percentile()`

Computes the percentile rank of the current `Breadth_Index_8MA` among all historical 8MA values in the detail CSV:

| Percentile rank | Base Score |
|---|---|
| ≥ 80th | 90 |
| ≥ 60th | 70 |
| ≥ 40th | 50 |
| ≥ 20th | 30 |
| < 20th | 10 |

**Extreme adjustments** (using summary CSV values):

- Current 8MA ≥ `avg_peak × 0.95` → −10 (overheated)
- Current 8MA ≤ `avg_trough × 1.05` → +10 (oversold)

When the summary CSV is unavailable or unparseable (`_safe_float()`), the adjustment is 0.

Sources: [skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py:1-121]()

---

### Component 6: S&P 500 vs Breadth Divergence (10%)

**File:** `calculators/divergence_calculator.py` → `calculate_divergence()`

Detects divergence between S&P 500 price direction and breadth direction over two windows:

- **60-day window** (weight 0.6) — structural divergence
- **20-day window** (weight 0.4) — short-term early warning

`composite_score = w60["score"] × 0.6 + w20["score"] × 0.4`

Each window is scored by `_score_divergence()`:

| Condition | Score | Label |
|---|---|---|
| S&P > +3% AND breadth < −0.05 | 10 | Dangerous bearish divergence |
| S&P > +1% AND breadth < −0.03 | 25 | Moderate bearish divergence |
| S&P < −3% AND breadth > +0.05 | 80 | Strong bullish divergence |
| S&P < −1% AND breadth > +0.03 | 65 | Moderate bullish divergence |
| \|S&P\| < 0.5% AND \|breadth\| < 0.01 | 50 | Near-flat (insufficient movement) |
| Both rising | 70 | Healthy alignment |
| Both falling | 30 | Consistent decline |
| Mixed | 50 | Mixed signals |

**Early Warning flag:** Triggered when `w20["score"] <= 25` AND `w60["score"] >= 50` — short-term deterioration before it becomes structural.

Requires at least 20 rows; returns `data_available: False` otherwise.

Sources: [skills/market-breadth-analyzer/scripts/calculators/divergence_calculator.py:1-167]()

---

## Composite Scoring Engine

**File:** `scorer.py` → `calculate_composite_score()`

### Component Weights

Defined in `COMPONENT_WEIGHTS`:

| Key | Label | Base Weight |
|---|---|---|
| `breadth_level_trend` | Current Breadth Level & Trend | 25% |
| `ma_crossover` | 8MA vs 200MA Crossover | 20% |
| `cycle_position` | Peak/Trough Cycle Position | 20% |
| `bearish_signal` | Bearish Signal Status | 15% |
| `historical_percentile` | Historical Percentile | 10% |
| `divergence` | S&P 500 vs Breadth Divergence | 10% |

### Weight Redistribution

When a component returns `data_available: False`, its base weight is excluded and the remaining weights are normalized:

```
effective_weight[i] = base_weight[i] / sum(base_weight[j] for all available j)
```

**Example:** If `cycle_position` (20%) is unavailable, the remaining 80% is renormalized: `breadth_level_trend` becomes 25/80 = 31.25%, `ma_crossover` becomes 20/80 = 25%, etc.

**Zero-division guard:** If all components are unavailable, composite defaults to 50 with zone "Neutral" and a warning message.

### Data Quality Labels

| Available components | Label |
|---|---|
| 6/6 | Complete |
| 4–5/6 | Partial (interpret with caution) |
| 0–3/6 | Limited (low confidence) |

Sources: [skills/market-breadth-analyzer/scripts/scorer.py:1-251]()

---

## Health Zone Mapping

`_interpret_zone()` in `scorer.py` maps composite score to a health zone with equity exposure guidance and recommended actions:

| Score Range | Zone | Color | Equity Exposure | Key Actions |
|---|---|---|---|---|
| 80–100 | **Strong** | green | 90–100% | Full position sizing; growth/momentum favored; wide stops |
| 60–79 | **Healthy** | blue | 75–90% | Normal operations; standard risk management |
| 40–59 | **Neutral** | yellow | 60–75% | Reduce new positions 25–50%; tighten stops; avoid speculative names |
| 20–39 | **Weakening** | orange | 40–60% | Profit-taking; raise cash; defensive rotation (XLU, XLP, XLV) |
| 0–19 | **Critical** | red | 25–40% | Capital preservation; hedging; watch for extreme trough |

**Caution overlay:** When the 8MA direction modifier is negative in C1 (`breadth_level_trend`) or C2 (`ma_crossover`), the Markdown report appends a `Caution` block to the guidance section and injects two extra actions: *"Reduce new position sizes until 8MA stabilizes"* and *"Tighten stop-loss levels on existing positions."*

Sources: [skills/market-breadth-analyzer/scripts/scorer.py:177-251](), [skills/market-breadth-analyzer/scripts/report_generator.py:77-87](), [skills/market-breadth-analyzer/references/breadth_analysis_methodology.md:157-177]()

---

## Score History Tracking

**File:** `history_tracker.py`

The analyzer persists composite scores across runs to detect trend direction. The history file (`market_breadth_history.json`) lives in `--output-dir`.

### Storage Format

```json
[
  {
    "data_date": "2025-06-10",
    "composite_score": 72.3,
    "component_scores": { "breadth_level_trend": 80, "ma_crossover": 70, ... },
    "recorded_at": "2025-06-10 14:30:00"
  }
]
```

### Key Behaviors (`append_history()`)

- **Keyed by data date:** The date is taken from `rows[-1]["Date"]`, not the run time.
- **Duplicate prevention:** Existing entry with the same `data_date` is replaced.
- **Rolling window:** Maximum 20 entries. When exceeded, the oldest entry is pruned.

### Trend Detection (`get_trend_summary()`)

Computes `delta = last_score − first_score` across the most recent `n=5` entries:

| Delta | Direction |
|---|---|
| > 2 | "improving" |
| < −2 | "deteriorating" |
| −2 to +2 | "stable" |

Sources: [skills/market-breadth-analyzer/scripts/history_tracker.py:1-112]()

---

## Execution Pipeline

**Diagram: Execution steps inside `main()`**

```mermaid
sequenceDiagram
    participant main as "main()\nmarket_breadth_analyzer.py"
    participant csv as "csv_client\nfetch_detail_csv\nfetch_summary_csv"
    participant calcs as "calculators/*\n(C1-C6)"
    participant scorer as "scorer\ncalculate_composite_score"
    participant hist as "history_tracker\nappend_history"
    participant report as "report_generator\ngenerate_json_report\ngenerate_markdown_report"

    main->>csv: "Step 1: Fetch detail + summary CSV"
    csv-->>main: "detail_rows, summary dict"
    main->>calcs: "Step 2: Run 6 calculators"
    calcs-->>main: "comp1..comp6 dicts"
    main->>scorer: "Step 3: calculate_composite_score(component_scores, data_availability)"
    scorer-->>main: "composite dict (score, zone, guidance, actions)"
    main->>hist: "Step 3.5: append_history + get_trend_summary"
    hist-->>main: "trend_summary"
    main->>main: "Step 4: _compute_key_levels(rows, summary)"
    main->>report: "Step 5: generate_json_report + generate_markdown_report"
    report-->>main: "Files written"
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:76-255]()

---

## Output Files

Three files are written per run:

| File | Format | Contents |
|---|---|---|
| `market_breadth_YYYY-MM-DD_HHMMSS.json` | JSON | Full `analysis` dict: metadata, composite, component scores, trend summary, key levels |
| `market_breadth_YYYY-MM-DD_HHMMSS.md` | Markdown | Human-readable report with all sections below |
| `market_breadth_history.json` | JSON | Rolling score history (max 20 entries, persisted across runs) |

### Markdown Report Sections

1. **Header** — generated timestamp, data freshness, link to live dashboard
2. **Overall Assessment** — composite score table, health zone, equity exposure, strongest/weakest component, data quality label
3. **Guidance block** — zone-based guidance; optional `Caution` block when 8MA falling
4. **Component Scores** — table with `#`, component label, base weight, effective weight, score bar, weighted contribution, signal
5. **Component Details** — per-component subsections (C1–C6) with key values and intermediate calculations
6. **Score Trend** — direction and delta table (only when ≥ 1 history entry exists; labeled "N/A" for single entry)
7. **Key Levels to Watch** — 200MA level, extreme weakness threshold (0.40), healthy threshold (0.60), historical avg peak/trough from summary CSV
8. **Recommended Actions** — zone-based action list plus any caution-triggered items
9. **Methodology** — brief component descriptions; reference to `references/breadth_analysis_methodology.md`

Sources: [skills/market-breadth-analyzer/scripts/report_generator.py:18-355]()

---

## Key Thresholds Reference

| 8MA Level | Interpretation |
|---|---|
| > 0.70 | Very strong — broad rally |
| > 0.60 | Healthy — above-average participation |
| > 0.50 | Neutral — about half of stocks participating |
| > 0.40 | Weakening — below-average participation |
| < 0.40 | Extreme weakness — potential trough formation |
| < 0.20 | Crisis levels — rare, precedes major bottoms |

Sources: [skills/market-breadth-analyzer/references/breadth_analysis_methodology.md:21-29]()

---

## Cross-Skill Integration

The Market Breadth Analyzer is one of five market-level analysis skills. Its outputs are referenced by related skills:

- **Market Top Detector** (see [3.2](#3.2)): Consumes the same TraderMonty breadth CSV data; breadth divergence is one of its six weighted components.
- **CANSLIM Screener** (see [2.2](#2.2)): In Strong/Healthy zones, CANSLIM stock selections have historically higher success rates.
- **Macro Regime Detector** (see [3.3](#3.3)): The breadth zone (Weakening or Critical) combined with the top detector risk level provides corroborating evidence of regime transitions.

Sources: [skills/market-breadth-analyzer/references/breadth_analysis_methodology.md:179-184]()

---

## Limitations

1. **Lagging indicator:** Breadth data reflects completed trading days, not intraday conditions.
2. **S&P 500 only:** Does not cover small caps, international markets, or other asset classes.
3. **No volume context:** The breadth index is price-based only.
4. **CSV update frequency:** Data is updated twice daily via GitHub Actions on the source repository. Data freshness must be verified before relying on scores.
5. **Single-market sector bias:** A few large sectors can dominate the S&P 500 breadth reading.

Sources: [skills/market-breadth-analyzer/references/breadth_analysis_methodology.md:237-244]()

---

# Page: Market Top Detector

# Market Top Detector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/market-top-detector/SKILL.md](skills/market-top-detector/SKILL.md)
- [skills/market-top-detector/references/distribution_day_guide.md](skills/market-top-detector/references/distribution_day_guide.md)
- [skills/market-top-detector/references/historical_tops.md](skills/market-top-detector/references/historical_tops.md)
- [skills/market-top-detector/references/market_top_methodology.md](skills/market-top-detector/references/market_top_methodology.md)
- [skills/market-top-detector/scripts/breadth_csv_client.py](skills/market-top-detector/scripts/breadth_csv_client.py)
- [skills/market-top-detector/scripts/calculators/__init__.py](skills/market-top-detector/scripts/calculators/__init__.py)
- [skills/market-top-detector/scripts/calculators/breadth_calculator.py](skills/market-top-detector/scripts/calculators/breadth_calculator.py)
- [skills/market-top-detector/scripts/calculators/defensive_rotation_calculator.py](skills/market-top-detector/scripts/calculators/defensive_rotation_calculator.py)
- [skills/market-top-detector/scripts/calculators/distribution_day_calculator.py](skills/market-top-detector/scripts/calculators/distribution_day_calculator.py)
- [skills/market-top-detector/scripts/calculators/index_technical_calculator.py](skills/market-top-detector/scripts/calculators/index_technical_calculator.py)
- [skills/market-top-detector/scripts/calculators/leading_stock_calculator.py](skills/market-top-detector/scripts/calculators/leading_stock_calculator.py)
- [skills/market-top-detector/scripts/calculators/math_utils.py](skills/market-top-detector/scripts/calculators/math_utils.py)
- [skills/market-top-detector/scripts/calculators/sentiment_calculator.py](skills/market-top-detector/scripts/calculators/sentiment_calculator.py)
- [skills/market-top-detector/scripts/fmp_client.py](skills/market-top-detector/scripts/fmp_client.py)
- [skills/market-top-detector/scripts/historical_comparator.py](skills/market-top-detector/scripts/historical_comparator.py)
- [skills/market-top-detector/scripts/market_top_detector.py](skills/market-top-detector/scripts/market_top_detector.py)
- [skills/market-top-detector/scripts/report_generator.py](skills/market-top-detector/scripts/report_generator.py)
- [skills/market-top-detector/scripts/scenario_engine.py](skills/market-top-detector/scripts/scenario_engine.py)
- [skills/market-top-detector/scripts/scorer.py](skills/market-top-detector/scripts/scorer.py)
- [skills/market-top-detector/scripts/tests/conftest.py](skills/market-top-detector/scripts/tests/conftest.py)
- [skills/market-top-detector/scripts/tests/test_breadth.py](skills/market-top-detector/scripts/tests/test_breadth.py)
- [skills/market-top-detector/scripts/tests/test_breadth_csv_client.py](skills/market-top-detector/scripts/tests/test_breadth_csv_client.py)
- [skills/market-top-detector/scripts/tests/test_index_technical.py](skills/market-top-detector/scripts/tests/test_index_technical.py)

</details>



## Purpose and Scope

The Market Top Detector skill quantifies the probability of an imminent market top using a 0–100 composite score derived from six weighted component calculators. It targets **tactical 2–8 week signals** preceding 10–20% index corrections.

For multi-month bubble analysis targeting 30%+ declines, see [US Market Bubble Detector](#3.4). For standalone market breadth monitoring, see [Market Breadth Analyzer](#3.1). The TraderMonty breadth CSV data source used here is the same dataset underlying page [3.1](#3.1).

---

## Architecture

The skill is organized around a single orchestrator script (`market_top_detector.py`) coordinating six calculator modules, a composite scoring engine, and several supporting modules.

| File | Role |
|------|------|
| `scripts/market_top_detector.py` | Main orchestrator; CLI entry point |
| `scripts/fmp_client.py` | `FMPClient` — rate-limited FMP API wrapper |
| `scripts/breadth_csv_client.py` | `fetch_breadth_200dma()` — TraderMonty CSV auto-fetcher |
| `scripts/scorer.py` | `calculate_composite_score()`, `detect_follow_through_day()` |
| `scripts/historical_comparator.py` | `compare_to_historical()` — SSD-based historical pattern matching |
| `scripts/scenario_engine.py` | `generate_scenarios()` — what-if sensitivity analysis |
| `scripts/report_generator.py` | `generate_json_report()`, `generate_markdown_report()` |
| `scripts/calculators/distribution_day_calculator.py` | Component 1 (25%) |
| `scripts/calculators/leading_stock_calculator.py` | Component 2 (20%) |
| `scripts/calculators/defensive_rotation_calculator.py` | Component 3 (15%) |
| `scripts/calculators/breadth_calculator.py` | Component 4 (15%) |
| `scripts/calculators/index_technical_calculator.py` | Component 5 (15%) |
| `scripts/calculators/sentiment_calculator.py` | Component 6 (10%) |
| `scripts/calculators/math_utils.py` | `calc_ema()`, `calc_sma()` — shared MA utilities |

Sources: [skills/market-top-detector/scripts/market_top_detector.py:1-60](), [skills/market-top-detector/scripts/calculators/__init__.py:1-20]()

---

**System Data Flow**

```mermaid
flowchart TD
    subgraph INPUTS["Data Inputs"]
        FMP["FMP API"]
        CSV["TraderMonty CSV"]
        CLI["CLI Arguments"]
    end

    subgraph CALCULATORS["scripts/calculators/"]
        C1["distribution_day_calculator.py"]
        C2["leading_stock_calculator.py"]
        C3["defensive_rotation_calculator.py"]
        C4["breadth_calculator.py"]
        C5["index_technical_calculator.py"]
        C6["sentiment_calculator.py"]
    end

    subgraph SCORING["Scoring and Analysis"]
        SCORER["scorer.py"]
        HIST["historical_comparator.py"]
        SCEN["scenario_engine.py"]
        FTD["detect_follow_through_day()"]
    end

    subgraph OUTPUTS["Outputs"]
        JSON["market_top_YYYYMMDD.json"]
        MD["market_top_YYYYMMDD.md"]
    end

    FMP --> C1
    FMP --> C2
    FMP --> C3
    FMP --> C5
    FMP --> C6
    CSV --> C4
    CLI --> C4
    CLI --> C6

    C1 --> SCORER
    C2 --> SCORER
    C3 --> SCORER
    C4 --> SCORER
    C5 --> SCORER
    C6 --> SCORER

    SCORER --> HIST
    SCORER --> SCEN
    SCORER --> FTD

    HIST --> RGEN["report_generator.py"]
    SCEN --> RGEN
    FTD --> RGEN
    SCORER --> RGEN

    RGEN --> JSON
    RGEN --> MD
```

Sources: [skills/market-top-detector/scripts/market_top_detector.py:266-619]()

---

## Three-Phase Execution Workflow

From `SKILL.md`, execution is divided into three phases:

**Phase 1: WebSearch Data Collection**

Claude collects several data points before running the script, because they are not available via FMP:

| Argument | Source | Required |
|----------|--------|----------|
| `--breadth-50dma` | WebSearch (Barchart, etc.) | Required |
| `--put-call` | WebSearch (CBOE) | Required |
| `--vix-term` | WebSearch or FMP auto-detect | Optional |
| `--margin-debt-yoy` | WebSearch (FINRA, 1–2 month lag) | Optional |

The 200DMA breadth value is auto-fetched from the TraderMonty CSV and does not require a WebSearch step (override with `--breadth-200dma`, suppress with `--no-auto-breadth`).

**Phase 2: Script Execution**

The script is invoked as:

```bash
python3 skills/market-top-detector/scripts/market_top_detector.py \
  --api-key $FMP_API_KEY \
  --breadth-50dma 55.0 --breadth-50dma-date 2024-01-15 \
  --put-call 0.67 --put-call-date 2024-01-15 \
  --vix-term contango \
  --output-dir reports/
```

Internally, `main()` executes six labeled steps:

| Step | Code | Description |
|------|------|-------------|
| 1 | FMPClient calls | Fetch S&P 500, QQQ, VIX, leading ETF, sector ETF data |
| 2 | Six calculator calls | Produce one score dict per component |
| 3 | `calculate_composite_score()` | Weighted composite with correlation adjustment |
| 4 | `detect_follow_through_day()` | FTD check when composite ≥ 40 |
| 5 | `compare_to_historical()`, `generate_scenarios()` | Historical pattern match and what-if analysis |
| 6 | `generate_json_report()`, `generate_markdown_report()` | Write output files |

**Phase 3: Present Results**

Claude reads the generated Markdown report and surfaces: composite score, risk zone, data freshness warnings, strongest signal, historical comparison, what-if scenarios, recommended actions, FTD status, and delta vs. previous run.

Sources: [skills/market-top-detector/SKILL.md:49-124](), [skills/market-top-detector/scripts/market_top_detector.py:266-619]()

---

## Data Acquisition

### FMP API Client

`FMPClient` ([skills/market-top-detector/scripts/fmp_client.py:27-190]()) wraps the Financial Modeling Prep v3 API with:

- **Rate limiting**: 300 ms minimum between requests (`RATE_LIMIT_DELAY = 0.3`)
- **Automatic retry**: single retry after 60-second wait on HTTP 429
- **Session caching**: results keyed by `quote_{symbols}` or `prices_{symbol}_{days}` — duplicate calls within a run are free
- **Batch quote**: `get_batch_quotes()` sends up to 5 symbols per request
- **VIX term structure auto-detect**: `get_vix_term_structure()` computes VIX/VIX3M ratio and classifies as `steep_contango` / `contango` / `flat` / `backwardation`

Symbols fetched per run (~33 API calls total):
- Indices: `^GSPC`, `QQQ`, `^VIX`, `^VIX3M`
- Leading ETFs: up to 20-symbol candidate pool (or 8-symbol static basket)
- Sector ETFs: `XLU`, `XLP`, `XLV`, `VNQ`, `XLK`, `XLC`, `XLY`, `QQQ`

### TraderMonty CSV Auto-Fetch

`fetch_breadth_200dma()` ([skills/market-top-detector/scripts/breadth_csv_client.py:24-50]()) fetches from:

```
https://tradermonty.github.io/market-breadth-analysis/market_breadth_data.csv
```

It reads the `Breadth_Index_Raw` column (0.0–1.0 scale) from the latest row, multiplies by 100 to produce a percentage, and checks freshness: data ≤ 5 days old is `is_fresh=True`. If the fetch fails or the CSV is empty, the function returns `None` and the breadth component falls back to a neutral score of 50 with `data_available=False`.

The auto-fetch can be overridden (`--breadth-200dma VALUE`) or disabled (`--no-auto-breadth`).

### Data Freshness Scoring

`compute_data_freshness()` ([skills/market-top-detector/scripts/market_top_detector.py:142-191]()) assigns a confidence factor to each CLI-supplied date:

| Data age | Factor |
|----------|--------|
| ≤ 1 day | 1.00 |
| ≤ 3 days | 0.95 |
| ≤ 7 days | 0.85 |
| > 7 days | 0.70 |

`overall_confidence` is the minimum factor across all supplied dates. This is stored in the report metadata but does not directly reduce the composite score.

Sources: [skills/market-top-detector/scripts/fmp_client.py:27-190](), [skills/market-top-detector/scripts/breadth_csv_client.py:1-110](), [skills/market-top-detector/scripts/market_top_detector.py:142-191]()

---

## Six Component Calculators

**Component-to-Code Mapping**

```mermaid
graph LR
    subgraph COMPONENTS["6-Component System"]
        CC1["Component 1: Distribution Day Count (25%)"]
        CC2["Component 2: Leading Stock Health (20%)"]
        CC3["Component 3: Defensive Sector Rotation (15%)"]
        CC4["Component 4: Market Breadth Divergence (15%)"]
        CC5["Component 5: Index Technical Condition (15%)"]
        CC6["Component 6: Sentiment and Speculation (10%)"]
    end

    subgraph CODE["Calculator Functions"]
        F1["calculate_distribution_days()"]
        F2["calculate_leading_stock_health()"]
        F3["calculate_defensive_rotation()"]
        F4["calculate_breadth_divergence()"]
        F5["calculate_index_technical()"]
        F6["calculate_sentiment()"]
    end

    subgraph PILLARS["Methodological Pillars"]
        P1["ONeil: Institutional Selling"]
        P2["Minervini: Leadership Breakdown"]
        P3["Monty: Capital Rotation"]
        P4["Supplementary: Breadth"]
        P5["Supplementary: Technicals"]
        P6["Supplementary: Sentiment"]
    end

    P1 --> CC1 --> F1
    P2 --> CC2 --> F2
    P3 --> CC3 --> F3
    P4 --> CC4 --> F4
    P5 --> CC5 --> F5
    P6 --> CC6 --> F6
```

Sources: [skills/market-top-detector/scripts/calculators/__init__.py:1-20](), [skills/market-top-detector/SKILL.md:127-136]()

---

### Component 1: Distribution Day Count (25%)

**File:** `calculators/distribution_day_calculator.py`  
**Function:** `calculate_distribution_days(sp500_history, nasdaq_history)`

Implements O'Neil's distribution day rules over a rolling 25-trading-day window.

| Event type | Criteria | Weight |
|-----------|----------|--------|
| Distribution day | Index drops ≥ 0.2% **and** volume > prior day | 1.0 |
| Stalling day | Volume > prior day **and** price gain < 0.1% | 0.5 |

`effective_count = distribution_days + 0.5 × stalling_days`

Both S&P 500 and NASDAQ (QQQ) are counted separately; the **higher** effective count drives the score.

**Clustering amplification**: if distribution events are concentrated in the most recent 5 days (all events in last 5 ÷ total events > 0.5), and there are at least 2 events, the raw score is multiplied by 1.15 (capped at 100).

**Score mapping** (`_score_distribution_days()`):

| Effective count | Score |
|----------------|-------|
| 0 | 0 |
| ≥ 1 | 15 |
| ≥ 2 | 30 |
| ≥ 3 | 55 |
| ≥ 4 | 75 |
| ≥ 5 | 90 |
| ≥ 6 | 100 |

4 distribution days is O'Neil's initial warning threshold; 6+ indicates heavy distribution.

Sources: [skills/market-top-detector/scripts/calculators/distribution_day_calculator.py:1-194](), [skills/market-top-detector/references/distribution_day_guide.md:1-50]()

---

### Component 2: Leading Stock Health (20%)

**File:** `calculators/leading_stock_calculator.py`  
**Function:** `calculate_leading_stock_health(quotes, historical, etf_list)`

Uses a basket of growth/innovation ETFs as a proxy for market leadership quality. Designed on Minervini's observation that leading stocks deteriorate before major indices show weakness.

**ETF Baskets:**

- **Static default** (`DEFAULT_LEADING_ETFS`): `ARKK`, `WCLD`, `IGV`, `XBI`, `SOXX`, `SMH`, `KWEB`, `TAN`
- **Dynamic mode** (`select_dynamic_basket()`): selects top 10 from a 20-ETF `CANDIDATE_POOL` ranked by proximity to 52-week high (price ÷ yearHigh). Falls back to static if fewer than 5 valid quotes. Enabled by default; use `--static-basket` to disable.

**Per-ETF scoring** (`_evaluate_etf()`):

| Signal | Points |
|--------|--------|
| 5–10% below 52wk high | 10 |
| 10–15% below 52wk high | 20 |
| 15–25% below 52wk high | 30 |
| > 25% below 52wk high | 40 |
| Below 50 DMA | 20 |
| Below 200 DMA (or estimated) | 10–20 |
| Lower highs pattern detected | 20 |

**Amplification rule**: if ≥ 60% of evaluated ETFs have a deterioration score ≥ 50, the average score is multiplied by 1.3 (capped at 100). This reflects broad, systemic leadership breakdown.

`data_available` is set `False` if fewer than 75% of requested ETF quotes were returned.

Sources: [skills/market-top-detector/scripts/calculators/leading_stock_calculator.py:1-282]()

---

### Component 3: Defensive Sector Rotation (15%)

**File:** `calculators/defensive_rotation_calculator.py`  
**Function:** `calculate_defensive_rotation(historical, lookback=20)`

Measures capital flow from offensive (growth) sectors into defensive sectors, operationalizing the "Monty" pillar.

| Group | ETFs |
|-------|------|
| Defensive | `XLU`, `XLP`, `XLV`, `VNQ` |
| Offensive | `XLK`, `XLC`, `XLY`, `QQQ` |

**Multi-period analysis** (`MULTI_PERIOD_WEIGHTS`): `{10: 0.2, 20: 0.5, 40: 0.3}`. A weighted average score is computed across all three lookback windows, not just the primary 20-day period.

**Confirmation rule**: if all computed periods show defensive sectors leading, the result is `"confirmed"` (full score up to 100). If only some periods show defensive leadership, the result is `"unconfirmed"` and the score is **capped at 80**.

**Score mapping** (`_score_rotation(relative)`) where `relative = defensive_avg - offensive_avg`:

| Relative performance | Score |
|---------------------|-------|
| ≥ +5.0% | 100 |
| ≥ +3.0% | 80–100 |
| ≥ +1.5% | 60–80 |
| ≥ +0.5% | 40–60 |
| ≥ 0.0% | 20–40 |
| Negative | 0–20 |

`data_available` is `False` if fewer than 75% of ETF fetch attempts succeeded.

Sources: [skills/market-top-detector/scripts/calculators/defensive_rotation_calculator.py:1-221]()

---

### Component 4: Market Breadth Divergence (15%)

**File:** `calculators/breadth_calculator.py`  
**Function:** `calculate_breadth_divergence(breadth_200dma, breadth_50dma, index_distance_from_high_pct)`

Measures the divergence between index price level and underlying market breadth.

**Index proximity gate**: divergence is most meaningful when the index is near its 52-week high (within −5%). When the index is further away (`index_distance_from_high_pct < -5.0`), the raw score is **halved**, since weak breadth during a correction is expected.

**200DMA breadth scoring** (`_score_200dma_breadth()`):

| % of S&P 500 stocks above 200DMA | Score |
|----------------------------------|-------|
| < 40% | 100 |
| 40–50% | 55–100 (linear) |
| 50–60% | 30–55 (linear) |
| 60–70% | 5–30 (linear) |
| ≥ 70% | 5 |

**50DMA supplementary adjustment**:
- If `breadth_50dma < 30%` and index is near highs: +10 pts (extra warning)
- If `breadth_50dma > 70%`: −5 pts (slight relief)

`divergence_detected` flag is set when the index is near highs (`≥ −5%`) and `breadth_200dma < 60`.

If `breadth_200dma` is `None` (auto-fetch failed and no CLI override), the score defaults to 50 with `data_available=False`.

Sources: [skills/market-top-detector/scripts/calculators/breadth_calculator.py:1-119](), [skills/market-top-detector/scripts/breadth_csv_client.py:24-50]()

---

### Component 5: Index Technical Condition (15%)

**File:** `calculators/index_technical_calculator.py`  
**Function:** `calculate_index_technical(sp500_history, qqq_history, sp500_quote, nasdaq_quote)`

Reuses historical data already fetched for Component 1, making no additional API calls.

Per-index scoring via `_evaluate_index()` (checkpoints are additive, max ~75 raw points):

| Checkpoint | Points |
|-----------|--------|
| Price < 21 EMA | +8 |
| Price < 50 EMA | +12 |
| 21 EMA < 50 EMA (bearish crossover) | +10 |
| Price < 200 SMA | +15 |
| Failed rally pattern (`_detect_failed_rally()`) | +10 |
| Lower highs pattern (`_detect_lower_highs()`) | +10 |
| Gap down on volume (`_detect_gap_down()`) | +10 |

EMA calculations use `calc_ema()` from `math_utils.py`, which processes prices in most-recent-first order.

The final component score is the **average** of S&P 500 and NASDAQ raw scores (only indices with `data_available=True` are included). If both are unavailable, defaults to 50.

Sources: [skills/market-top-detector/scripts/calculators/index_technical_calculator.py:1-237](), [skills/market-top-detector/scripts/calculators/math_utils.py:1-62]()

---

### Component 6: Sentiment & Speculation (10%)

**File:** `calculators/sentiment_calculator.py`  
**Function:** `calculate_sentiment(vix_level, put_call_ratio, vix_term_structure, margin_debt_yoy_pct)`

Additive scoring across four sub-signals (total can range from −16 to 100):

| Sub-signal | Max pts | Key thresholds |
|-----------|---------|----------------|
| Put/Call ratio | 35 | < 0.60 → 35pt; < 0.70 → 25pt; < 0.80 → 12pt; ≥ 0.80 → 0pt |
| VIX level | 25 | < 12 → 25pt; < 14 → 17pt; < 16 → 8pt; 16–25 → 0pt; > 25 → −8pt |
| VIX term structure | 25 | `steep_contango` → 25pt; `contango` → 12pt; `flat` → 0pt; `backwardation` → −8pt |
| Margin debt YoY | 15 | > 30% → 15pt; > 20% → 10pt; > 10% → 5pt; ≤ 10% → 0pt |

The final score is clamped to 0–100. VIX is fetched from FMP; the other three come from CLI arguments. If all inputs are `None`, the component returns score 50 with `data_available=False`.

VIX term structure can be auto-detected from FMP (`get_vix_term_structure()` computes the VIX/VIX3M ratio); the CLI `--vix-term` flag overrides this auto-detection.

Sources: [skills/market-top-detector/scripts/calculators/sentiment_calculator.py:1-233]()

---

## Composite Scoring Engine

**File:** `scripts/scorer.py`  
**Function:** `calculate_composite_score(component_scores, data_availability)`

**Composite Scoring Pipeline**

```mermaid
flowchart LR
    subgraph RAW["Raw Component Scores (0-100)"]
        D["distribution_days: 25%"]
        L["leading_stocks: 20%"]
        R["defensive_rotation: 15%"]
        B["breadth_divergence: 15%"]
        I["index_technical: 15%"]
        S["sentiment: 10%"]
    end

    subgraph ADJ["Correlation Adjustment"]
        CORR["_apply_correlation_adjustment()"]
        NOTE["If distribution_days AND defensive_rotation both >= 80, discount defensive_rotation x0.8"]
    end

    subgraph REDIST["Weight Redistribution"]
        AVAIL["data_availability dict"]
        NORM["Redistribute missing weights to available components"]
    end

    subgraph OUT["Output"]
        COMP["composite_score (0-100)"]
        ZONE["zone + risk_budget"]
        DQ["data_quality label"]
        STRONG["strongest_warning"]
        WEAK["weakest_warning"]
    end

    RAW --> CORR
    CORR --> NORM
    AVAIL --> NORM
    NORM --> COMP
    COMP --> ZONE
    COMP --> DQ
    RAW --> STRONG
    RAW --> WEAK
```

Sources: [skills/market-top-detector/scripts/scorer.py:26-204]()

### Correlation Adjustment

`_apply_correlation_adjustment()` ([skills/market-top-detector/scripts/scorer.py:50-87]()) prevents double-counting between correlated components. There is currently one defined pair:

```python
CORRELATION_PAIRS = [("distribution_days", "defensive_rotation")]
CORRELATION_THRESHOLD = 80
CORRELATION_DISCOUNT = 0.8
```

When both `distribution_days` and `defensive_rotation` scores are ≥ 80, the lower-weight component (`defensive_rotation`, at 15%) is multiplied by 0.8 before contributing to the composite. The `correlation_adjustment` list in the output records any discounts applied.

### Weight Redistribution

When `data_availability[component]` is `False`, that component's weight is excluded from the denominator so the remaining components' weights sum to 1.0. This prevents data gaps from systematically deflating the composite score. The `data_quality` label in the output reflects how many components were available:

| Available components | Label |
|---------------------|-------|
| 6 / 6 | `Complete (6/6 components)` |
| 4–5 / 6 | `Partial (N/6) - interpret with caution` |
| < 4 / 6 | `Limited (N/6) - low confidence` |

### Risk Zone Mapping

`_interpret_zone()` ([skills/market-top-detector/scripts/scorer.py:207-275]()) maps the composite score to a zone, risk budget, guidance text, and a list of recommended actions:

| Score | Zone | Risk Budget | Color |
|-------|------|-------------|-------|
| 0–20 | Green (Normal) | 100% | green |
| 21–40 | Yellow (Early Warning) | 80–90% | yellow |
| 41–60 | Orange (Elevated Risk) | 60–75% | orange |
| 61–80 | Red (High Probability Top) | 40–55% | red |
| 81–100 | Critical (Top Formation) | 20–35% | critical |

The `zone_color` field drives the emoji in the Markdown report (`_zone_emoji()` in `report_generator.py`).

Sources: [skills/market-top-detector/scripts/scorer.py:26-275]()

---

## Follow-Through Day Detection

**Function:** `detect_follow_through_day(index_history, composite_score)` in `scorer.py`  
([skills/market-top-detector/scripts/scorer.py:278-457]())

**Activation condition**: composite score ≥ 40 (Orange zone or worse). Below this threshold, returns `applicable=False`.

The algorithm operates on S&P 500 history and implements O'Neil's strict FTD rules:

1. **Find swing low**: scan the most recent 40 trading days for the latest local minimum where the index declined ≥ 3% from a recent high with ≥ 3 down days in the descent.
2. **Rally Day 1**: first session where close > prior close after the swing low.
3. **Count rally days**: count forward from Rally Day 1.
4. **FTD check on days 4–7**: a day qualifies as a Follow-Through Day if gain ≥ 1.5% on volume higher than the prior day.
5. **Rally reset**: if price closes below the swing low, the swing low index and count are reset.

The output includes `ftd_detected`, `rally_day_count`, `swing_low_date`, `swing_low_price`, and a human-readable `reason` string.

Sources: [skills/market-top-detector/scripts/scorer.py:278-457](), [skills/market-top-detector/references/distribution_day_guide.md:73-100]()

---

## Historical Comparator

**File:** `scripts/historical_comparator.py`  
**Function:** `compare_to_historical(current_scores)`

Matches the current component score vector to four historical market top fingerprints using **weighted Sum of Squared Differences (SSD)**:

```
SSD = Σ weight_k × (current_k − historical_k)²
```

Weights match `COMPONENT_WEIGHTS` in `scorer.py`. The lower the SSD, the closer the match.

**Historical reference fingerprints** (median component scores at each top):

| Top | Dist Days | Lead Stocks | Def Rot | Breadth | Tech | Sentiment |
|-----|-----------|-------------|---------|---------|------|-----------|
| 2000 Dot-Com | 90 | 85 | 70 | 95 | 60 | 90 |
| 2007 Financial Crisis | 80 | 75 | 85 | 80 | 70 | 75 |
| 2018 Q4 Correction | 60 | 50 | 40 | 55 | 65 | 55 |
| 2022 Rate Hike Bear | 75 | 90 | 60 | 70 | 80 | 65 |

`_generate_narrative()` highlights components with |difference| ≥ 15 points vs. the closest match.

Sources: [skills/market-top-detector/scripts/historical_comparator.py:1-135](), [skills/market-top-detector/references/historical_tops.md:1-127]()

---

## Scenario Engine

**File:** `scripts/scenario_engine.py`  
**Function:** `generate_scenarios(component_scores, data_availability)`

Generates four what-if scenarios by perturbing the current score vector and re-running `calculate_composite_score()`:

| Scenario | Modification | Purpose |
|----------|-------------|---------|
| Breadth Deterioration | `breadth_divergence` → max(current, 55) | What if breadth worsens? |
| Distribution Reset | `distribution_days` → min(current, 55) | What if distribution days ease? |
| Full Deterioration | 3 weakest components each +20 pts (capped at 100) | Worst-case spread |
| Recovery | 2 strongest warning components each −30 pts (floored at 0) | What if top signals ease? |

Each scenario output includes `new_score`, `new_zone`, and `delta` (score change from current).

Sources: [skills/market-top-detector/scripts/scenario_engine.py:1-124]()

---

## Delta Tracking

`_load_previous_report()` ([skills/market-top-detector/scripts/market_top_detector.py:194-209]()) scans the output directory for `market_top_*.json` files and loads the most recent one (lexicographic sort equals chronological order given the timestamp naming convention).

`_compute_deltas()` ([skills/market-top-detector/scripts/market_top_detector.py:212-263]()) computes per-component and composite deltas:

| |delta| | Direction |
|---------|-----------|
| ≤ 3 | `stable` |
| > 3, positive | `worsening` |
| > 3, negative | `improving` |

If no previous report exists, all directions are `first_run`. The Markdown report renders `↑`, `↓`, or `→` arrows in the Component Scores table when a prior run is available.

Sources: [skills/market-top-detector/scripts/market_top_detector.py:194-263]()

---

## Report Outputs

**File:** `scripts/report_generator.py`

Two files are written per run, timestamped as `market_top_YYYY-MM-DD_HHMMSS.json` and `.md`.

### JSON Report

`generate_json_report()` serializes the full `analysis` dict directly. Top-level keys:

| Key | Contents |
|-----|----------|
| `metadata` | Timestamp, data mode, API stats, CLI inputs, index data, data freshness |
| `composite` | Score, zone, risk_budget, guidance, actions, strongest/weakest warning, data_quality, correlation_adjustment, component_scores breakdown |
| `components` | Raw output from each of the six calculators |
| `follow_through_day` | FTD detection result |
| `historical_comparison` | Closest match, SSD table, narrative |
| `scenarios` | Four what-if scenario results |
| `delta` | Per-component and composite deltas vs. previous run |
| `additional_context` | Unscored `key=value` pairs from `--context` CLI args |

### Markdown Report

`generate_markdown_report()` ([skills/market-top-detector/scripts/report_generator.py:35-436]()) produces a structured report with these sections:

1. **Overall Assessment** — composite score, zone (with color emoji), risk budget, strongest/weakest warning, data quality
2. **Guidance** — blockquoted action text from `_interpret_zone()`
3. **Component Scores** — table with weight, score (text bar), delta arrows (when prior run available), weighted contribution, and signal text
4. **Component Details** — per-component breakdown (distribution events list, ETF deterioration table, sector rotation table, breadth divergence details, index MA levels, sentiment sub-signals)
5. **Follow-Through Day Monitor** — rally day count or FTD detection (shown only when `applicable=True`)
6. **Recommended Actions** — bulleted list from the zone interpretation
7. **Historical Comparison** — closest historical match with SSD table and narrative
8. **What-If Scenarios** — table of four scenarios with score delta
9. **Additional Context** — unscored items from `--context`
10. **Methodology** — brief description of the three pillars

Score bars in the table are rendered by `_score_bar()` using Unicode block characters (`░` through `█`) based on four tiers.

Sources: [skills/market-top-detector/scripts/report_generator.py:1-462]()

---

## Reference Documents

Three reference files ship with the skill:

| File | When to load |
|------|-------------|
| `references/market_top_methodology.md` | First use; full framework and weight rationale |
| `references/distribution_day_guide.md` | Distribution day questions; FTD mechanics |
| `references/historical_tops.md` | Historical context; calibration data for 2000, 2007, 2018, 2022 |

For regular execution these are not required — all scoring logic is embedded in the calculator and scorer modules.

Sources: [skills/market-top-detector/SKILL.md:162-182](), [skills/market-top-detector/references/market_top_methodology.md:1-165]()

---

# Page: Macro Regime Detector

# Macro Regime Detector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/macro-regime-detector/scripts/report_generator.py](skills/macro-regime-detector/scripts/report_generator.py)
- [skills/macro-regime-detector/scripts/scorer.py](skills/macro-regime-detector/scripts/scorer.py)
- [skills/macro-regime-detector/scripts/tests/test_report_generator.py](skills/macro-regime-detector/scripts/tests/test_report_generator.py)
- [skills/macro-regime-detector/scripts/tests/test_scorer.py](skills/macro-regime-detector/scripts/tests/test_scorer.py)

</details>



This page documents the Macro Regime Detector skill: its six input components, composite scoring engine, five regime classifications, confidence assessment, transition probability estimation, and report outputs. The skill operates at a macro, cross-asset level and is intended to identify structural regime transitions over a 1–2 year horizon. For a market-breadth perspective on the same equity market, see the Market Breadth Analyzer ([3.1](#3.1)). For a shorter-term top detection view, see the Market Top Detector ([3.2](#3.2)).

---

## Overview

The Macro Regime Detector combines six cross-asset ratio signals into a single **composite transition score (0–100)** and a **regime classification** chosen from five named regimes. The output answers two questions:

1. *What macro regime is the market currently in?*
2. *Is a regime transition underway, and how far along is it?*

The analysis runs entirely from price data fetched via FMP API (ETF and Treasury rate endpoints), applies a rule-based scoring engine, and produces both a JSON and a Markdown report.

**Pipeline overview diagram:**

```mermaid
flowchart TD
    FMP["FMP API\n(ETF prices + Treasury rates)"]

    subgraph "Component Calculators (scripts/)"
        C1["concentration\ncalculator\n(RSP/SPY)"]
        C2["yield_curve\ncalculator\n(10Y-2Y or SHY/TLT proxy)"]
        C3["credit_conditions\ncalculator\n(HYG/LQD)"]
        C4["size_factor\ncalculator\n(IWM/SPY)"]
        C5["equity_bond\ncalculator\n(SPY/TLT + correlation)"]
        C6["sector_rotation\ncalculator\n(XLY/XLP)"]
    end

    subgraph "scorer.py"
        CS["calculate_composite_score()"]
        CR["classify_regime()"]
        CC["check_regime_consistency()"]
        TP["_calculate_transition_probability()"]
    end

    subgraph "report_generator.py"
        RJ["generate_json_report()"]
        RM["generate_markdown_report()"]
    end

    FMP --> C1 & C2 & C3 & C4 & C5 & C6
    C1 & C2 & C3 & C4 & C5 & C6 --> CS
    C1 & C2 & C3 & C4 & C5 & C6 --> CR
    CR --> CC
    CR --> TP
    CS & CR & CC --> RJ
    CS & CR & CC --> RM
```

Sources: [skills/macro-regime-detector/scripts/scorer.py:1-45](), [skills/macro-regime-detector/scripts/report_generator.py:1-20]()

---

## The Six Input Components

Each component calculator produces a result dict with a common schema: `score` (0–100), `direction` (a string enum), `data_available` (bool), `signal` (text), `crossover` (`type` + `bars_ago`), `roc_3m`, `roc_12m`, `sma_6m`, `sma_12m`, `percentile`, and `current_ratio`.

| Key | Label | Weight | Instruments | Direction Values |
|---|---|---|---|---|
| `concentration` | Market Concentration (RSP/SPY) | 25% | RSP / SPY | `concentrating`, `broadening`, `neutral` |
| `yield_curve` | Yield Curve (10Y-2Y) | 20% | 10Y–2Y spread (or SHY/TLT proxy) | `steepening`, `flattening`, `stable` |
| `credit_conditions` | Credit Conditions (HYG/LQD) | 15% | HYG / LQD | `easing`, `tightening`, `stable` |
| `size_factor` | Size Factor (IWM/SPY) | 15% | IWM / SPY | `small_cap_leading`, `large_cap_leading`, `neutral` |
| `equity_bond` | Equity-Bond (SPY/TLT) | 15% | SPY / TLT + rolling correlation | `risk_on`, `risk_off`, `neutral` |
| `sector_rotation` | Sector Rotation (XLY/XLP) | 10% | XLY / XLP | `risk_on`, `risk_off`, `neutral` |

The `equity_bond` component additionally produces `correlation_regime` (`positive`, `negative`, `near_zero`) that feeds directly into the inflationary regime scorer.

The `yield_curve` component has a fallback: when the Treasury API 10Y–2Y spread is unavailable, the calculator uses the SHY/TLT price ratio as a proxy and sets `data_source = "shy_tlt_proxy"`. The report generator emits a visible warning in that case ([skills/macro-regime-detector/scripts/report_generator.py:199-205]()).

Sources: [skills/macro-regime-detector/scripts/scorer.py:29-45](), [skills/macro-regime-detector/scripts/report_generator.py:190-215]()

---

## Composite Transition Score

`calculate_composite_score()` ([skills/macro-regime-detector/scripts/scorer.py:48-137]()) computes a weighted sum of the six component `score` values. Scores are numbers from 0 to 100 representing *transition signal strength*, not directional polarity.

```
composite = Σ(component_score[k] × COMPONENT_WEIGHTS[k])
```

The result is mapped to a **zone** by `_interpret_zone()`:

| Score Range | Zone | Color Code | Meaning |
|---|---|---|---|
| 0–20 | Stable (No Transition) | green | Current regime well-established |
| 21–40 | Early Signal (Monitoring) | yellow | Minor shifts, not yet actionable |
| 41–60 | Transition Zone (Preparing) | orange | Begin planning portfolio adjustment |
| 61–80 | Active Transition (Repositioning) | red | Execute repositioning plan |
| 81–100 | Confirmed Transition (Completing) | critical | Finalize new regime posture |

The function also identifies:
- `signaling_components`: count of components with `score >= 40`
- `strongest_signal` / `weakest_signal`: the component with max/min score
- `data_quality`: label comparing available vs total components

**Data quality labels:**

| Available | Label |
|---|---|
| 6/6 | `Complete (6/6 components)` |
| 4–5/6 | `Partial (N/6 components) - interpret with caution` |
| ≤ 3/6 | `Limited (N/6 components) - low confidence` |

Sources: [skills/macro-regime-detector/scripts/scorer.py:48-137](), [skills/macro-regime-detector/scripts/scorer.py:530-593]()

---

## Regime Classification

`classify_regime()` ([skills/macro-regime-detector/scripts/scorer.py:140-277]()) selects from five named regimes by scoring each against the observed component directions.

### Regime Scoring Functions

The diagram below maps each scoring function to its evidence rules:

```mermaid
flowchart LR
    subgraph "scorer.py regime scorers"
        SC["_score_concentration_regime()\nconc_dir, size_dir, credit_dir"]
        SB["_score_broadening_regime()\nconc_dir, size_dir, credit_dir, sector_dir"]
        SK["_score_contraction_regime()\ncredit_dir, sector_dir, eb_dir, size_dir"]
        SI["_score_inflationary_regime()\ncorr_regime, eb_dir"]
    end

    SC -->|"concentrating +2\nlarge_cap_leading +2\ncredit stable/easing +1"| CONC["Concentration\n(max 5)"]
    SB -->|"broadening +2\nsmall_cap_leading +2\ncredit stable/easing +1\nrisk_on sector +1"| BROD["Broadening\n(max 6)"]
    SK -->|"tightening +2\nrisk_off sector +2\nrisk_off eb +1\nsmall_cap_leading -1"| CONT["Contraction\n(max 5)"]
    SI -->|"positive corr +3\nnear_zero corr +1\nrisk_off eb +1"| INFL["Inflationary\n(max 4)"]
```

Sources: [skills/macro-regime-detector/scripts/scorer.py:319-378]()

### Transitional Fallback

The `transitional` regime is assigned automatically in two cases ([skills/macro-regime-detector/scripts/scorer.py:222-229]()):

1. **Tied top regimes with low composite**: the two best-scoring regimes are within 1 point of each other, and the quick composite score is below 50.
2. **Spread signals, no clear pattern**: `signaling >= 3` but the best regime score is less than 3.

When tied regimes are detected, both are recorded in `tied_regimes` ([skills/macro-regime-detector/scripts/scorer.py:210-213]()).

### Regime Descriptions and Portfolio Posture

| Regime | `REGIME_DESCRIPTIONS` Key | Typical Signal Pattern | Portfolio Posture |
|---|---|---|---|
| Concentration | `concentration` | RSP/SPY↓, IWM/SPY↓, credit stable | Mega-cap tech/growth; underweight small-caps |
| Broadening | `broadening` | RSP/SPY↑, IWM/SPY↑, credit stable/easing | Add small-/mid-cap; equal-weight; value/cyclical |
| Contraction | `contraction` | Credit tightening, defensive sector rotation, equity-bond risk-off | Raise cash; Treasuries; defensive sectors |
| Inflationary | `inflationary` | Positive stock-bond correlation; both equities and bonds under pressure | Real assets; commodities; short-duration; TIPS |
| Transitional | `transitional` | 3+ components signaling, no clear pattern | Diversify; gradual repositioning; avoid concentrated bets |

Sources: [skills/macro-regime-detector/scripts/scorer.py:280-316]()

---

## Confidence Assessment

After selecting a regime, `classify_regime()` assigns a confidence level based on the winning regime's evidence score, then applies downward caps:

```mermaid
flowchart TD
    BS["best_score"]
    BS -->|">= 4"| H["high"]
    BS -->|">= 3"| M["moderate"]
    BS -->|">= 2"| L["low"]
    BS -->|"< 2"| VL["very_low"]

    H -->|"is_tied == True"| M
    H & M -->|"available_count <= 4"| L
    H & M & L -->|"available_count <= 3"| VL
```

The three capping rules, in order of application ([skills/macro-regime-detector/scripts/scorer.py:232-253]()):
1. **Ambiguous tie**: if two regimes score within 1 point, `high` is downgraded to `moderate`.
2. **4 components available**: `high` and `moderate` are capped to `low`.
3. **3 or fewer components available**: all confidence levels are forced to `very_low`.

Sources: [skills/macro-regime-detector/scripts/scorer.py:232-253]()

---

## Transition Probability

`_calculate_transition_probability()` ([skills/macro-regime-detector/scripts/scorer.py:381-441]()) estimates how likely a regime change is currently in progress.

| Level | Range | Criteria |
|---|---|---|
| `high` | 70–90% | `signaling >= 4` AND `avg_score >= 50` |
| `moderate` | 40–60% | `signaling >= 3` AND `avg_score >= 40` |
| `low` | 20–40% | `signaling >= 2` AND `avg_score >= 30` |
| `minimal` | < 20% | Otherwise |

The function also computes:
- `ambiguous` (bool): whether the second-best regime is within 1 point of the best.
- `from_regime` / `to_regime`: populated when probability is `high` or `moderate` and a directional shift is detectable.

Sources: [skills/macro-regime-detector/scripts/scorer.py:381-441]()

---

## Regime Consistency Check

`check_regime_consistency()` ([skills/macro-regime-detector/scripts/scorer.py:469-505]()) audits whether each component's observed `direction` matches what the classified regime predicts, using the `REGIME_CONSISTENCY` lookup table ([skills/macro-regime-detector/scripts/scorer.py:444-466]()).

Each component is labeled `"consistent"`, `"contradicting"`, or `"neutral"` (when the regime has no expectation for that component, or direction is `"unknown"`). The consistency map is included in the report's Transition Signal Dashboard table as the **Fit** column.

| Regime | Components with Expectations |
|---|---|
| `broadening` | concentration, size_factor, credit_conditions, sector_rotation, equity_bond |
| `concentration` | concentration, size_factor, credit_conditions |
| `contraction` | credit_conditions, sector_rotation, equity_bond |
| `inflationary` | equity_bond |
| `transitional` | *(none — all neutral)* |

Sources: [skills/macro-regime-detector/scripts/scorer.py:444-505]()

---

## Report Generation

The full analysis dict passed to both report functions has the following top-level structure:

```
analysis = {
    "metadata":   { generated_at, api_calls },
    "components": { concentration, yield_curve, credit_conditions,
                    size_factor, equity_bond, sector_rotation },
    "composite":  calculate_composite_score() output,
    "regime":     classify_regime() output + consistency key
}
```

### `generate_json_report()`

Writes the complete `analysis` dict as formatted JSON ([skills/macro-regime-detector/scripts/report_generator.py:11-15]()). All fields are included.

### `generate_markdown_report()`

Produces a structured Markdown document ([skills/macro-regime-detector/scripts/report_generator.py:18-368]()) with five sections:

| Section | Content |
|---|---|
| 1. Current Regime Assessment | Regime label, confidence, composite score, zone, transition probability, data quality, tied-regime notice |
| 2. Transition Signal Dashboard | Table: all 6 components × weight × score × direction × consistency fit × crossover × 3M ROC |
| 3. Component Details | Per-component subsection: ratios, SMAs, ROC, percentile, signal text, yield curve proxy warning if applicable |
| 4. Regime Classification Evidence | Regime scores table with CURRENT marker; evidence list (components with `score >= 40`) |
| 5. Portfolio Posture Recommendations | Regime posture, competing-regime posture (when tied), zone action items, confirmation and invalidation conditions |

When `tied_regimes` is set, Section 5 includes the competing regime's posture from `REGIME_DESCRIPTIONS` and a barbell strategy note ([skills/macro-regime-detector/scripts/report_generator.py:273-291]()).

Score bars in Section 2 are rendered as Unicode block characters via `_score_bar()`:

| Score Range | Bar |
|---|---|
| 80–100 | `████` |
| 60–79 | `███░` |
| 40–59 | `██░░` |
| 20–39 | `█░░░` |
| 0–19 | `░░░░` |

Sources: [skills/macro-regime-detector/scripts/report_generator.py:220-368](), [skills/macro-regime-detector/scripts/report_generator.py:382-393]()

---

## Data Availability and Missing Components

Components with `data_available = False` are handled gracefully throughout the pipeline:

- In `classify_regime()`, direction is treated as `"unknown"` (neutral) and contributes zero to any regime score ([skills/macro-regime-detector/scripts/scorer.py:168-172]()).
- In `calculate_composite_score()`, the score still contributes its weighted share (the caller is expected to pass `0` for unavailable components), but `data_availability` is used only to compute the quality label and count of `missing_components` ([skills/macro-regime-detector/scripts/scorer.py:61-100]()).
- Confidence is hard-capped at `very_low` when ≤ 3 components are available.
- In the Markdown report, unavailable components print only a status line and skip all ratio/momentum fields ([skills/macro-regime-detector/scripts/report_generator.py:166-169]()).

Sources: [skills/macro-regime-detector/scripts/scorer.py:162-172](), [skills/macro-regime-detector/scripts/scorer.py:84-100]()

---

## Detection Method: 3-Layer Transition Signal

Each component calculator uses three techniques to generate its `score` value (documented in the report's Methodology section):

1. **MA Crossover** — 6-month vs 12-month SMA crossover on the ratio. Crossover type is reported as `golden_cross` or `death_cross` with `bars_ago`.
2. **Momentum Shift** — 3-month ROC reversing against the 12-month trend direction, surfaced as `momentum_qualifier` (e.g., `"confirmed"`, `"reversing"`).
3. **Cross-Component** — Composite score incorporating how many components are simultaneously signaling (threshold: `score >= 40`).

The `signaling_components` count produced by both `calculate_composite_score()` and `classify_regime()` is the primary cross-component signal.

Sources: [skills/macro-regime-detector/scripts/scorer.py:192-200](), [skills/macro-regime-detector/scripts/report_generator.py:324-345]()

---

# Page: US Market Bubble Detector

# US Market Bubble Detector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/revisions/bubble-detector-v2.0-revision.md](docs/revisions/bubble-detector-v2.0-revision.md)
- [zip-packages/us-market-bubble-detector.zip](zip-packages/us-market-bubble-detector.zip)

</details>



This page documents the US Market Bubble Detector skill: its three-phase evaluation methodology, bubble indicators, scoring thresholds, and the v2.0 objectivity improvements. This skill operates entirely as a Claude-executed analytical workflow with no server-side automation. For skills that assess market-wide breadth and technical conditions, see the [Market Breadth Analyzer (3.1)](#3.1) and [Market Top Detector (3.2)](#3.2).

---

## Skill Overview

The US Market Bubble Detector evaluates whether a given equity market is exhibiting bubble-like conditions. It produces a numeric score from mandatory quantitative data, then allows a capped qualitative adjustment. The design prioritizes mechanical repeatability over narrative reasoning.

**Skill package location:** `zip-packages/us-market-bubble-detector.zip`  
**Main orchestration file:** `us-market-bubble-detector/SKILL.md`  
**Scoring script:** `us-market-bubble-detector/scripts/bubble_scorer.py`

---

## File Structure

**Skill directory layout:**

```
us-market-bubble-detector/
├── SKILL.md                          # Claude skill definition and workflow
├── CHANGELOG.md                      # Version history
├── scripts/
│   └── bubble_scorer.py              # Quantitative threshold scoring logic
└── references/
    ├── bubble_framework.md           # Core framework theory
    ├── historical_cases.md           # Past bubble case comparisons
    ├── implementation_guide.md       # Step-by-step usage procedures
    ├── quick_reference.md            # Japanese quick reference card
    └── quick_reference_en.md         # English quick reference card
```

Sources: `zip-packages/us-market-bubble-detector.zip`

---

## Three-Phase Evaluation Process

The v2.0 workflow enforces a strict sequence to prevent impression-based scoring from contaminating objective data.

**Evaluation workflow:**

```mermaid
flowchart TD
    START["User triggers\nBubble Detector skill"] --> P1["Phase 1\nMandatory Data Collection"]
    P1 -->|"All 6 data points\nrequired before proceeding"| P2["Phase 2\nQuantitative Scoring\n0 – 12 points"]
    P2 -->|"Mechanical threshold\napplication via bubble_scorer.py"| P3["Phase 3\nQualitative Adjustment\ncapped at +5 points"]
    P3 --> FINAL["Final Score =\nPhase 2 + Phase 3"]
    FINAL --> VERDICT["Verdict and\nPosition Guidance"]

    P1 --> D1["Put / Call ratio"]
    P1 --> D2["VIX / Volatility level"]
    P1 --> D3["Margin balance YoY %"]
    P1 --> D4["Breadth: % above 50 DMA"]
    P1 --> D5["IPO count and\nfirst-day return data"]
    P1 --> D6["Price percentile\nvs historical range"]
```

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:107-125]()

---

### Phase 1: Mandatory Quantitative Data Collection

All six indicators below **must** be collected before Phase 2 scoring begins. Skipping any indicator and substituting an impression is the primary defect the v2.0 revision fixed.

| # | Indicator | Example Data Point |
|---|-----------|-------------------|
| 1 | Put/Call ratio | e.g., 1.54 |
| 2 | VIX / Implied volatility | e.g., 25.44 |
| 3 | Margin balance YoY change | e.g., −2% |
| 4 | Breadth: % of stocks above 50 DMA | e.g., 80%+ |
| 5 | IPO count and first-day return avg | e.g., 12 IPOs, +35% avg first-day |
| 6 | Price percentile vs 10-year range | e.g., 94th percentile |

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:110-117]()

---

### Phase 2: Quantitative Scoring (0 – 12 Points)

`bubble_scorer.py` applies fixed threshold tables to convert raw data into points. Scoring is purely mechanical — no analyst judgment is permitted in this phase.

**Put/Call Ratio threshold table:**

| Put/Call Range | Score | Interpretation |
|----------------|-------|----------------|
| < 0.70 | 2 pts | Excessive call buying; speculative optimism |
| 0.70 – 0.85 | 1 pt | Slightly elevated optimism |
| > 0.85 | 0 pts | Healthy caution; normal risk-off hedging |

**VIX threshold table:**

| Condition | Score | Interpretation |
|-----------|-------|----------------|
| VIX < 12 AND market near highs | 2 pts | Extreme complacency |
| VIX 12–15 AND market near highs | 1 pt | Somewhat suppressed volatility |
| VIX > 15 | 0 pts | Normal volatility range |

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:130-146]()

**Scoring threshold flow through `bubble_scorer.py`:**

```mermaid
flowchart LR
    subgraph "Phase 1 Inputs"
        PC["put_call_ratio"]
        VX["vix_level"]
        MB["margin_balance_yoy"]
        BR["breadth_pct"]
        IP["ipo_stats"]
        PP["price_percentile"]
    end

    subgraph "bubble_scorer.py"
        T1["score_put_call()"]
        T2["score_vix()"]
        T3["score_margin()"]
        T4["score_breadth()"]
        T5["score_ipo()"]
        T6["score_price_percentile()"]
        SUM["sum_quantitative_score()\nmax 12 pts"]
    end

    PC --> T1
    VX --> T2
    MB --> T3
    BR --> T4
    IP --> T5
    PP --> T6
    T1 & T2 & T3 & T4 & T5 & T6 --> SUM
```

Sources: `us-market-bubble-detector/scripts/bubble_scorer.py`, [docs/revisions/bubble-detector-v2.0-revision.md:118-125]()

---

### Phase 3: Qualitative Adjustment (Max +5 Points)

Qualitative signals are permitted only as an additive cap. Three adjustment categories exist, each requiring specific evidence — not general impressions.

| Adjustment | Max Points | Evidence Required |
|------------|-----------|-------------------|
| A: Social Penetration | +2 pts | Direct user reports; "taxi driver" stories are not sufficient |
| B: Media Saturation | +1 pt | Google Trends measured value ≥ 3× year-over-year |
| C: Valuation Narrative | +1 pt | Both high P/E AND identifiable narrative dependence |
| **Total cap** | **+5 pts** | All three combined cannot exceed +5 |

> **Important:** Points must not be added based solely on impressions of news article volume or expert commentary. A specific numerical basis is always required.

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:149-169]()

---

## Scoring Summary

```mermaid
flowchart LR
    Q["Phase 2\nQuantitative\n0–12 pts"] --> TOTAL["Final Score\n= Phase 2 + Phase 3"]
    QA["Phase 3\nQualitative\n0–5 pts"] --> TOTAL
    TOTAL --> Z1["0–3: Normal"]
    TOTAL --> Z2["4–7: Elevated"]
    TOTAL --> Z3["8–12: Warning"]
    TOTAL --> Z4["13+: Euphoria / Bubble"]
```

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:107-125](), `us-market-bubble-detector/references/quick_reference_en.md`

---

## v2.0 Revision: Problems and Solutions

The v2.0 revision was motivated by a documented case where the skill produced a **7-point overestimate** on a Japanese equity bubble assessment.

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:1-103](), [docs/README.md:24-28]()

### Four Problems Identified in v1.0

**Objectivity classification of v1.0 indicators:**

| Indicator | v1.0 Objectivity | Problem |
|-----------|-----------------|---------|
| Mass Penetration | ❌ Subjective | "Taxi driver" unverifiable |
| Media Saturation | ⚠️ Semi-subjective | Numerical collection not enforced |
| New Entrants | ⚠️ Semi-subjective | Account opening data not required |
| IPO Flood | ✅ Objective | Count and first-day returns measurable |
| Leverage | ✅ Objective | Margin balance measurable (but not mandatory) |
| Price Acceleration | ✅ Objective | Percentile-measurable |
| Valuation | ❌ Subjective | "Narrative dependence" is interpretive |
| Correlation & Breadth | ⚠️ Semi-subjective | Measurable but not enforced |

Result: 5 of 8 v1.0 indicators were subjective or semi-subjective.

| # | Problem | Description |
|---|---------|-------------|
| 1 | Non-mandatory data collection | Skipped numerical verification; assigned 2 pts based on impression of "high Takaichi Trade reporting" when measured Google Trends showed only 1.8× YoY |
| 2 | Subjective indicator dominance | 5/8 indicators had no enforced numerical basis |
| 3 | Reporting volume fallacy | Conflated high media reporting with actual bubble conditions; structure data (Put/Call, VIX, margin) showed normal range |
| 4 | Divergence from quantitative frameworks | Impression-based scoring produced 10/16 vs data-based scoring at 3/16 for identical market conditions |

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:4-102]()

### Case Study: Japanese Stocks, October 2025

**Before vs. After the v2.0 revision:**

| Method | Evidence Used | Score | Recommendation |
|--------|--------------|-------|---------------|
| v1.0 (impression-based) | "Many reports", "experts cautious", "4.5% surge" | 10/16 (Euphoria) | 60% position reduction |
| v2.0 (data-based) | Put/Call 1.54, VIX 25.44, Margin YoY −2%, Breadth 80%+ | 3/16 (Normal) | Continue normal investment |

**Score difference: 7 points — a 233% overestimate by v1.0.**

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:193-220]()

---

## Implementation Checklist

The `references/implementation_guide.md` codifies the quality gates enforced at each stage.

**Before evaluation:**
- [ ] Identify data sources for all Phase 1 indicators
- [ ] Understand threshold table for each indicator

**During evaluation:**
- [ ] Collect all 6 quantitative data points
- [ ] Score mechanically using threshold tables in `bubble_scorer.py`
- [ ] Keep qualitative adjustment conservative (recommend ≤ +2 points)

**After evaluation:**
- [ ] Record data source and collection date for each indicator
- [ ] Compare with independent quantitative frameworks
- [ ] Re-verify if score differs by 10+ points from other frameworks

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:173-189](), `us-market-bubble-detector/references/implementation_guide.md`

---

## Reference Materials

| File | Purpose |
|------|---------|
| `references/bubble_framework.md` | Theoretical basis for bubble indicators and their relationships |
| `references/historical_cases.md` | Past bubble episodes with scored retrospective evaluations |
| `references/implementation_guide.md` | Procedural guide: NG examples, OK examples, quality checklist |
| `references/quick_reference_en.md` | Condensed English card: thresholds, score zones, key rules |
| `references/quick_reference.md` | Japanese-language equivalent of the quick reference card |

Sources: `zip-packages/us-market-bubble-detector.zip`, `us-market-bubble-detector/references/`

---

## Lessons Learned

The v2.0 revision documents three cognitive biases that `SKILL.md` and `references/implementation_guide.md` are structured to guard against.

| Bias | Description | Mitigation in v2.0 |
|------|-------------|-------------------|
| Confirmation bias | Collecting only information supporting a pre-formed hypothesis | Phase 1 forces collection of all 6 indicators regardless of direction |
| Availability bias | Overweighting recently observed information (e.g., a single dramatic day) | Mechanical threshold tables prevent single data points from driving score |
| Narrative fallacy | Oversimplifying causal relationships with stories ("reporting is high → bubble") | Phase 3 caps qualitative adjustment at +5; Phase 2 must be completed first |

> *"Without data, you're just another person with an opinion."* — cited in revision document as motivating principle for v2.0.

Sources: [docs/revisions/bubble-detector-v2.0-revision.md:264-283]()

---

## Relationship to Other Market Analysis Skills

```mermaid
flowchart LR
    subgraph "Market Analysis Skills"
        MBA["Market Breadth Analyzer\n(3.1)"]
        MTD["Market Top Detector\n(3.2)"]
        MRD["Macro Regime Detector\n(3.3)"]
        BUB["US Market Bubble Detector\n(3.4)\nbubble_scorer.py"]
        ECF["Economic Calendar Fetcher\n(3.5)"]
    end

    MBA -->|"breadth data\ncan inform Phase 1"| BUB
    MTD -->|"distribution / sentiment\ndata overlaps Phase 1"| BUB
    MRD -->|"regime context\nqualitative Phase 3 input"| BUB
    ECF -->|"event timing\nfor IPO window context"| BUB
```

The bubble detector is **complementary to but distinct from** Market Top Detector ([3.2](#3.2)): the top detector scores near-term distribution signals and leading stock health, while the bubble detector assesses longer-cycle speculative excess through leverage, breadth extremes, and sentiment data. Breadth figures produced by the Market Breadth Analyzer ([3.1](#3.1)) can be directly used as the Phase 1 breadth input.

Sources: `us-market-bubble-detector/SKILL.md`, `docs/revisions/bubble-detector-v2.0-revision.md`

---

# Page: Economic Calendar Fetcher

# Economic Calendar Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/economic-calendar-fetcher/SKILL.md](skills/economic-calendar-fetcher/SKILL.md)
- [skills/economic-calendar-fetcher/scripts/tests/__init__.py](skills/economic-calendar-fetcher/scripts/tests/__init__.py)
- [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py](skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py)

</details>



This page documents the **Economic Calendar Fetcher** skill: its CLI interface, date validation logic, FMP API integration, and the structured output it produces. The skill is self-contained and has no dependency on the analysis layers used by the other market-analysis skills in section [3]().

For skills that analyze the market environment using derived indicators rather than scheduled event data, see [Market Breadth Analyzer](#3.1), [Macro Regime Detector](#3.3), or [US Market Bubble Detector](#3.4). For corporate earnings calendars, those are explicitly out of scope for this skill.

---

## Purpose

The Economic Calendar Fetcher retrieves upcoming macroeconomic events from the [FMP Economic Calendar API](https://financialmodelingprep.com/api/v3/economic_calendar) and generates a structured Markdown report with per-event impact analysis. It is the appropriate tool when a user asks what scheduled data releases, central bank decisions, or macro events fall within a given date window.

**Covered economies:** US, EU, UK, Japan, China, Canada, Australia, Switzerland  
**Covered event types:** Monetary policy, Employment, Inflation (CPI/PPI), GDP, Trade, Housing, Surveys  
**Scope limit:** Maximum 90-day query window per FMP API constraint

---

## Skill Entry Point and Structure

The skill follows the standard layout described in [Skill System Architecture](#1.1).

```
skills/economic-calendar-fetcher/
├── SKILL.md                          # Skill description and workflow
├── scripts/
│   ├── get_economic_calendar.py      # CLI fetch script
│   └── tests/
│       ├── __init__.py
│       └── test_get_economic_calendar.py
└── references/
    └── fmp_api_documentation.md      # FMP endpoint reference
```

Claude loads this skill from the description field in [skills/economic-calendar-fetcher/SKILL.md:2-4](), which keys on phrases like "upcoming economic events", "economic calendar", "FOMC", "CPI release", etc.

Sources: [skills/economic-calendar-fetcher/SKILL.md:1-10]()

---

## CLI Interface: `get_economic_calendar.py`

**`get_economic_calendar.py`** is the only script in this skill. It is invoked directly by Claude Code as a subprocess.

### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--from` | `YYYY-MM-DD` | Today | Start date of the query window |
| `--to` | `YYYY-MM-DD` | Today + 7 days | End date of the query window |
| `--api-key` | string | `FMP_API_KEY` env var | FMP API key |
| `--format` | `json` \| `text` | `json` | Output serialization format |
| `--output` | file path | stdout | Write output to file instead of stdout |

### Example invocations

```bash
# Default: next 7 days, JSON to stdout
python3 skills/economic-calendar-fetcher/scripts/get_economic_calendar.py \
  --api-key YOUR_KEY

# Specific range, text format to file
python3 skills/economic-calendar-fetcher/scripts/get_economic_calendar.py \
  --from 2025-01-01 \
  --to 2025-01-31 \
  --api-key YOUR_KEY \
  --format text \
  --output economic_calendar_2025-01.md

# Using environment variable
export FMP_API_KEY=your_key_here
python3 skills/economic-calendar-fetcher/scripts/get_economic_calendar.py \
  --from 2025-01-15 --to 2025-01-21
```

Sources: [skills/economic-calendar-fetcher/SKILL.md:104-139]()

---

## Exported Functions

The test suite imports three public functions from `get_economic_calendar.py`. These represent the core logic units of the script.

**Function call flow diagram**

```mermaid
flowchart TD
  CLI["CLI entrypoint\n(argparse)"]
  gak["get_api_key()"]
  vdr["validate_date_range(from_date, to_date)"]
  fetch["HTTP fetch\nhttps://financialmodelingprep.com/api/v3/economic_calendar"]
  feo["format_event_output(events, fmt)"]
  out["stdout or --output file"]

  CLI --> gak
  CLI --> vdr
  vdr -->|"valid"| fetch
  gak -->|"key resolved"| fetch
  fetch -->|"JSON array"| feo
  feo --> out
```

Sources: [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:13-17]()

---

### `get_api_key()`

Reads `FMP_API_KEY` from the process environment. Returns the key string if set, or `None` if the variable is absent.

```
get_api_key() -> str | None
```

If `None` is returned and `--api-key` was not supplied on the CLI, the script exits with an error and instructs the user to either set `FMP_API_KEY` or pass the key explicitly.

Sources: [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:56-63]()

---

### `validate_date_range(from_date, to_date)`

```
validate_date_range(from_date: str, to_date: str) -> None
```

Accepts both dates as `YYYY-MM-DD` strings and applies the following checks in order:

| Check | Error raised |
|---|---|
| Both strings parse as valid `YYYY-MM-DD` | `ValueError: Invalid date format` |
| `from_date` ≤ `to_date` | `ValueError: ... after end date` |
| Range ≤ 90 days | `ValueError: ... exceeds maximum of 90 days` |
| Either date in the past | `Warning` to `stderr` (no exception) |

The 90-day cap reflects the FMP API's per-request maximum. The past-date warning is informational — the API does return historical data with `actual` values filled in.

**Validation state diagram**

```mermaid
stateDiagram-v2
  [*] --> ParseDates
  ParseDates --> FormatError: "invalid YYYY-MM-DD"
  ParseDates --> OrderCheck: "parsed OK"
  OrderCheck --> OrderError: "start > end"
  OrderCheck --> RangeCheck: "start <= end"
  RangeCheck --> RangeError: "delta > 90 days"
  RangeCheck --> PastCheck: "delta <= 90 days"
  PastCheck --> WarnPast: "end < today"
  PastCheck --> Valid: "future or mixed"
  WarnPast --> Valid: "warning to stderr"
  FormatError --> [*]
  OrderError --> [*]
  RangeError --> [*]
  Valid --> [*]
```

Sources: [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:71-102]()

---

### `format_event_output(events, fmt)`

```
format_event_output(events: list[dict], fmt: str) -> str
```

Serializes the event list. Supported values of `fmt`:

| `fmt` value | Behavior |
|---|---|
| `"json"` | Returns `json.dumps(events)` — a full JSON array suitable for piping to other tools |
| `"text"` | Returns a human-readable plain-text summary with a `Total: N` header, event names, `Previous:`, `Estimate:`, and conditionally `Actual:` / `Change:` / `Change %:` fields |
| anything else | Raises `ValueError: Unknown output format` |

The `"text"` format omits `Actual:` entirely when the field is `None` (i.e., for future events that have not yet been released). It includes `Actual`, `Change`, and `Change %` only when the corresponding values are non-`None`.

Sources: [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:110-160]()

---

## FMP API Integration

**Endpoint:**

```
GET https://financialmodelingprep.com/api/v3/economic_calendar
    ?from=YYYY-MM-DD&to=YYYY-MM-DD&apikey=YOUR_KEY
```

**Single event object schema:**

```json
{
  "date": "2025-01-15 14:30:00",
  "country": "US",
  "event": "Consumer Price Index (CPI) YoY",
  "currency": "USD",
  "previous": 2.6,
  "estimate": 2.7,
  "actual": null,
  "change": null,
  "impact": "High",
  "changePercentage": null
}
```

`actual`, `change`, and `changePercentage` are `null` for future events and populated once the data is released.

**Free-tier limits:**

| Limit | Value |
|---|---|
| Requests per day | 250 |
| Requests per second | 5 |
| Max date window per request | 90 days |

Error conditions the script handles:

| HTTP status | Meaning | Script behavior |
|---|---|---|
| `401` / `403` | Invalid or missing API key | Exit with user-facing message |
| `429` | Rate limit exceeded | Exponential backoff retry |
| Network error | DNS/TCP failure | Retry with backoff; surface message |

Sources: [skills/economic-calendar-fetcher/SKILL.md:344-370](), [skills/economic-calendar-fetcher/SKILL.md:156-171]()

---

## Impact Level Classification

The `impact` field on each event comes directly from FMP. The skill's workflow layer maps it to market-relevance guidance:

| Impact Level | Typical Events | Typical Intraday Volatility |
|---|---|---|
| `"High"` | FOMC rate decisions, NFP, CPI, GDP | 0.5–2%+ on major indices |
| `"Medium"` | Retail Sales, PMI, Consumer Confidence, Housing | Moderate |
| `"Low"` | Weekly jobless claims (normal range), regional surveys | Minor |

The workflow in [skills/economic-calendar-fetcher/SKILL.md:175-212]() further adjusts the qualitative `Impact Assessment` field in the generated report based on:

- Current macro regime sensitivity (e.g., CPI matters more in a high-inflation environment)
- Divergence between `estimate` and `previous`
- Event clustering on the same day

Sources: [skills/economic-calendar-fetcher/SKILL.md:177-212]()

---

## Six-Step Workflow

Claude executes the skill in six steps defined in [skills/economic-calendar-fetcher/SKILL.md:62-303]():

```mermaid
flowchart LR
  S1["Step 1\nResolve API Key\nget_api_key()"]
  S2["Step 2\nDetermine Date Range\nvalidate_date_range()"]
  S3["Step 3\nExecute get_economic_calendar.py\nHTTP fetch to FMP"]
  S4["Step 4\nParse and Filter Events\n(impact, country, type)"]
  S5["Step 5\nAssess Market Impact\n(per-event analysis)"]
  S6["Step 6\nGenerate Markdown Report\nformat_event_output()"]

  S1 --> S2 --> S3 --> S4 --> S5 --> S6
```

**Date range defaults by natural language input:**

| User phrase | Resolved range |
|---|---|
| *(no date specified)* | Today → Today + 7 days |
| "next week" | Today → Today + 7 days |
| "next two weeks" | Today → Today + 14 days |
| "January 2025" | 2025-01-01 → 2025-01-31 |
| "Q1 2025" | 2025-01-01 → 2025-03-31 |

Sources: [skills/economic-calendar-fetcher/SKILL.md:86-99]()

---

## Output Report Structure

Claude generates a Markdown file named after the queried range:

```
economic_calendar_2025-01-01_to_2025-01-31.md
economic_calendar_2025-01-15_to_2025-01-21.md
economic_calendar_high_impact_2025-01.md     ← when filters applied
```

**Report sections:**

| Section | Contents |
|---|---|
| Header | Period, generation timestamp, total event count, high-impact event count |
| Filters Applied *(optional)* | Impact level, country, events shown vs. total |
| Event Listing | One `##` block per date, one `###` block per event; includes country, time (UTC + ET), previous, estimate, impact assessment, market implications |
| Key Takeaways | Highest-impact days, central bank activity summary, data release schedule, positioning considerations, risk events |

**Event listing block template:**

```markdown
## 2025-01-15 - Wednesday

### Consumer Price Index (CPI) YoY (High Impact)
- **Country:** US (USD)
- **Time:** 14:30 UTC (8:30 AM ET)
- **Previous:** 2.6%
- **Estimate:** 2.7%
- **Impact Assessment:** Very High - Core inflation metric for Fed policy decisions

**Market Implications:**
CPI reading above estimate (>2.7%) likely strengthens hawkish Fed expectations...

---
```

For dense multi-event days, the report may use a Markdown table format instead of the verbose block layout.

Sources: [skills/economic-calendar-fetcher/SKILL.md:217-332]()

---

## Dependencies

The script uses **only the Python standard library** — no third-party packages are required. Python 3.10+ is the minimum version.

This is consistent with the general API integration patterns described in [API Integrations](#1.2), where FMP is accessed via direct HTTP calls without a wrapper library.

Sources: [skills/economic-calendar-fetcher/SKILL.md:58-60]()

---

# Page: Edge Strategy Pipeline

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

# Page: Edge Hint Extractor

# Edge Hint Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/edge_candidate_agent_design.md](docs/edge_candidate_agent_design.md)
- [docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md](docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md)
- [skills/edge-hint-extractor/SKILL.md](skills/edge-hint-extractor/SKILL.md)
- [skills/edge-hint-extractor/references/hints_schema.md](skills/edge-hint-extractor/references/hints_schema.md)
- [skills/edge-hint-extractor/scripts/build_hints.py](skills/edge-hint-extractor/scripts/build_hints.py)
- [skills/edge-hint-extractor/scripts/tests/test_build_hints.py](skills/edge-hint-extractor/scripts/tests/test_build_hints.py)
- [skills/edge-strategy-designer/references/strategy_draft_schema.md](skills/edge-strategy-designer/references/strategy_draft_schema.md)
- [skills/edge-strategy-designer/scripts/design_strategy_drafts.py](skills/edge-strategy-designer/scripts/design_strategy_drafts.py)
- [skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py](skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py)

</details>



This page documents the **Edge Hint Extractor** skill: its role in the edge strategy pipeline, the `build_hints.py` CLI, all processing stages, and the `hints.yaml` output contract.

The Edge Hint Extractor is Stage A of the four-skill pipeline. It consumes raw market observation files and produces structured `hints.yaml` for downstream concept synthesis. For the full pipeline architecture, see [Edge Strategy Pipeline](#4). For how hints are consumed and converted into strategy drafts, see [Edge Strategy Designer](#4.2) and [Edge Candidate Agent](#4.3).

---

## Position in the Pipeline

**Diagram: Edge Hint Extractor in the four-skill pipeline**

```mermaid
flowchart LR
    A["auto_detect_candidates.py\n(edge-candidate-agent)"] --> MS["market_summary.json"]
    A --> AN["anomalies.json"]
    NR["news_reactions.csv/.json\n(manual or external)"] --> BH
    MS --> BH["build_hints.py\n(edge-hint-extractor)"]
    AN --> BH
    LLM["--llm-ideas-cmd\n(optional external process)"] --> BH
    BH --> HY["hints.yaml"]
    HY --> SYN["synthesize_edge_concepts.py\n(edge-concept-synthesizer)"]
    HY --> ADC["auto_detect_candidates.py\n--hints flag (optional)"]
```

Sources: [docs/edge_candidate_agent_design.md:44-56](), [skills/edge-hint-extractor/SKILL.md:1-68]()

---

## CLI Interface

The single entry point is `skills/edge-hint-extractor/scripts/build_hints.py`.

| Argument | Default | Description |
|---|---|---|
| `--market-summary` | `None` | Path to `market_summary.json` (optional) |
| `--anomalies` | `None` | Path to `anomalies.json` (optional) |
| `--news-reactions` | `None` | Path to news reactions CSV or JSON (optional) |
| `--as-of` | `None` | `YYYY-MM-DD` date for filtering news rows |
| `--llm-ideas-cmd` | `None` | Shell command for external LLM ideation (optional) |
| `--max-anomaly-hints` | `8` | Maximum number of anomaly-derived hints |
| `--news-threshold` | `0.06` | Minimum `abs(reaction_1d)` to generate a news hint |
| `--max-total-hints` | `25` | Cap on total hints after deduplication |
| `--output-dir` | `reports/` | Output directory; writes to `<dir>/edge_hint_extractor/hints.yaml` |
| `--output` | `None` | Explicit output path; overrides `--output-dir` |

All inputs are optional. When all are omitted, the script produces an empty hint list with metadata.

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:382-415]()

---

## Processing Pipeline

**Diagram: Internal processing stages of `build_hints.py`**

```mermaid
flowchart TD
    I1["market_summary.json\nread_market_summary()"] --> RL["infer_regime_label()"]
    I2["anomalies.json\nread_anomalies()"] --> RH
    I3["news_reactions.*\nread_news_reactions()"] --> RH
    RL --> RH["build_rule_hints()"]
    RH --> MERGE["rule_hints + llm_hints\n(list concatenation)"]
    I4["--llm-ideas-cmd\ngenerate_llm_hints()"] --> MERGE
    MERGE --> DD["dedupe_hints()\nmax_total_hints cap"]
    DD --> OUT["hints.yaml\n(output_payload)"]
```

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:418-483]()

---

## Regime Inference

`infer_regime_label(market_summary)` [skills/edge-hint-extractor/scripts/build_hints.py:141-153]() determines the regime label used throughout hint generation.

**Lookup order:**

1. If `market_summary["regime_label"]` is a non-empty string, return it as-is (after stripping whitespace).
2. Otherwise, compare `risk_on_score` vs `risk_off_score` from the summary:
   - `risk_on_score >= risk_off_score + 10` → `"RiskOn"`
   - `risk_off_score >= risk_on_score + 10` → `"RiskOff"`
   - Otherwise → `"Neutral"`

The inferred label is also recorded in the output's `meta.regime` field.

---

## Rule-Based Hint Generation

`build_rule_hints()` [skills/edge-hint-extractor/scripts/build_hints.py:191-310]() produces deterministic hints from the three input sources. All produced hints are passed through `normalize_hint()` before being appended.

### Market Summary Hints

| Regime | Hint title | `preferred_entry_family` | `mechanism_tag` |
|---|---|---|---|
| `RiskOn` | `"Breadth-supported breakout regime"` | `pivot_breakout` | `behavior` |
| `RiskOff` | `"Risk-off selectivity"` | _(none)_ | `risk_premium` |
| `Neutral` | _(no hint generated)_ | — | — |

The `pct_above_ma50` and `vol_trend` values from `market_summary` are embedded in the RiskOn observation text.

### Anomaly Hints

Anomalies are sorted by `abs(z)` (falling) and the top `--max-anomaly-hints` entries are processed. Only items with a `symbol` are considered. The `z` field is checked first; `abs_z` is used as a fallback.

| Condition | Hint title pattern | `preferred_entry_family` | `mechanism_tag` |
|---|---|---|---|
| `metric == "gap"` and `z >= 2.5` | `"Positive gap shock in {symbol}"` | `gap_up_continuation` | `behavior` |
| `metric == "gap"` and `z <= -2.5` | `"Downside overreaction watch in {symbol}"` | _(none)_ | `behavior` |
| `metric == "rel_volume"` and `abs(z) >= 2.5` | `"Participation spike in {symbol}"` | `pivot_breakout` | `flow` |

Anomalies that do not match any condition are silently skipped.

### News Reaction Hints

News rows below `abs(reaction_1d) < news_threshold` (default 0.06) are filtered out. Rows are sorted by descending `abs(reaction_1d)` before the threshold check is applied.

| `reaction_1d` sign | Hint title pattern | `preferred_entry_family` | `mechanism_tag` |
|---|---|---|---|
| Positive (`>= 0`) | `"News drift continuation in {symbol}"` | `gap_up_continuation` | `behavior` |
| Negative (`< 0`) | `"News shock reversal in {symbol}"` | _(none)_ | `behavior` |

Date filtering: if `--as-of` is supplied, only rows whose `timestamp` parses to that exact date are included.

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:191-310]()

---

## LLM Augmentation

`generate_llm_hints(llm_command, payload)` [skills/edge-hint-extractor/scripts/build_hints.py:333-357]() handles the optional `--llm-ideas-cmd` path.

**Process:**

1. Splits `llm_command` using `shlex.split`.
2. Invokes the command via `subprocess.run` with a JSON payload on stdin.
3. Raises `HintExtractionError` if the subprocess exits non-zero.
4. Parses stdout as YAML; delegates to `parse_hints_payload()`.

**Payload sent to stdin:**

```json
{
  "as_of": "YYYY-MM-DD",
  "market_summary": { ... },
  "anomalies": [ ... ],    // first 20 entries
  "news_reactions": [ ... ], // first 20 entries
  "instruction": "Generate concise edge hints with fields: title, observation, ..."
}
```

**Expected stdout from LLM command** (either format is accepted by `parse_hints_payload`):

```yaml
# Format 1: bare list
- title: "..."
  observation: "..."

# Format 2: wrapped dict
hints:
  - title: "..."
    observation: "..."
```

If `--llm-ideas-cmd` is not provided, `generate_llm_hints` returns an empty list and the script proceeds with rule-based hints only. LLM failure does not abort execution.

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:333-357](), [skills/edge-hint-extractor/references/hints_schema.md:30-45]()

---

## Hint Normalization

Every raw hint dict—whether from rule logic or LLM output—passes through `normalize_hint()` [skills/edge-hint-extractor/scripts/build_hints.py:156-188]() before entering the pipeline.

**Normalization rules:**

| Field | Source fallback chain | Default |
|---|---|---|
| `title` | `raw["title"]` → `raw["observation"]` | `"untitled_hint"` |
| `observation` | `raw["observation"]` → `title` | _(same as title)_ |
| `preferred_entry_family` | `raw["preferred_entry_family"]` if in `SUPPORTED_ENTRY_FAMILIES` | _(field omitted)_ |
| `symbols` | `raw["symbols"]` list, uppercased, deduped | `[]` |
| `regime_bias` | `raw["regime_bias"]` stripped | `""` |
| `mechanism_tag` | `raw["mechanism_tag"]` stripped | `"behavior"` |

The `preferred_entry_family` field is **omitted** from the output dict entirely when the value is absent or not in `SUPPORTED_ENTRY_FAMILIES`. It is never set to `null`.

---

## `SUPPORTED_ENTRY_FAMILIES`

[skills/edge-hint-extractor/scripts/build_hints.py:17-17]()

```python
SUPPORTED_ENTRY_FAMILIES = {"pivot_breakout", "gap_up_continuation"}
```

This constant acts as a validation gate for `preferred_entry_family` in `normalize_hint`. Any other string—including `"research_only"`—is rejected and the field is omitted. This ensures all hints carrying an entry family signal are directly compatible with the v1 export interface used by the Edge Candidate Agent.

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:17-17](), [docs/edge_candidate_agent_design.md:100-106]()

---

## Deduplication

`dedupe_hints(hints, max_total)` [skills/edge-hint-extractor/scripts/build_hints.py:360-379]() processes the combined `rule_hints + llm_hints` list.

**Deduplication key** is a 5-tuple:

```
(title.lower(), preferred_entry_family.lower(), tuple(symbols_upper), regime_bias.lower(), mechanism_tag.lower())
```

- The first hint with a given key is kept; subsequent duplicates are dropped.
- Processing stops once `max_total` unique hints have been collected.
- Rule hints are prepended (they come first in the combined list), so LLM hints that duplicate rule hints are the ones dropped.

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:360-379]()

---

## Output: `hints.yaml` Contract

**Diagram: `hints.yaml` structure mapped to code fields**

```mermaid
classDiagram
    class hints_yaml {
        +string generated_at_utc
        +string as_of
        +list hints
        +Meta meta
    }
    class Meta {
        +int rule_hints
        +int llm_hints
        +int total_hints
        +string regime
    }
    class Hint {
        +string title
        +string observation
        +string preferred_entry_family
        +list symbols
        +string regime_bias
        +string mechanism_tag
    }
    hints_yaml "1" --> "1" Meta : meta
    hints_yaml "1" --> "*" Hint : hints
```

A complete example:

```yaml
generated_at_utc: "2026-02-22T12:00:00+00:00"
as_of: "2026-02-20"
meta:
  rule_hints: 6
  llm_hints: 3
  total_hints: 9
  regime: RiskOn
hints:
  - title: "Breadth-supported breakout regime"
    observation: "Risk-on regime with pct_above_ma50=0.660 and vol_trend=1.120."
    preferred_entry_family: "pivot_breakout"
    symbols: []
    regime_bias: "RiskOn"
    mechanism_tag: "behavior"
  - title: "Positive gap shock in NVDA"
    observation: "NVDA printed a large positive gap anomaly (z=3.10)."
    preferred_entry_family: "gap_up_continuation"
    symbols: ["NVDA"]
    regime_bias: "RiskOn"
    mechanism_tag: "behavior"
```

The minimum valid `hints.yaml` is `hints: []`.

Sources: [skills/edge-hint-extractor/references/hints_schema.md:1-45](), [skills/edge-hint-extractor/scripts/build_hints.py:465-477]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| Input file listed but not found on disk | Prints `[ERROR] file not found: <path>` and returns exit code `1` |
| JSON parse failure in any input file | Raises `HintExtractionError`; prints error and returns exit code `1` |
| `anomalies.json` is not a JSON list | Raises `HintExtractionError` |
| `market_summary.json` is not a JSON object | Raises `HintExtractionError` |
| `--as-of` is not `YYYY-MM-DD` | Raises `HintExtractionError: invalid --as-of format` |
| LLM command exits non-zero | Raises `HintExtractionError` with stderr/stdout detail |
| LLM stdout is empty | Returns empty list; execution continues |
| News reactions file is neither `.csv` nor `.json` | Raises `HintExtractionError: unsupported news reactions format` |

All `HintExtractionError` exceptions are caught in `main()`, printed to stdout, and result in a non-zero exit. Optional inputs (any of the three data files) may be omitted without error.

Sources: [skills/edge-hint-extractor/scripts/build_hints.py:20-20](), [skills/edge-hint-extractor/scripts/build_hints.py:433-479]()

---

## Quick Reference Commands

Rule-based only (default output path `reports/edge_hint_extractor/hints.yaml`):

```bash
python3 skills/edge-hint-extractor/scripts/build_hints.py \
  --market-summary reports/edge_candidate_auto/market_summary.json \
  --anomalies reports/edge_candidate_auto/anomalies.json \
  --news-reactions reports/news_reactions.csv \
  --as-of 2026-02-20 \
  --output-dir reports/
```

Rule-based with LLM augmentation and explicit output path:

```bash
python3 skills/edge-hint-extractor/scripts/build_hints.py \
  --market-summary reports/edge_candidate_auto/market_summary.json \
  --anomalies reports/edge_candidate_auto/anomalies.json \
  --llm-ideas-cmd "python3 /path/to/llm_ideas_cli.py" \
  --max-total-hints 30 \
  --output reports/edge_hints/hints.yaml
```

Sources: [skills/edge-hint-extractor/SKILL.md:44-63]()

---

# Page: Edge Strategy Designer

# Edge Strategy Designer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/edge_candidate_agent_design.md](docs/edge_candidate_agent_design.md)
- [docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md](docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md)
- [skills/edge-candidate-agent/agents/openai.yaml](skills/edge-candidate-agent/agents/openai.yaml)
- [skills/edge-candidate-agent/references/pipeline_if_v1.md](skills/edge-candidate-agent/references/pipeline_if_v1.md)
- [skills/edge-candidate-agent/references/research_ticket_schema.md](skills/edge-candidate-agent/references/research_ticket_schema.md)
- [skills/edge-candidate-agent/references/signal_mapping.md](skills/edge-candidate-agent/references/signal_mapping.md)
- [skills/edge-candidate-agent/scripts/candidate_contract.py](skills/edge-candidate-agent/scripts/candidate_contract.py)
- [skills/edge-candidate-agent/scripts/export_candidate.py](skills/edge-candidate-agent/scripts/export_candidate.py)
- [skills/edge-candidate-agent/scripts/tests/conftest.py](skills/edge-candidate-agent/scripts/tests/conftest.py)
- [skills/edge-candidate-agent/scripts/tests/test_candidate_contract.py](skills/edge-candidate-agent/scripts/tests/test_candidate_contract.py)
- [skills/edge-candidate-agent/scripts/tests/test_export_candidate.py](skills/edge-candidate-agent/scripts/tests/test_export_candidate.py)
- [skills/edge-strategy-designer/SKILL.md](skills/edge-strategy-designer/SKILL.md)
- [skills/edge-strategy-designer/references/strategy_draft_schema.md](skills/edge-strategy-designer/references/strategy_draft_schema.md)
- [skills/edge-strategy-designer/scripts/design_strategy_drafts.py](skills/edge-strategy-designer/scripts/design_strategy_drafts.py)
- [skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py](skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py)

</details>



This page documents the **Edge Strategy Designer** skill (`skills/edge-strategy-designer`), which is Stage C of the four-skill edge strategy pipeline. It receives abstract edge concepts from the concept synthesizer, converts them into concrete strategy draft YAML files with parameterized entry/exit/risk specifications, and optionally produces exportable ticket files for downstream pipeline validation.

For context on the overall pipeline flow, see the [Edge Strategy Pipeline overview (§4)](). For the upstream skill that produces `edge_concepts.yaml`, see [Edge Hint Extractor (§4.1)]() and Edge Concept Synthesizer. For the downstream skill that consumes exportable tickets, see [Edge Candidate Agent (§4.3)]().

---

## Position in the Pipeline

**Pipeline data flow diagram**

```mermaid
flowchart LR
    A["build_hints.py\n(hints.yaml)"] --> B["synthesize_edge_concepts.py\n(edge_concepts.yaml)"]
    B --> C["design_strategy_drafts.py\n(strategy_drafts/*.yaml)"]
    C --> D["export_candidate.py\n(strategy.yaml + metadata.json)"]
    D --> E["trade-strategy-pipeline\nPhase I"]
    C -->|"exportable_tickets/*.yaml"| D
```

Sources: [docs/edge_candidate_agent_design.md:46-56](), [skills/edge-strategy-designer/SKILL.md:1-65]()

The Edge Strategy Designer's sole script is `design_strategy_drafts.py`. It sits between concept synthesis and pipeline export, transforming concept-level abstractions into testable strategy specifications.

---

## Script Interface

The single entrypoint is `design_strategy_drafts.py`, invoked directly with Python.

### CLI Arguments

| Argument | Required | Default | Description |
|---|---|---|---|
| `--concepts` | Yes | — | Path to `edge_concepts.yaml` |
| `--output-dir` | No | `reports/edge_strategy_drafts` | Directory for draft YAML files |
| `--risk-profile` | No | `balanced` | One of `conservative`, `balanced`, `aggressive` |
| `--variants-per-concept` | No | `2` | Max variants to generate per concept |
| `--exportable-tickets-dir` | No | `None` | If set, writes export-ready ticket YAMLs here |

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:259-287]()

### Example Invocations

Drafts only:
```bash
python3 skills/edge-strategy-designer/scripts/design_strategy_drafts.py \
  --concepts reports/edge_concepts/edge_concepts.yaml \
  --output-dir reports/edge_strategy_drafts \
  --risk-profile balanced
```

Drafts plus exportable tickets:
```bash
python3 skills/edge-strategy-designer/scripts/design_strategy_drafts.py \
  --concepts reports/edge_concepts/edge_concepts.yaml \
  --output-dir reports/edge_strategy_drafts \
  --exportable-tickets-dir reports/edge_strategy_drafts/exportable_tickets \
  --risk-profile conservative
```

Sources: [skills/edge-strategy-designer/SKILL.md:41-58]()

---

## Input Contract: `edge_concepts.yaml`

The script reads `edge_concepts.yaml` using `load_concepts()`. The file must be a YAML mapping containing a `concepts` list. Each concept must have a non-empty `id` field; concepts without an `id` are silently skipped.

The fields consumed per concept are:

| Field path | Used for |
|---|---|
| `id` | Draft ID generation, traceability |
| `title` | Draft `name` field |
| `hypothesis_type` | Time-stop logic, ticket type inference |
| `mechanism_tag` | Passed through to draft and ticket |
| `regime` | Passed through to draft and ticket |
| `strategy_design.export_ready_v1` | Determines variant set |
| `strategy_design.recommended_entry_family` | Entry template selection |
| `support.representative_conditions` | Entry conditions override |
| `abstraction.thesis` | Draft `thesis` field |
| `abstraction.invalidation_signals` | Draft `invalidation_signals` field |

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:99-111](), [docs/edge_candidate_agent_design.md:87-100]()

---

## Core Processing Logic

**Processing flow per concept**

```mermaid
flowchart TD
    LC["load_concepts(path)"] --> loop["for concept in concepts"]
    loop --> RV["resolve_variants(concept, variants_per_concept)"]
    RV --> check{"strategy_design\n.export_ready_v1?"}
    check -->|"True"| export_variants["variants = [core, conservative]"]
    check -->|"False"| research_variants["variants = [research_probe]"]
    export_variants --> for_variant["for variant in variants"]
    research_variants --> for_variant
    for_variant --> RES["resolve_entry_settings(concept)"]
    RES --> fam_check{"recommended_entry_family\nin ENTRY_TEMPLATE?"}
    fam_check -->|"Yes"| use_template["entry_family = pivot_breakout\nor gap_up_continuation"]
    fam_check -->|"No"| fallback["entry_family = research_only\nconditions = []"]
    use_template --> BD["build_draft(concept, variant, risk_profile, as_of)"]
    fallback --> BD
    BD --> write_yaml["write draft YAML"]
    write_yaml --> export_check{"export_ready_v1\nAND exportable_tickets_dir set?"}
    export_check -->|"Yes"| BET["build_export_ticket(draft)"]
    BET --> write_ticket["write ticket YAML"]
    export_check -->|"No"| loop
```

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:114-134](), [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:290-360]()

### `resolve_variants()`

Checks `strategy_design.export_ready_v1` on the concept. If `True`, returns `["core", "conservative"]`; otherwise returns `["research_probe"]`. The result is truncated to `--variants-per-concept`.

[skills/edge-strategy-designer/scripts/design_strategy_drafts.py:114-124]()

### `resolve_entry_settings()`

Looks up `strategy_design.recommended_entry_family` against `ENTRY_TEMPLATE` (which contains entries for `pivot_breakout` and `gap_up_continuation`). If found, returns the family name, its template conditions, and `export_ready=True`. Otherwise returns `"research_only"` with empty conditions and `export_ready=False`.

[skills/edge-strategy-designer/scripts/design_strategy_drafts.py:127-134]()

### `build_draft()`

Assembles the complete strategy draft dict. Key resolution steps:

1. **Entry conditions**: Uses `support.representative_conditions` if non-empty; falls back to `ENTRY_TEMPLATE[family].conditions`.
2. **Risk parameters**: Starts from `RISK_PROFILES[risk_profile]`, then multiplies `risk_per_trade` and `max_positions` by `VARIANT_OVERRIDES[variant].risk_multiplier`.
3. **Time stop**: Set to 20 days for `breakout`/`futures_trigger` hypothesis types, 10 days otherwise.
4. **Draft ID**: Generated by `sanitize_identifier(f"draft_{concept_id}_{variant}")`.

[skills/edge-strategy-designer/scripts/design_strategy_drafts.py:137-220]()

---

## Strategy Draft Schema

Each draft is written as a YAML file to `--output-dir`. The full schema:

```yaml
id: draft_edge_concept_breakout_behavior_riskon_core
as_of: "2026-02-20"
concept_id: edge_concept_breakout_behavior_riskon
variant: core
risk_profile: balanced
name: "Participation-backed trend breakout (core)"
hypothesis_type: breakout
mechanism_tag: behavior
regime: RiskOn
export_ready_v1: true
entry_family: pivot_breakout
entry:
  conditions:
    - close > high20_prev
    - rel_volume >= 1.5
  trend_filter:
    - price > sma_200
    - price > sma_50
    - sma_50 > sma_200
  note: "Use baseline confirmation and trend filter."
exit:
  stop_loss_pct: 0.07
  take_profit_rr: 3.0
  time_stop_days: 20
risk:
  position_sizing: fixed_risk
  risk_per_trade: 0.01
  max_positions: 5
  max_sector_exposure: 0.3
validation_plan:
  period: "2016-01-01 to latest"
  entry_timing: next_open
  hold_days: [5, 20, 60]
  success_criteria:
    - expected_value_after_costs > 0
    - stable across regimes and subperiods
    - passes pipeline phase1 gates
thesis: "..."
invalidation_signals: [...]
```

Sources: [skills/edge-strategy-designer/references/strategy_draft_schema.md:1-43](), [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:180-220]()

---

## Risk Profiles and Variant System

The two-dimensional sizing system applies a base profile then scales it by a variant multiplier.

### Base Risk Profiles (`RISK_PROFILES`)

| Profile | `risk_per_trade` | `max_positions` | `stop_loss_pct` | `take_profit_rr` |
|---|---|---|---|---|
| `conservative` | 0.005 | 3 | 0.05 | 2.2 |
| `balanced` | 0.01 | 5 | 0.07 | 3.0 |
| `aggressive` | 0.015 | 7 | 0.09 | 3.5 |

### Variant Multipliers (`VARIANT_OVERRIDES`)

| Variant | `risk_multiplier` | Entry Note |
|---|---|---|
| `core` | 1.0 | Use baseline confirmation and trend filter |
| `conservative` | 0.75 | Require stricter confirmation before entry |
| `research_probe` | 0.5 | Probe setup with small size for hypothesis validation |

**Effective sizing example (balanced profile)**

```mermaid
flowchart LR
    base["balanced:\nrisk_per_trade=0.01\nmax_positions=5"]
    core_out["core:\nrisk_per_trade=0.0100\nmax_positions=5"]
    cons_out["conservative:\nrisk_per_trade=0.0075\nmax_positions=4"]
    probe_out["research_probe:\nrisk_per_trade=0.0050\nmax_positions=3"]
    base -->|"x1.0"| core_out
    base -->|"x0.75"| cons_out
    base -->|"x0.50"| probe_out
```

`stop_loss_pct` and `take_profit_rr` are **not** multiplied — they come directly from the base profile.

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:43-77](), [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:169-176]()

---

## Entry Family Templates

`EXPORTABLE_FAMILIES` is the set `{"pivot_breakout", "gap_up_continuation"}`. Only concepts with a `recommended_entry_family` in this set receive an `export_ready_v1: true` draft.

`ENTRY_TEMPLATE` defines default conditions and trend filters for each exportable family:

| Family | Default Conditions | Default Trend Filter |
|---|---|---|
| `pivot_breakout` | `close > high20_prev`, `rel_volume >= 1.5`, `close > ma50 > ma200` | `price > sma_200`, `price > sma_50`, `sma_50 > sma_200` |
| `gap_up_continuation` | `gap_up_detected`, `close_above_gap_day_high`, `volume > 2.0 * avg_volume_50` | `price > sma_200`, `price > sma_50`, `sma_50 > sma_200` |

These are used as fallbacks only when `support.representative_conditions` is empty.

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:14-41]()

---

## Export Ticket Generation

When `--exportable-tickets-dir` is provided and a draft has `export_ready_v1: true`, `build_export_ticket()` produces a minimal ticket YAML for consumption by `export_candidate.py` in the Edge Candidate Agent.

**Schema relationship: draft → exportable ticket**

```mermaid
flowchart LR
    draft["strategy_draft.yaml\n(draft_<concept_id>_<variant>)"]
    ticket["exportable_ticket.yaml\n(edge_<concept_id>_<variant>)"]
    export_candidate["export_candidate.py"]
    strategy_yaml["strategy.yaml\n+ metadata.json"]

    draft -->|"build_export_ticket(draft)"| ticket
    ticket -->|"--ticket"| export_candidate
    export_candidate --> strategy_yaml
```

The ticket ID is derived from the draft ID by replacing the `draft_` prefix with `edge_`. Key fields promoted to the ticket:

| Ticket Field | Source |
|---|---|
| `id` | `sanitize_identifier(draft_id.replace("draft_", "edge_"))` |
| `name` | `draft.name` |
| `hypothesis_type` | `draft.hypothesis_type` (inferred if `unknown`) |
| `entry_family` | `draft.entry_family` |
| `mechanism_tag` | `draft.mechanism_tag` |
| `regime` | `draft.regime` |
| `holding_horizon` | Hardcoded `"20D"` |
| `entry.conditions` | `draft.entry.conditions` |
| `entry.trend_filter` | `draft.entry.trend_filter` |
| `risk` | `draft.risk` |
| `exit.stop_loss_pct` | `draft.exit.stop_loss_pct` |
| `exit.take_profit_rr` | `draft.exit.take_profit_rr` |
| `cost_model` | Fixed: `commission_per_share=0.0`, `slippage_bps=5` |

If `hypothesis_type` is `"unknown"` and `entry_family` is `pivot_breakout`, it is corrected to `"breakout"`. If `entry_family` is `gap_up_continuation`, it is corrected to `"earnings_drift"`.

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:223-256](), [skills/edge-strategy-designer/references/strategy_draft_schema.md:40-43]()

---

## `run_manifest.json`

After all drafts are written, a `run_manifest.json` is written to `--output-dir`. It records:

| Field | Description |
|---|---|
| `generated_at_utc` | ISO 8601 UTC timestamp |
| `concepts_file` | Resolved path to input `edge_concepts.yaml` |
| `risk_profile` | The `--risk-profile` argument used |
| `draft_count` | Total draft files written |
| `exportable_ticket_count` | Exportable ticket files written (`0` if `--exportable-tickets-dir` not set) |
| `output_dir` | Resolved `--output-dir` path |
| `exportable_tickets_dir` | Resolved `--exportable-tickets-dir` path, or `null` |

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:339-350]()

---

## Output Directory Layout

```
reports/edge_strategy_drafts/
  run_manifest.json
  draft_<concept_id>_core.yaml
  draft_<concept_id>_conservative.yaml
  draft_<concept_id_2>_research_probe.yaml
  ...
  exportable_tickets/                   ← only if --exportable-tickets-dir is set
    edge_<concept_id>_core.yaml
    edge_<concept_id>_conservative.yaml
```

Sources: [docs/edge_candidate_agent_design.md:327-347](), [skills/edge-strategy-designer/SKILL.md:27-29]()

---

## Error Handling

The script uses a single exception class, `StrategyDesignError`, for unrecoverable conditions. These are printed to stdout as `[ERROR] <message>` and cause the script to exit with code `1`. Conditions that trigger it:

- The concepts file is not a YAML mapping
- The `concepts` list is missing or not a list
- The concepts list is empty after filtering

Individual malformed concepts (missing `id`) are silently skipped by `load_concepts()`.

Sources: [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:80-82](), [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:99-111](), [skills/edge-strategy-designer/scripts/design_strategy_drafts.py:351-353]()

---

## Test Coverage

Tests are in `skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py`. They cover:

- `test_build_draft_export_ready_breakout`: verifies that a concept with `export_ready_v1=True` and `recommended_entry_family=pivot_breakout` produces a draft with `export_ready_v1=True`, correct `entry_family`, correct `risk_per_trade` for `balanced` profile, and a valid exportable ticket with `id` starting `edge_`.
- `test_build_draft_research_probe_for_non_exportable_concept`: verifies that a concept with `export_ready_v1=False` produces `entry_family="research_only"` and `export_ready_v1=False`.

Sources: [skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py:1-68]()

---

# Page: Edge Candidate Agent

# Edge Candidate Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/edge_candidate_agent_design.md](docs/edge_candidate_agent_design.md)
- [docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md](docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md)
- [skills/edge-candidate-agent/SKILL.md](skills/edge-candidate-agent/SKILL.md)
- [skills/edge-candidate-agent/agents/openai.yaml](skills/edge-candidate-agent/agents/openai.yaml)
- [skills/edge-candidate-agent/references/ideation_loop.md](skills/edge-candidate-agent/references/ideation_loop.md)
- [skills/edge-candidate-agent/references/pipeline_if_v1.md](skills/edge-candidate-agent/references/pipeline_if_v1.md)
- [skills/edge-candidate-agent/references/research_ticket_schema.md](skills/edge-candidate-agent/references/research_ticket_schema.md)
- [skills/edge-candidate-agent/references/signal_mapping.md](skills/edge-candidate-agent/references/signal_mapping.md)
- [skills/edge-candidate-agent/scripts/auto_detect_candidates.py](skills/edge-candidate-agent/scripts/auto_detect_candidates.py)
- [skills/edge-candidate-agent/scripts/candidate_contract.py](skills/edge-candidate-agent/scripts/candidate_contract.py)
- [skills/edge-candidate-agent/scripts/export_candidate.py](skills/edge-candidate-agent/scripts/export_candidate.py)
- [skills/edge-candidate-agent/scripts/tests/conftest.py](skills/edge-candidate-agent/scripts/tests/conftest.py)
- [skills/edge-candidate-agent/scripts/tests/test_auto_detect_candidates.py](skills/edge-candidate-agent/scripts/tests/test_auto_detect_candidates.py)
- [skills/edge-candidate-agent/scripts/tests/test_candidate_contract.py](skills/edge-candidate-agent/scripts/tests/test_candidate_contract.py)
- [skills/edge-candidate-agent/scripts/tests/test_export_candidate.py](skills/edge-candidate-agent/scripts/tests/test_export_candidate.py)
- [skills/edge-candidate-agent/scripts/validate_candidate.py](skills/edge-candidate-agent/scripts/validate_candidate.py)
- [skills/edge-strategy-designer/references/strategy_draft_schema.md](skills/edge-strategy-designer/references/strategy_draft_schema.md)
- [skills/edge-strategy-designer/scripts/design_strategy_drafts.py](skills/edge-strategy-designer/scripts/design_strategy_drafts.py)
- [skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py](skills/edge-strategy-designer/scripts/tests/test_design_strategy_drafts.py)
- [zip-packages/edge-candidate-agent.zip](zip-packages/edge-candidate-agent.zip)

</details>



This page documents the **edge-candidate-agent** skill — the final export and validation stage of the edge strategy pipeline. It covers all four scripts in `skills/edge-candidate-agent/scripts/`: `auto_detect_candidates.py`, `export_candidate.py`, `candidate_contract.py`, and `validate_candidate.py`.

This skill can also operate standalone (auto-detect → export → validate in a single run), but in the recommended split workflow it serves only the export/validation stage. For the upstream skills that feed it see [Edge Hint Extractor (4.1)](#4.1), and for the fuller pipeline architecture see [Edge Strategy Pipeline (4)](#4).

---

## Role in the Four-Skill Pipeline

The edge-candidate-agent occupies two distinct positions in the pipeline: it can **generate** raw tickets from OHLCV data (`auto_detect_candidates.py`), and it **always** handles the final export and gate-check before candidates enter `trade-strategy-pipeline` Phase I.

**Pipeline data flow diagram**

```mermaid
flowchart LR
    ohlcv["ohlcv.parquet"]
    hints["hints.yaml"]
    concepts["edge_concepts.yaml"]
    drafts["strategy_drafts/*.yaml"]
    tickets_exp["exportable_tickets/*.yaml"]

    auto["auto_detect_candidates.py"]
    export["export_candidate.py"]
    validate["validate_candidate.py"]

    downstream["trade-strategy-pipeline\nPhase I"]

    ohlcv --> auto
    hints -->|"optional"| auto
    auto -->|"tickets/exportable/*.yaml\ntickets/research_only/*.yaml\nmarket_summary.json\nanomalies.json\ndaily_report.md"| tickets_exp

    concepts --> drafts
    drafts --> tickets_exp
    tickets_exp --> export
    export -->|"strategy.yaml\nmetadata.json"| validate
    validate --> downstream
```

Sources: [skills/edge-candidate-agent/SKILL.md:40-48](), [docs/edge_candidate_agent_design.md:53-60]()

---

## Script Overview

| Script | Primary Role | Key Input | Key Output |
|---|---|---|---|
| `auto_detect_candidates.py` | Scan OHLCV for exportable + research candidates | `ohlcv.parquet` | `tickets/`, `market_summary.json`, `anomalies.json`, `daily_report.md` |
| `export_candidate.py` | Convert ticket YAML to pipeline artifacts | `ticket.yaml` | `strategy.yaml`, `metadata.json` |
| `candidate_contract.py` | Contract helpers and validators | in-memory dict | list of error strings |
| `validate_candidate.py` | Interface + optional pipeline schema check | `strategy.yaml` | pass/fail + error list |

Sources: [skills/edge-candidate-agent/SKILL.md:119-140](), [docs/edge_candidate_agent_design.md:165-178]()

---

## `auto_detect_candidates.py`

This script runs the full OHLCV-based detection pipeline end-to-end. It is invoked as:

```bash
python3 skills/edge-candidate-agent/scripts/auto_detect_candidates.py \
  --ohlcv /path/to/ohlcv.parquet \
  --output-dir reports/edge_candidate_auto \
  --top-n 10 \
  --hints path/to/hints.yaml \
  --export-strategies-dir /path/to/trade-strategy-pipeline/strategies \
  --pipeline-root /path/to/trade-strategy-pipeline
```

### Internal function flow

**auto_detect_candidates.py internal flow diagram**

```mermaid
flowchart TD
    A["parse_as_of_date()"]
    B["read_hints()"]
    C["generate_llm_hints()"]
    D["compute_features()"]
    E["compute_regime()"]
    F["detect_anomalies()"]
    G["scan_candidates()"]
    H["scan_reversal_candidates()"]
    I["build_ticket_payload()"]
    J["render_daily_report()"]
    K["export_candidate() optional"]

    A --> D
    B --> G
    C -->|"--llm-ideas-cmd"| G
    D --> E
    E --> F
    E --> G
    E --> H
    F --> J
    G -->|"exportable tickets"| I
    H -->|"research-only tickets"| I
    I --> J
    I --> K
```

Sources: [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:569-643](), [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:646-771]()

### OHLCV Feature Computation (`compute_features`)

The function `compute_features` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:569-643]() reads a Parquet file with required columns: `symbol`, `timestamp`, `open`, `high`, `low`, `close`, `volume` (defined in `REQUIRED_OHLCV_COLUMNS`).

Per-symbol features computed via pandas rolling windows:

| Feature | Description |
|---|---|
| `ma20`, `ma50`, `ma200` | Simple moving averages (20/50/200-day) |
| `rel_volume` | `volume / vol_avg20` |
| `high20_prev`, `low20_prev` | Prior 20-day high/low (shifted by 1 to exclude current day) |
| `close_pos` | Intraday close position: `(close - low) / (high - low)`, clipped 0–1 |
| `gap` | `open / prev_close - 1` |
| `rs_120` | Relative strength: `close / close.shift(120) - 1` |
| `atr14`, `atr_pct` | 14-day ATR, normalised by close |
| `ret_1d_z`, `rel_volume_z`, `gap_z`, `atr_pct_z` | 60-day rolling z-scores for anomaly detection |

### Regime Classification (`compute_regime`)

`compute_regime` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:646-771]() filters the universe to tradable symbols (min price, min avg volume, MA values present), then constructs two composite scores:

**Regime classification diagram**

```mermaid
flowchart LR
    pct_ma50["pct_above_ma50"]
    pct_ma200["pct_above_ma200"]
    spy_ma200["spy_above_ma200"]
    corr["avg_pair_corr_20"]
    vol["vol_trend = rv20/rv60"]

    risk_on["risk_on_score\n(0–100)"]
    risk_off["risk_off_score\n(0–100)"]
    label["regime_label\nRiskOn / Neutral / RiskOff"]

    pct_ma50 --> risk_on
    pct_ma50 --> risk_off
    pct_ma200 --> risk_on
    spy_ma200 --> risk_on
    spy_ma200 --> risk_off
    corr --> risk_on
    corr --> risk_off
    vol --> risk_on
    vol --> risk_off
    risk_on --> label
    risk_off --> label
```

The rule is:
- `RiskOff` if `risk_off_score >= 65` and `risk_off_score - risk_on_score >= 5`
- `RiskOn` if `risk_on_score >= 65` and `risk_on_score >= risk_off_score`
- `Neutral` otherwise

Sources: [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:735-753]()

### Anomaly Detection (`detect_anomalies`)

`detect_anomalies` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:774-862]() flags per-stock z-scores ≥ 2.0 for `ret_1d`, `rel_volume`, `gap`, and `atr_pct`. It also inserts two market-level composite anomalies:

| Anomaly metric | Trigger condition |
|---|---|
| `riskoff_combo` | `avg_pair_corr >= 0.65` AND `vol_trend >= 1.15` AND `pct_above_ma50 <= 0.40` |
| `breadth_divergence` | `pct_above_ma50 <= 0.35` AND `spy_return_1d > 0.003` (index up, breadth weak) |

Results are sorted by descending `abs_z` and truncated to `top_k`.

### Candidate Scanning (`scan_candidates`)

`scan_candidates` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:865-945]() applies boolean masks to the tradable universe:

**`pivot_breakout` mask:**
- `close > ma50 > ma200`
- `close > high20_prev`
- `rel_volume >= 1.5`
- `close_pos >= 0.55`
- `rs_rank_pct >= 0.70`

**`gap_up_continuation` mask:**
- `gap >= 0.04`
- `rel_volume >= 2.0`
- `close_pos >= 0.50`
- `close > ma50`

Each candidate is scored by `score_breakout_candidate` or `score_gap_candidate` (0–100 scale) and optionally boosted by hint matching.

The two scoring functions are:

| Function | RS weight | Volume weight | Structure weight | Regime component | ATR penalty |
|---|---|---|---|---|---|
| `score_breakout_candidate` | 40 (rs_rank_pct) | 20 (rel_volume) | 20 (breakout_strength) + 10 (close_pos) | +10/+5/−5 | up to −15 |
| `score_gap_candidate` | — | 25 (rel_volume) | 35 (gap) + 20 (close_pos) + 10 (trend) | +8/+4/−8 | up to −10 |

Sources: [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:179-239]()

### Hint Matching Boost

`hint_match_boost` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:155-176]() applies a score bonus when a candidate symbol matches a hint from `hints.yaml`:

- Symbol explicitly listed in hint → **+12 points**
- Hint matches entry family but no specific symbols → **+6 points**
- Total boost capped at **20 points**

### Research-Only Candidates (`scan_reversal_candidates`)

`scan_reversal_candidates` produces `panic_reversal` typed candidates using a different scoring function (`score_reversal_candidate`). These are written to `tickets/research_only/` and carry `research_only: True` in their payload. They are never exported to `strategy.yaml`.

The constant `RESEARCH_ONLY_HYPOTHESES` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:33-40]() lists: `panic_reversal`, `regime_shift`, `sector_x_stock`, `calendar_anomaly`, `news_reaction`, `futures_trigger`.

### Ticket Payload Construction (`build_ticket_payload`)

`build_ticket_payload` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:269-410]() assembles the full ticket dict. Key structural differences between exportable and research-only tickets:

| Field | Exportable ticket | Research-only ticket |
|---|---|---|
| `entry_family` | `"pivot_breakout"` or `"gap_up_continuation"` | absent |
| `entry` | conditions + trend_filter | absent |
| `validation` | `{"method": "full_sample"}` | absent |
| `research_only` | absent | `True` |
| `signal_definition.entry_family` | family name | `"research_only"` |

The `ticket_id` is constructed as: `edge_auto_{family_tag}_{symbol}_{YYYYMMDD}` (sanitized by `sanitize_identifier`).

### Daily Report (`render_daily_report`)

`render_daily_report` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:413-480]() writes a Markdown file (`daily_report.md`) containing:

- Summary header: regime, candidate counts, skipped optional modules
- Market Summary: `pct_above_ma50`, `pct_above_ma200`, `avg_pair_corr_20`, `vol_trend`, `risk_on_score`, `risk_off_score`
- Top anomalies (up to 10)
- Exportable tickets list (id, entry family, score, regime)
- Research-only tickets list (id, hypothesis type, score, symbol)

### Optional LLM Hint Generation (`generate_llm_hints`)

When `--llm-ideas-cmd` is provided, `generate_llm_hints` [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:499-553]() runs the command as a subprocess with a JSON payload on stdin containing `as_of`, `market_summary`, `anomalies`, and an instruction string. The command must return YAML/JSON as either a bare list or `{"hints": [...]}`. Hints are normalized by `normalize_hints` before use.

Sources: [skills/edge-candidate-agent/references/ideation_loop.md:17-33]()

---

## `export_candidate.py`

This script converts a ticket YAML into a `strategy.yaml` + `metadata.json` pair that `trade-strategy-pipeline` Phase I can consume. It is invoked as:

```bash
python3 skills/edge-candidate-agent/scripts/export_candidate.py \
  --ticket path/to/ticket.yaml \
  --strategies-dir /path/to/trade-strategy-pipeline/strategies
```

### Export flow

**export_candidate.py flow diagram**

```mermaid
flowchart TD
    T["ticket.yaml"]
    vtp["validate_ticket_payload()"]
    bss["build_strategy_spec()"]
    vic["validate_interface_contract()"]
    bm["build_metadata()"]
    wy["write_yaml() → strategy.yaml"]
    mj["metadata.json"]
    err["ExportError raised"]

    T --> vtp
    vtp -->|"errors"| err
    vtp -->|"ok"| bss
    bss -->|"spec dict"| vic
    vic -->|"errors"| err
    vic -->|"ok"| bm
    bss --> wy
    bm --> mj
```

Sources: [skills/edge-candidate-agent/scripts/export_candidate.py:218-268]()

### `build_strategy_spec` and `deep_merge`

`build_strategy_spec` [skills/edge-candidate-agent/scripts/export_candidate.py:127-185]() assembles the complete `strategy.yaml` structure. Every top-level block has a default dict that is merged with any ticket overrides via `deep_merge`. This means partial ticket fields are sufficient; unspecified keys fall back to the defaults.

Default constant sources:

| Default constant | Applied to |
|---|---|
| `DEFAULT_UNIVERSE` | `spec["universe"]` |
| `DEFAULT_DATA` | `spec["data"]` |
| `DEFAULT_RISK` | `spec["risk"]` |
| `DEFAULT_COST_MODEL` | `spec["cost_model"]` |
| `DEFAULT_PROMOTION_GATES` | `spec["promotion_gates"]` |
| `DEFAULT_EXIT` | `spec["signals"]["exit"]` |
| `DEFAULT_ENTRY_BY_FAMILY` | `spec["signals"]["entry"]` |
| `DEFAULT_VCP_DETECTION` | `spec["vcp_detection"]` (pivot_breakout only) |
| `DEFAULT_GAP_DETECTION` | `spec["gap_up_detection"]` (gap_up_continuation only) |

`deep_merge` [skills/edge-candidate-agent/scripts/export_candidate.py:116-124]() performs a recursive dict merge: nested dicts are merged key-by-key; scalar values in `override` replace those in `base`.

The ticket may also supply `strategy_overrides` as a top-level dict, which is applied last via `deep_merge` after all other fields are set.

### Phase I Constraints Enforced During Build

`build_strategy_spec` rejects any ticket that specifies:
- `validation.method != "full_sample"` → raises `ExportError`
- `validation.oos_ratio` not null → raises `ExportError`

### `build_metadata`

`build_metadata` [skills/edge-candidate-agent/scripts/export_candidate.py:188-215]() produces the `metadata.json` payload. Key fields:

```yaml
interface_version: "edge-finder-candidate/v1"
candidate_id: "<id>"
generated_at_utc: "2026-02-20T12:00:00Z"
generator:
  name: edge-candidate-agent
  version: "0.1.0"
  source_ticket_path: "/path/to/ticket.yaml"
research_context:
  ticket_id: ...
  hypothesis_type: ...
  mechanism_tag: ...
  holding_horizon: ...
  entry_family: ...
  regime: ...
```

---

## `candidate_contract.py`

This module is the shared contract library imported by both `export_candidate.py` and `validate_candidate.py`. It defines the `edge-finder-candidate/v1` interface.

**candidate_contract.py contract structure diagram**

```mermaid
flowchart LR
    INTERFACE_VERSION["INTERFACE_VERSION\n= edge-finder-candidate/v1"]
    SUPPORTED_ENTRY_FAMILIES["SUPPORTED_ENTRY_FAMILIES\n= {pivot_breakout,\ngap_up_continuation}"]
    REQUIRED_TOP_LEVEL_KEYS["REQUIRED_TOP_LEVEL_KEYS\n= {id, name, universe, signals,\nrisk, cost_model,\nvalidation, promotion_gates}"]

    vtp["validate_ticket_payload(ticket)\n→ list[str]"]
    vic["validate_interface_contract(spec, candidate_id, stage)\n→ list[str]"]
    read_yaml["read_yaml(path) → dict"]
    write_yaml["write_yaml(path, payload)"]

    SUPPORTED_ENTRY_FAMILIES --> vtp
    SUPPORTED_ENTRY_FAMILIES --> vic
    REQUIRED_TOP_LEVEL_KEYS --> vic
    INTERFACE_VERSION -->|"written to metadata.json"| write_yaml
```

Sources: [skills/edge-candidate-agent/scripts/candidate_contract.py:1-174]()

### `validate_ticket_payload`

`validate_ticket_payload` [skills/edge-candidate-agent/scripts/candidate_contract.py:43-68]() checks the minimum schema of a research ticket before export:

- `id`, `hypothesis_type`, `entry_family` must be non-empty strings
- `entry_family` must be in `SUPPORTED_ENTRY_FAMILIES`
- If `validation` is provided: `method` must be `"full_sample"`, `oos_ratio` must be null/absent

### `validate_interface_contract`

`validate_interface_contract` [skills/edge-candidate-agent/scripts/candidate_contract.py:71-167]() checks the generated `strategy.yaml` spec against the full `edge-finder-candidate/v1` contract. Checks include:

| Category | Check |
|---|---|
| Top-level keys | All 8 `REQUIRED_TOP_LEVEL_KEYS` present |
| ID match | `spec["id"] == candidate_id` (folder name must match) |
| Entry type | Must be in `SUPPORTED_ENTRY_FAMILIES`; conditions list non-empty |
| Exit | `stop_loss` required; at least one of `trailing_stop` or `take_profit` |
| Risk bounds | `0 < risk_per_trade <= 0.10`; `max_positions >= 1`; `0 < max_sector_exposure <= 1.0` |
| Validation (phase1) | `method == "full_sample"`; `oos_ratio` null/absent |
| Detection blocks | `pivot_breakout` requires `vcp_detection`; `gap_up_continuation` requires `gap_up_detection` |

---

## `validate_candidate.py`

This script provides a standalone interface-check and optional full pipeline schema validation via `uv run`.

```bash
# Interface contract only
python3 skills/edge-candidate-agent/scripts/validate_candidate.py \
  --strategy /path/to/strategies/my_candidate_v1/strategy.yaml

# Interface contract + pipeline schema
python3 skills/edge-candidate-agent/scripts/validate_candidate.py \
  --strategy /path/to/strategies/my_candidate_v1/strategy.yaml \
  --pipeline-root /path/to/trade-strategy-pipeline \
  --stage phase1
```

### `validate_with_pipeline_uv`

When `--pipeline-root` is supplied, `validate_with_pipeline_uv` [skills/edge-candidate-agent/scripts/validate_candidate.py:31-78]() runs a Python snippet inside the pipeline's `uv run` environment. The snippet:

1. Imports `StrategySpec` and `validate_spec` from the pipeline source
2. Loads the `strategy.yaml` file
3. Constructs a `StrategySpec` and calls `validate_spec(spec, stage=stage)`
4. Prints `{"errors": [...]}` as JSON

The subprocess output is parsed and any errors returned alongside the `validate_interface_contract` results. Both sets of errors are merged; if either fails the script exits with code 1.

`--strict-pipeline` causes the script to fail if `--pipeline-root` is not provided.

Sources: [skills/edge-candidate-agent/scripts/validate_candidate.py:15-86]()

---

## Output Artifact Layout

```
reports/edge_candidate_auto/
├── daily_report.md
├── market_summary.json
├── anomalies.json
├── watchlist.csv
└── tickets/
    ├── exportable/
    │   └── edge_auto_vcp_NVDA_20260220.yaml
    └── research_only/
        └── edge_auto_panic_reversal_XYZ_20260220.yaml

strategies/<candidate_id>/
├── strategy.yaml          ← Phase I spec
└── metadata.json          ← provenance record
```

Sources: [skills/edge-candidate-agent/SKILL.md:29-38](), [docs/edge_candidate_agent_design.md:328-347]()

---

## Exportable vs. Research-Only Hypothesis Types

The signal mapping is codified in `ENTRY_FAMILY_TO_HYPOTHESIS` and `RESEARCH_ONLY_HYPOTHESES` in `auto_detect_candidates.py`, and documented in `references/signal_mapping.md`:

| Hypothesis Type | Export Status | Entry Family | Required Detection Block |
|---|---|---|---|
| `breakout` | Exportable | `pivot_breakout` | `vcp_detection` |
| `earnings_drift` | Exportable | `gap_up_continuation` | `gap_up_detection` |
| `panic_reversal` | Research-only | — | — |
| `regime_shift` | Research-only | — | — |
| `sector_x_stock` | Research-only | — | — |
| `calendar_anomaly` | Research-only | — | — |
| `news_reaction` | Research-only | — | — |
| `futures_trigger` | Research-only | — | — |

Research-only tickets are preserved in `tickets/research_only/` and fed into the concept synthesizer for future re-evaluation. They are never passed to `export_candidate.py`.

Sources: [skills/edge-candidate-agent/references/signal_mapping.md:1-20](), [skills/edge-candidate-agent/scripts/auto_detect_candidates.py:28-40]()

---

## Guardrails

- `export_candidate.py` refuses to overwrite existing artifacts unless `--force` is passed.
- `--dry-run` builds and validates in memory but writes no files.
- The candidate directory name **must** match `strategy.yaml["id"]`; a mismatch is caught by `validate_interface_contract`.
- `interface_version` is always `"edge-finder-candidate/v1"` (defined as `INTERFACE_VERSION` in `candidate_contract.py`).
- Optional modules that produce no input are recorded in `skipped_modules` in the daily report rather than causing failure.

Sources: [skills/edge-candidate-agent/SKILL.md:112-117](), [skills/edge-candidate-agent/scripts/export_candidate.py:257-268]()

---

# Page: Strategy Pivot Designer

# Strategy Pivot Designer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/edge_candidate_agent_design.md](docs/edge_candidate_agent_design.md)
- [docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md](docs/revisions/edge_daily_idea_to_strategy_seed_agent_design_archive_2026-02-23.md)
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
- [skills/strategy-pivot-designer/scripts/tests/test_detect_stagnation.py](skills/strategy-pivot-designer/scripts/tests/test_detect_stagnation.py)
- [skills/strategy-pivot-designer/scripts/tests/test_generate_pivots.py](skills/strategy-pivot-designer/scripts/tests/test_generate_pivots.py)

</details>



This page documents the `strategy-pivot-designer` skill: detecting when a strategy's backtest iteration loop has stalled and generating structurally different strategy proposals to break out of local optima. This skill acts as the feedback mechanism for the broader Edge Strategy Pipeline — for coverage of the upstream skills that produce strategy drafts, see the Edge Strategy Pipeline overview ([4]()), the Edge Strategy Designer ([4.2]()), and the Edge Candidate Agent ([4.3]()).

---

## Position in the Edge Pipeline

The Strategy Pivot Designer sits at the end of the loop. When the external backtest process (backtest-expert) repeatedly scores a strategy without improvement, this skill analyzes the iteration history and proposes structurally different alternatives.

**Diagram: Strategy Pivot Designer in context**

```mermaid
flowchart LR
    A["edge-hint-extractor\nbuild_hints.py"] --> B["edge-concept-synthesizer\nsynthesize_edge_concepts.py"]
    B --> C["edge-strategy-designer\ndesign_strategy_drafts.py"]
    C --> D["edge-candidate-agent\nexport_candidate.py"]
    D --> E["trade-strategy-pipeline\nbacktest-expert"]
    E -->|"backtest eval JSON"| F["strategy-pivot-designer\ndetect_stagnation.py"]
    F -->|"stagnation detected"| G["strategy-pivot-designer\ngenerate_pivots.py"]
    G -->|"pivot drafts"| C
    G -->|"exportable tickets"| D
```

Sources: [skills/strategy-pivot-designer/SKILL.md](), [docs/edge_candidate_agent_design.md:44-56]()

---

## Overview

The skill consists of two scripts that are run in sequence:

| Script | Purpose |
|---|---|
| `detect_stagnation.py` | Accumulate backtest eval results into an iteration history; run four deterministic triggers to diagnose stagnation; emit `pivot_diagnosis_*.json` |
| `generate_pivots.py` | Read a diagnosis + source strategy draft; apply three pivot techniques; rank and select top proposals; emit draft YAMLs, export tickets, and a human-readable report |

Both scripts are self-contained Python 3.9+ programs with no external dependencies beyond `PyYAML`.

Sources: [skills/strategy-pivot-designer/SKILL.md:1-84]()

---

## Script 1: `detect_stagnation.py`

Located at `skills/strategy-pivot-designer/scripts/detect_stagnation.py`.

### Operating Modes

The script has two CLI modes, controlled by whether `--append-eval` is provided.

**Diagram: detect_stagnation.py data flow and function map**

```mermaid
flowchart TD
    subgraph "Append Mode (--append-eval)"
        A1["eval JSON\n(backtest-expert output)"] --> B1["append_eval()"]
        B1 --> C1["iteration_history.json\n{strategy_id, iterations:[]}"]
    end
    subgraph "Detection Mode"
        C1 --> D1["validate_history()"]
        D1 --> E1["run_all_triggers()"]
        E1 --> F1["detect_plateau(iterations, k, threshold)"]
        E1 --> F2["detect_overfitting_proxy(latest_eval)"]
        E1 --> F3["detect_cost_defeat(latest_eval)"]
        E1 --> F4["detect_tail_risk(latest_eval)"]
        F1 & F2 & F3 & F4 --> G1["_determine_recommendation()"]
        G1 --> H1["pivot_diagnosis_*.json"]
    end
```

Sources: [skills/strategy-pivot-designer/scripts/detect_stagnation.py:239-304](), [skills/strategy-pivot-designer/scripts/detect_stagnation.py:311-350]()

### Append Mode

```bash
python3 skills/strategy-pivot-designer/scripts/detect_stagnation.py \
  --append-eval reports/backtest_eval_2026-02-10_120000.json \
  --history reports/iteration_history.json \
  --strategy-id draft_edge_concept_breakout_behavior_riskon_core \
  --changes "Widened stop_loss from 5% to 7%"
```

`append_eval()` [skills/strategy-pivot-designer/scripts/detect_stagnation.py:312-350]() reads the eval JSON, creates or opens the history file, validates that `strategy_id` matches (refusing to mix histories), assigns an auto-incremented `iteration` number, and writes the updated history back to disk.

The history file structure is:

```json
{
  "strategy_id": "<id>",
  "iterations": [
    {
      "iteration": 1,
      "timestamp": "2026-02-10T12:00:00+00:00",
      "changes_from_previous": "Initial run",
      "eval": { "total_score": 45, "dimensions": [...], "red_flags": [...], "inputs": {...} }
    }
  ]
}
```

### Detection Mode

`validate_history()` [skills/strategy-pivot-designer/scripts/detect_stagnation.py:23-61]() checks that `strategy_id` is a non-empty string, `iterations` is a non-empty list, and each iteration's `eval` block contains `total_score`, `dimensions` (each with `name` and `score`), `red_flags`, and `inputs`.

`run_all_triggers()` [skills/strategy-pivot-designer/scripts/detect_stagnation.py:239-304]() runs all four trigger functions against the history and returns a complete diagnosis dict.

### The Four Stagnation Triggers

| Trigger ID | Function | Severity | Minimum Iterations | Condition |
|---|---|---|---|---|
| `improvement_plateau` | `detect_plateau()` | high | K (default 3) | Range of `total_score` over last K iterations < threshold (default 3) |
| `overfitting_proxy` | `detect_overfitting_proxy()` | medium | 2 | Expectancy score ≥ 15 AND Risk Management score ≥ 15 AND Robustness score < 10 AND red flags contain `over_optimized` or `short_test_period` |
| `cost_defeat` | `detect_cost_defeat()` | medium | 2 | `expectancy` < 0.3 AND `profit_factor` < 1.3 AND `slippage_tested` == true |
| `tail_risk` | `detect_tail_risk()` | high | 1 | `max_drawdown_pct` > 35 OR Risk Management dimension score ≤ 5 |

Dimension scores are looked up by `name` field within `eval.dimensions`, not by array index, making the system resilient to future dimension reordering. The helper `get_dimension_score(eval_data, name)` [skills/strategy-pivot-designer/scripts/detect_stagnation.py:68-73]() handles this lookup.

Sources: [skills/strategy-pivot-designer/scripts/detect_stagnation.py:86-205](), [skills/strategy-pivot-designer/references/stagnation_triggers.md]()

### Recommendation Decision Table

`_determine_recommendation()` [skills/strategy-pivot-designer/scripts/detect_stagnation.py:213-236]() evaluates conditions in strict priority order:

| Priority | Condition | Recommendation |
|---|---|---|
| 1 | `iterations >= 3` AND latest `total_score` < 30 AND last-3 scores monotonically non-increasing | `abandon` |
| 2 | At least one trigger fired | `pivot` |
| 3 | None of the above | `continue` |

The `abandon` check fires first so that consistently low-scoring strategies (that may not trip any specific trigger threshold) are not sent into a pivot loop.

The output `pivot_diagnosis_*.json` file contains `strategy_id`, `stagnation_detected` (bool), `triggers_fired` (list), `score_trajectory`, `recommendation`, `iteration_count`, `latest_eval_summary`, and `diagnosed_at_utc`.

Sources: [skills/strategy-pivot-designer/scripts/detect_stagnation.py:213-303](), [skills/strategy-pivot-designer/references/stagnation_triggers.md:89-99]()

---

## Script 2: `generate_pivots.py`

Located at `skills/strategy-pivot-designer/scripts/generate_pivots.py`.

```bash
python3 skills/strategy-pivot-designer/scripts/generate_pivots.py \
  --diagnosis reports/pivot_diagnosis_*.json \
  --strategy reports/edge_strategy_drafts/draft_*.yaml \
  --max-pivots 3 \
  --output-dir reports/
```

### Archetype Catalog (`ARCHETYPE_CATALOG`)

The catalog [skills/strategy-pivot-designer/scripts/generate_pivots.py:18-187]() defines eight canonical strategy archetypes. Each entry specifies its default entry/exit/risk modules, typical failure modes, and which archetypes it can pivot to.

| Archetype ID | `hypothesis_type` | `mechanism_tag` | `entry_family` | Default Horizon |
|---|---|---|---|---|
| `trend_following_breakout` | breakout | behavior | pivot_breakout | 30d |
| `mean_reversion_pullback` | mean_reversion | statistical | research_only | 7d |
| `earnings_drift_pead` | earnings_drift | information | gap_up_continuation | 20d |
| `volatility_contraction` | breakout | structural | pivot_breakout | 25d |
| `regime_conditional_carry` | regime | macro | research_only | 60d |
| `sector_rotation_momentum` | momentum | behavior | research_only | 40d |
| `event_driven_fade` | mean_reversion | information | research_only | 5d |
| `statistical_pairs` | mean_reversion | statistical | research_only | 20d |

`identify_current_archetype(draft)` [skills/strategy-pivot-designer/scripts/generate_pivots.py:315-340]() matches the source strategy draft to an archetype via exact match on `(hypothesis_type, mechanism_tag, entry_family)`, then falls back to partial matches.

Sources: [skills/strategy-pivot-designer/scripts/generate_pivots.py:18-187](), [skills/strategy-pivot-designer/references/strategy_archetypes.md]()

### Three Pivot Techniques

**Diagram: Pivot generation pipeline mapping to functions**

```mermaid
flowchart TD
    D["pivot_diagnosis.json\ntriggers_fired[]"] --> GP["generate_pivots.py\nmain()"]
    S["strategy_draft.yaml\n(source)"] --> GP

    GP --> ID["identify_current_archetype(draft)\n-> source_archetype"]
    ID --> T1["generate_inversions()\nINVERSION_MAP[trigger]"]
    ID --> T2["generate_archetype_switches()\ncompatible_pivots_from[]"]
    ID --> T3["generate_objective_reframes()\nREFRAME_MAP[trigger]"]

    T1 & T2 & T3 --> ALL["all proposals[]"]
    ALL --> RS["rank_and_select()\nQUALITY_TABLE + score_novelty()"]
    RS --> SEL["top-N proposals\n(diversity: max 1 per archetype)"]

    SEL --> RO["pivot_drafts/research_only/*.yaml"]
    SEL --> EX["build_export_ticket_if_eligible()\n-> exportable/*.yaml + ticket*.yaml"]
    SEL --> RPT["pivot_report_*.md\npivot_manifest_*.json"]
```

Sources: [skills/strategy-pivot-designer/scripts/generate_pivots.py:406-700]()

#### Technique 1: Assumption Inversion (`generate_inversions`)

[skills/strategy-pivot-designer/scripts/generate_pivots.py:406-454]()

Uses `INVERSION_MAP` [skills/strategy-pivot-designer/scripts/generate_pivots.py:191-230]() to translate each fired trigger into a set of module-level changes, then generates a draft for each archetype (excluding the source archetype) with those changes applied.

| Trigger | Module | Change |
|---|---|---|
| `cost_defeat` | horizon | Shorten (`time_stop_days` → 7) |
| `cost_defeat` | universe | high_liquidity |
| `tail_risk` | risk | Tighten (`stop_loss_pct` → 0.04, `risk_per_trade` → 0.005) |
| `tail_risk` | structure | market_neutral |
| `improvement_plateau` | signal | volume_based |
| `improvement_plateau` | entry | timing_shift |
| `overfitting_proxy` | complexity | simplify |
| `overfitting_proxy` | validation | extend_period |

#### Technique 2: Archetype Switch (`generate_archetype_switches`)

[skills/strategy-pivot-designer/scripts/generate_pivots.py:457-496]()

Looks up the `compatible_pivots_from` list of the source archetype in `ARCHETYPE_CATALOG` and generates one draft per compatible target archetype. Preserves the source `concept_id` and `thesis`.

**Archetype Compatibility Matrix**

| Source | Compatible Pivot Targets |
|---|---|
| `trend_following_breakout` | mean_reversion_pullback, volatility_contraction, sector_rotation_momentum |
| `mean_reversion_pullback` | trend_following_breakout, volatility_contraction, earnings_drift_pead |
| `earnings_drift_pead` | event_driven_fade, trend_following_breakout, mean_reversion_pullback |
| `volatility_contraction` | trend_following_breakout, mean_reversion_pullback, statistical_pairs |
| `regime_conditional_carry` | sector_rotation_momentum, event_driven_fade, statistical_pairs |
| `sector_rotation_momentum` | trend_following_breakout, regime_conditional_carry, earnings_drift_pead |
| `event_driven_fade` | earnings_drift_pead, mean_reversion_pullback, volatility_contraction |
| `statistical_pairs` | mean_reversion_pullback, volatility_contraction, regime_conditional_carry |

#### Technique 3: Objective Reframe (`generate_objective_reframes`)

[skills/strategy-pivot-designer/scripts/generate_pivots.py:500-561]()

Uses `REFRAME_MAP` [skills/strategy-pivot-designer/scripts/generate_pivots.py:273-297]() to update `success_criteria` and exit adjustments on compatible archetypes without changing the entry mechanism.

| Trigger | Reframe | Exit Adjustment |
|---|---|---|
| `tail_risk` | Drawdown minimization | `stop_loss_pct` → 0.04, `take_profit_rr` → 1.5 |
| `cost_defeat` | Win rate maximization | `stop_loss_pct` → 0.03, `take_profit_rr` → 1.5, `time_stop_days` → 5 |
| `improvement_plateau` | Risk-adjusted return per exposure | No exit change |
| `overfitting_proxy` | Simpler criteria (fewer targets) | No exit change |

The helper `_build_base_draft()` [skills/strategy-pivot-designer/scripts/generate_pivots.py:564-615]() is called by all three generators to construct the base proposal YAML from an archetype's defaults, inheriting `concept_id`, `thesis`, and `invalidation_signals` from the source draft.

Sources: [skills/strategy-pivot-designer/references/pivot_techniques.md](), [skills/strategy-pivot-designer/scripts/generate_pivots.py:191-297]()

### Scoring and Ranking

`rank_and_select()` [skills/strategy-pivot-designer/scripts/generate_pivots.py:621-669]() scores all generated proposals and selects up to `--max-pivots` (default 3).

**Quality Potential** is a heuristic lookup in `QUALITY_TABLE` [skills/strategy-pivot-designer/scripts/generate_pivots.py:233-270]() keyed on `(trigger_id, archetype_id)` returning a score in [0, 1]. Default is 0.3 for unknown pairs.

**Novelty** is the Jaccard distance between the source and target module sets, computed by `score_novelty()` [skills/strategy-pivot-designer/scripts/generate_pivots.py:382-390]() on sets produced by `compute_module_set()` [skills/strategy-pivot-designer/scripts/generate_pivots.py:346-376](). The module set contains `(hypothesis_type, value)`, `(mechanism_tag, value)`, `(regime, value)`, `(entry_family, value)`, `(horizon, short|medium|long)`, `(risk_style, tight|normal|wide)`.

**Combined score** = `0.6 × quality_potential + 0.4 × novelty` [skills/strategy-pivot-designer/scripts/generate_pivots.py:398-400]()

**Sort order**: combined descending → novelty descending → proposal ID alphabetical (deterministic tiebreak).

**Diversity constraint**: At most one proposal per `target_archetype`. If multiple techniques generate proposals for the same archetype, only the highest-scoring one is kept.

Sources: [skills/strategy-pivot-designer/scripts/generate_pivots.py:618-669](), [skills/strategy-pivot-designer/references/pivot_techniques.md:99-134]()

### Export Ticket Eligibility

`build_export_ticket_if_eligible()` [skills/strategy-pivot-designer/scripts/generate_pivots.py:675-710]() returns a ticket YAML only when the proposal's `entry_family` is in `EXPORTABLE_FAMILIES`:

```python
EXPORTABLE_FAMILIES = {"pivot_breakout", "gap_up_continuation"}
```

Proposals with `entry_family == "research_only"` are written only to `pivot_drafts/research_only/` with no accompanying ticket. Exportable proposals are written to `pivot_drafts/exportable/` with both a draft YAML and a `ticket_*.yaml` ready for `edge-candidate-agent/scripts/export_candidate.py`.

Sources: [skills/strategy-pivot-designer/scripts/generate_pivots.py:16-17](), [skills/strategy-pivot-designer/scripts/generate_pivots.py:675-710](), [skills/strategy-pivot-designer/references/pivot_proposal_schema.md:93-97]()

---

## Output Structure

```
{output-dir}/
├── pivot_drafts/
│   ├── research_only/
│   │   └── pivot_{source}_{archetype}_{timestamp}.yaml
│   └── exportable/
│       ├── pivot_{source}_{archetype}_{timestamp}.yaml
│       └── ticket_{source}_{archetype}_{timestamp}.yaml
├── pivot_report_{strategy_id}_{timestamp}.md
└── pivot_manifest_{strategy_id}_{timestamp}.json
```

The `pivot_manifest_*.json` records `generated_at_utc`, `strategy_id`, paths to the diagnosis and strategy files, `triggers_fired`, `total_pivots_generated`, `exportable_count`, `research_only_count`, a `drafts` array with per-proposal paths and scores, and an `errors` list.

Each pivot draft is a `strategy_draft`-compatible YAML (same schema as `design_strategy_drafts.py` output) with an additive `pivot_metadata` block. Downstream tools that do not understand `pivot_metadata` can treat pivot drafts as regular strategy drafts. All pivot drafts use `variant: research_probe` and `risk_per_trade: 0.005` — small size for hypothesis validation.

Sources: [skills/strategy-pivot-designer/references/pivot_proposal_schema.md](), [skills/strategy-pivot-designer/assets/pivot_report_template.md]()

---

## Integration with the Edge Pipeline

**Diagram: Full pivot feedback loop referencing file contracts**

```mermaid
sequenceDiagram
    participant BE as "backtest-expert\nevaluate_backtest.py"
    participant DS as "detect_stagnation.py\nappend_eval()"
    participant IH as "iteration_history.json"
    participant DET as "detect_stagnation.py\nrun_all_triggers()"
    participant DIAG as "pivot_diagnosis_*.json"
    participant GP as "generate_pivots.py"
    participant ECA as "edge-candidate-agent\nexport_candidate.py"
    participant ESD as "edge-strategy-designer\ndesign_strategy_drafts.py"

    BE->>DS: backtest eval JSON
    DS->>IH: append iteration
    IH->>DET: history file
    DET->>DIAG: recommendation=pivot
    DIAG->>GP: diagnosis + source draft YAML
    GP->>ECA: exportable ticket YAML (pivot_breakout/gap_up_continuation)
    GP->>ESD: research_only draft YAML (manual review then re-conceptualize)
```

After `generate_pivots.py` completes:

- **Exportable proposals**: The ticket YAML in `pivot_drafts/exportable/` can be passed directly to `export_candidate.py --ticket` to produce a `strategy.yaml + metadata.json` for the `trade-strategy-pipeline`. This bypasses the full hint → concept → draft chain.
- **Research-only proposals**: The draft YAML should be reviewed and fed back into the pipeline at the concept or draft stage, since these archetypes (`mean_reversion`, `regime`, `momentum`, etc.) do not yet have a v1 interface contract.

The skill is entirely stateless between runs. The only persistent artifact is `iteration_history.json`, which accumulates across backtest cycles.

Sources: [skills/strategy-pivot-designer/SKILL.md:36-44](), [docs/edge_candidate_agent_design.md:180-198](), [skills/strategy-pivot-designer/references/pivot_proposal_schema.md:92-97]()

---

## Prerequisites and CLI Reference

**Prerequisites**: Python 3.9+, `PyYAML`, an iteration history JSON (from accumulated `--append-eval` calls), and a source strategy draft YAML from `edge-strategy-designer`.

### `detect_stagnation.py` CLI

| Argument | Default | Description |
|---|---|---|
| `--history` | required | Path to iteration history JSON |
| `--output-dir` | `reports/` | Directory for diagnosis output |
| `--plateau-k` | 3 | Window size for plateau detection |
| `--plateau-threshold` | 3 | Score range threshold for plateau |
| `--append-eval` | None | Path to eval JSON to append (activates append mode) |
| `--strategy-id` | None | Required when using `--append-eval` |
| `--changes` | `""` | Description of changes from previous iteration |

### `generate_pivots.py` CLI

| Argument | Default | Description |
|---|---|---|
| `--diagnosis` | required | Path to `pivot_diagnosis_*.json` |
| `--strategy` | required | Path to source strategy draft YAML |
| `--max-pivots` | 3 | Maximum proposals to generate |
| `--output-dir` | `reports/` | Base directory for all outputs |

Sources: [skills/strategy-pivot-designer/scripts/detect_stagnation.py:358-397](), [skills/strategy-pivot-designer/scripts/generate_pivots.py:714-750]()

---

# Page: Kanchi Dividend System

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

# Page: Kanchi Dividend SOP

# Kanchi Dividend SOP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/kanchi-dividend-review-monitor/SKILL.md](skills/kanchi-dividend-review-monitor/SKILL.md)
- [skills/kanchi-dividend-sop/SKILL.md](skills/kanchi-dividend-sop/SKILL.md)
- [skills/kanchi-dividend-sop/references/default-thresholds.md](skills/kanchi-dividend-sop/references/default-thresholds.md)
- [skills/kanchi-dividend-sop/references/valuation-and-one-off-checks.md](skills/kanchi-dividend-sop/references/valuation-and-one-off-checks.md)
- [skills/kanchi-dividend-sop/scripts/build_entry_signals.py](skills/kanchi-dividend-sop/scripts/build_entry_signals.py)
- [skills/kanchi-dividend-sop/scripts/build_sop_plan.py](skills/kanchi-dividend-sop/scripts/build_sop_plan.py)
- [skills/kanchi-dividend-sop/scripts/tests/conftest.py](skills/kanchi-dividend-sop/scripts/tests/conftest.py)
- [skills/kanchi-dividend-sop/scripts/tests/test_build_entry_signals.py](skills/kanchi-dividend-sop/scripts/tests/test_build_entry_signals.py)
- [skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py](skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py)
- [skills/kanchi-dividend-us-tax-accounting/SKILL.md](skills/kanchi-dividend-us-tax-accounting/SKILL.md)
- [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py)

</details>



This page documents the **Kanchi Dividend SOP** skill (`kanchi-dividend-sop`), which translates the Japanese かんち式配当投資 (Kanchi-style dividend investing) methodology into a deterministic, repeatable workflow for US equities. It covers the 8-step screening workflow, the two automation scripts (`build_sop_plan.py` and `build_entry_signals.py`), FMP API data normalization, and the three entry signal statuses.

This skill is the **entry point** for the broader Kanchi system. After it produces a screened candidate list and entry plan, outputs are handed off to two downstream skills:
- For ongoing anomaly detection, see [Kanchi Dividend Review Monitor](#5.2).
- For distribution classification and account placement, see [Kanchi Dividend Tax Accounting](#5.3).

---

## Position in the Kanchi System

**Skill interaction and data flow diagram**

```mermaid
flowchart TD
    DS1["screen_dividend_stocks.py\n(value-dividend-screener)"]
    DS2["screen_dividend_growth_rsi.py\n(dividend-growth-pullback-screener)"]
    MANUAL["user-provided ticker list"]

    subgraph SOP["kanchi-dividend-sop"]
        BSP["build_sop_plan.py"]
        BES["build_entry_signals.py"]
    end

    DS1 --> BSP
    DS2 --> BSP
    MANUAL --> BSP
    BSP --> BES

    BES --> MONITOR["kanchi-dividend-review-monitor\nbuild_review_queue.py"]
    BES --> TAX["kanchi-dividend-us-tax-accounting\nbuild_tax_planning_sheet.py"]
```

Sources: [skills/kanchi-dividend-sop/SKILL.md:1-171]()

---

## 8-Step Screening Workflow

The SKILL.md workflow is divided into eight sequential steps. Each step either gates candidates or annotates them with structured evidence.

**Workflow pipeline diagram**

```mermaid
flowchart LR
    S1["Step 1\nDefine mandate"]
    S2["Step 2\nBuild universe"]
    S3["Step 3\nKanchi Step 1\nyield filter"]
    S4["Step 4\nKanchi Step 2\ngrowth & safety"]
    S5["Step 5\nKanchi Step 3\nvaluation"]
    S6["Step 6\nKanchi Step 4\none-off events"]
    S7["Step 7\nKanchi Step 5\nentry planning"]
    S8["Step 8\nProduce outputs"]

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8
```

Sources: [skills/kanchi-dividend-sop/SKILL.md:47-142]()

### Step 1 — Define Mandate

Before any screening, the following parameters are locked:

| Parameter | Examples |
|---|---|
| Objective | Current cash income vs. dividend growth |
| Max positions / position-size cap | e.g. 15–30 positions, ≤8% per position |
| Allowed instruments | Stock only, or include REIT / BDC / ETF |
| Account type context | Taxable vs. IRA-like |

Baseline values are loaded from `skills/kanchi-dividend-sop/references/default-thresholds.md` unless overridden by the user. Three named profiles adjust thresholds:

| Profile | Yield floor | Safety bias |
|---|---|---|
| `income_now` | 4.0% | Tight |
| `balanced` | 3.0–3.5% | Medium |
| `growth_first` | 1.5–2.5% | High quality first |

Sources: [skills/kanchi-dividend-sop/SKILL.md:47-57](), [skills/kanchi-dividend-sop/references/default-thresholds.md:1-57]()

### Step 2 — Build Investable Universe

Tickers are drawn from three prioritized sources:

1. Output of `skills/value-dividend-screener/scripts/screen_dividend_stocks.py`
2. Output of `skills/dividend-growth-pullback-screener/scripts/screen_dividend_growth_rsi.py`
3. User-provided broker export or manual list

Tickers are split into two risk buckets:

| Bucket | Content |
|---|---|
| `core` | Long dividend growth names (Dividend Aristocrats style) |
| `satellite` | Higher-yield sectors: utilities, telecom, REITs |

See [Dividend Screeners](#2.3) for details on the upstream screening scripts.

Sources: [skills/kanchi-dividend-sop/SKILL.md:59-69]()

### Step 3 — Kanchi Step 1: Yield Filter with Trap Flag

Primary rule: `forward_dividend_yield >= 3.5%`

Trap controls add two annotations before a `PASS` is issued:

| Condition | Flag |
|---|---|
| Yield ≥ 8% | `deep-dive-required` |
| Sudden payout jump | Potential special dividend artifact |

Output per ticker: `PASS`, `FAIL`, or `PASS` + `deep-dive-required`.

Sources: [skills/kanchi-dividend-sop/SKILL.md:71-82](), [skills/kanchi-dividend-sop/references/default-thresholds.md:8-12]()

### Step 4 — Kanchi Step 2: Growth and Safety

Requires **all** of:
- Revenue and EPS trend positive on a multi-year horizon
- Dividend trend non-declining over the review period

Safety checks:

| Metric | Default threshold |
|---|---|
| EPS payout ratio | ≤ 70% (`70–85%` = caution) |
| FCF payout ratio | ≤ 80% (`>100%` = high risk) |
| Net debt trend | Not persistently rising (3 periods = warning) |
| Interest coverage | ≥ 3.0× (`<2.5×` = caution) |

When the trend is mixed but not broken, the outcome is `HOLD-FOR-REVIEW` rather than a hard reject.

Sources: [skills/kanchi-dividend-sop/SKILL.md:84-95](), [skills/kanchi-dividend-sop/references/default-thresholds.md:12-18]()

### Step 5 — Kanchi Step 3: Valuation with US Sector Mapping

Kanchi's original Japan-style filter uses `PER × PBR`. The SOP adapts this by sector:

| Sector / Instrument | Primary metric | Secondary metric |
|---|---|---|
| Banks / Insurers | `P/TBV` | `PER × PBR` + historical percentile |
| REIT | `P/FFO` or `P/AFFO` | Implied cap rate vs. peers |
| Asset-light growth | Forward `P/E` | `P/FCF` and 5-year range |
| Mature cash cows | `P/FCF` | Dividend yield vs. 5-year average |

Each ticker's report must state which valuation method was applied. If metrics disagree, the result is `HOLD-FOR-REVIEW`.

Sources: [skills/kanchi-dividend-sop/SKILL.md:97-105](), [skills/kanchi-dividend-sop/references/valuation-and-one-off-checks.md:1-18]()

### Step 6 — Kanchi Step 4: One-Off Event Filter

The checklist from `references/valuation-and-one-off-checks.md` contains five items. Two or more `YES` answers require a downgrade or `FAIL`:

1. Profit jump from asset sales or disposal gains
2. EPS lifted by legal settlement or tax one-time effects
3. Margin expansion without matching revenue quality
4. Management repeatedly labels key items as "non-recurring"
5. Dividend support linked to debt increase or asset liquidation

Compact output format per ticker:

```
Step4 verdict: FAIL
Reason: EPS uplift mostly from one-time asset sale; recurring margin trend still weak.
```

Sources: [skills/kanchi-dividend-sop/SKILL.md:107-114](), [skills/kanchi-dividend-sop/references/valuation-and-one-off-checks.md:21-40]()

### Step 7 — Kanchi Step 5: Buy on Weakness with Rules

Entry triggers are set mechanically. See the [Entry Signals Script](#entry-signals-script-build_entry_signalspy) section below for the algorithmic implementation.

**Execution pattern:** `40% → 30% → 30%` split orders. Before each add, a one-sentence sanity check is required: *"thesis intact vs structural break."*

Sources: [skills/kanchi-dividend-sop/SKILL.md:116-124]()

### Step 8 — Standardized Outputs

Three artifacts are always produced:

1. **Screening table** — `PASS`, `HOLD-FOR-REVIEW`, `FAIL` with evidence per ticker
2. **One-page stock memo** — using `skills/kanchi-dividend-sop/references/stock-note-template.md`
3. **Limit-order plan** — split sizing and per-ticker invalidation condition

Sources: [skills/kanchi-dividend-sop/SKILL.md:125-142]()

---

## SOP Plan Script: `build_sop_plan.py`

`skills/kanchi-dividend-sop/scripts/build_sop_plan.py` generates a scaffold Markdown planning file. It does not call any external APIs; it only organizes candidates into the 5-step table structure for manual completion.

### CLI Interface

```
python3 build_sop_plan.py [--input FILE] [--tickers TICKER_CSV]
                          [--output-dir DIR] [--as-of DATE]
                          [--filename FILENAME]
```

| Argument | Default | Purpose |
|---|---|---|
| `--input` | None | JSON file with `candidates` or `tickers` array |
| `--tickers` | None | Comma-separated ticker string |
| `--output-dir` | `reports` | Output directory |
| `--as-of` | today | Date stamp on output file |
| `--filename` | `kanchi_sop_plan_{as-of}.md` | Override output filename |

### Data Flow

**`build_sop_plan.py` internal function map**

```mermaid
flowchart TD
    CLI["parse_args()"]
    LT["load_candidates(input_path, tickers_csv)"]
    PT["parse_ticker_csv(raw)"]
    NC["normalize_candidates(payload)"]
    RM["render_markdown(candidates, as_of, profile)"]
    OUT["kanchi_sop_plan_{date}.md"]

    CLI --> LT
    LT --> PT
    LT --> NC
    LT --> RM
    RM --> OUT
```

Sources: [skills/kanchi-dividend-sop/scripts/build_sop_plan.py:1-141]()

### Input JSON Contract

The script accepts a JSON file with either a `candidates` array or a `tickers` array. The `candidates` form supports an optional `bucket` field and a top-level `profile` field:

```json
{
  "profile": "income_now",
  "candidates": [
    {"ticker": "JNJ", "bucket": "core"},
    {"ticker": "O",   "bucket": "satellite"}
  ]
}
```

The `normalize_candidates` function ([skills/kanchi-dividend-sop/scripts/build_sop_plan.py:24-39]()) handles both plain string items and dict items, normalizing tickers to uppercase and defaulting `bucket` to `"unassigned"`.

### Output Structure

The generated Markdown contains two sections:

- **Candidate Universe table** — columns: `Ticker | Bucket | Step1 | Step2 | Step3 | Step4 | Step5`. All step cells initialize to `todo`.
- **Pullback Entry Notes** — hardcoded reminders: `40% → 30% → 30%` split and `+0.5pp` default yield alpha.

Sources: [skills/kanchi-dividend-sop/scripts/build_sop_plan.py:73-106](), [skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py:1-47]()

---

## Entry Signals Script: `build_entry_signals.py`

`skills/kanchi-dividend-sop/scripts/build_entry_signals.py` implements Kanchi Step 5 algorithmically using live FMP data. It computes a `buy_target_price` from the 5-year average yield plus a configurable alpha, then compares it to the current price to emit one of three signal statuses.

### CLI Interface

```
python3 build_entry_signals.py [--input FILE | --tickers TICKER_CSV]
                               [--alpha-pp FLOAT] [--output-dir DIR]
                               [--as-of DATE] [--filename-prefix STR]
                               [--sleep-seconds FLOAT]
```

| Argument | Default | Purpose |
|---|---|---|
| `--tickers` | None | Comma-separated ticker list |
| `--input` | None | JSON file; reads `candidates[].ticker` or `tickers[]` |
| `--alpha-pp` | `0.5` | Yield premium in percentage points above 5-year average |
| `--output-dir` | `reports` | Output directory |
| `--sleep-seconds` | `0.15` | Delay between FMP requests |

`FMP_API_KEY` must be set as an environment variable.

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:323-350]()

### Data Acquisition via `FMPClient`

**`FMPClient` method and endpoint map**

```mermaid
flowchart LR
    subgraph FMPClient["FMPClient"]
        GBQ["get_batch_quotes(tickers)\nGET quote/{symbols}"]
        GBP["get_batch_profiles(tickers)\nGET profile/{symbols}"]
        GKM["get_key_metrics(ticker, limit=10)\nGET key-metrics/{ticker}"]
    end

    subgraph build_entry_row["build_entry_row()"]
        PRICE["price\nfrom quote"]
        DIV["annual_dividend\nfrom profile.lastDiv\nor key_metrics[0].dividendPerShare"]
        YIELDS["yields_5y\nnormalize_metrics_yields(key_metrics)"]
    end

    GBQ --> PRICE
    GBP --> DIV
    GKM --> YIELDS
```

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:101-186]()

The `_get` method ([skills/kanchi-dividend-sop/scripts/build_entry_signals.py:109-139]()) retries once on HTTP 429 (rate limit) with a 2-second pause.

### FMP Yield Data Normalization

FMP returns `dividendYield` from the `key-metrics` endpoint in decimal form (e.g., `0.035` for 3.5%), but historically some responses are already in percent form. The `normalize_metrics_yields` function guards for this:

[skills/kanchi-dividend-sop/scripts/build_entry_signals.py:81-92]()

```
if raw <= 1.5:
    normalized = raw * 100   # decimal → percent
else:
    normalized = raw          # already in percent
```

Up to 5 historical data points are collected. If fewer than 5 are available, the `notes` field records `avg_5y_yield_points=N`.

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:81-98]()

### Entry Signal Calculation

The `build_entry_row` function ([skills/kanchi-dividend-sop/scripts/build_entry_signals.py:188-250]()) computes the following fields:

| Field | Formula |
|---|---|
| `avg_5y_yield_pct` | Mean of up to 5 normalized historical `dividendYield` values |
| `target_yield_pct` | `avg_5y_yield_pct + alpha_pp` |
| `buy_target_price` | `annual_dividend / (target_yield_pct / 100)` |
| `current_yield_pct` | `(annual_dividend / price) * 100` |
| `drop_needed_pct` | `max(0, (price - buy_target_price) / price * 100)` |

### Three Entry Signal Statuses

| Status | Condition |
|---|---|
| `TRIGGERED` | `price <= buy_target_price` |
| `WAIT` | `price > buy_target_price` |
| `ASSUMPTION-REQUIRED` | `price` or `buy_target_price` is `None` |

`ASSUMPTION-REQUIRED` fires when any required input is missing. The `notes` list on the row records which fields are absent (e.g., `quote_missing`, `profile_missing`, `annual_dividend_missing`, `avg_5y_yield_missing`).

**Signal computation flow**

```mermaid
flowchart TD
    KM["key_metrics list\nfrom get_key_metrics()"]
    NMY["normalize_metrics_yields()\nmax 5 decimal→percent conversions"]
    AVG["average(yields_5y)\navg_5y_yield_pct"]
    TY["target_yield_pct\n= avg_5y_yield_pct + alpha_pp"]
    BTP["buy_target_price\n= annual_dividend / (target_yield_pct/100)"]
    CMP["compare price vs buy_target_price"]
    TRIG["signal = TRIGGERED"]
    WAIT["signal = WAIT"]
    ASSUM["signal = ASSUMPTION-REQUIRED"]

    KM --> NMY --> AVG --> TY --> BTP --> CMP
    CMP -- "price <= buy_target_price" --> TRIG
    CMP -- "price > buy_target_price" --> WAIT
    CMP -- "price or buy_target_price is None" --> ASSUM
```

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:188-250](), [skills/kanchi-dividend-sop/scripts/tests/test_build_entry_signals.py:34-83]()

### Outputs

Three files are written to `--output-dir` for each run:

| Extension | Content |
|---|---|
| `.json` | Full payload: `generated_at`, `as_of`, `alpha_pp`, `ticker_count`, `api_calls`, `rows[]` |
| `.csv` | Flat row-per-ticker with `notes` joined as comma string |
| `.md` | Markdown table with summary counts (TRIGGERED / WAIT / ASSUMPTION-REQUIRED) |

Default filename prefix: `kanchi_entry_signals_{as_of}`.

Sources: [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:380-404]()

---

## The `alpha-pp` Parameter

`alpha_pp` (default `0.5`) is the yield premium in **percentage points** added to the 5-year average yield to set the entry trigger. The `--alpha-pp` CLI argument accepts a float.

Recommended values from `references/default-thresholds.md`:

| Stock type | `alpha_pp` |
|---|---|
| Stable mega-cap compounders | `0.3` |
| Default baseline | `0.5` |
| Higher-volatility names | `0.8` – `1.0` |

A higher `alpha_pp` requires a deeper price pullback (lower `buy_target_price`) before a `TRIGGERED` signal is issued.

Sources: [skills/kanchi-dividend-sop/references/default-thresholds.md:43-47](), [skills/kanchi-dividend-sop/scripts/build_entry_signals.py:326-331]()

---

## Reference Files

| File | Purpose |
|---|---|
| `references/default-thresholds.md` | Baseline thresholds for Steps 1–5; profile tuning; portfolio constraints |
| `references/valuation-and-one-off-checks.md` | Sector valuation method map; Step 4 one-off checklist |
| `references/stock-note-template.md` | One-page memo template for each candidate |

---

## Monitoring Cadence

| Frequency | Duration | Action |
|---|---|---|
| Weekly | 15 min | Check dividend and business-news changes only |
| Monthly | 30 min | Rerun screening; refresh order levels |
| Quarterly | 60 min | Deep safety review using latest filings/earnings |

Sources: [skills/kanchi-dividend-sop/SKILL.md:144-149]()

---

## Guardrails

- Do not issue buy calls without completing Step 4 and safety checks.
- Do not treat high yield as value before validating coverage quality.
- Keep assumptions explicit when data is missing; use `HOLD-FOR-REVIEW` or `ASSUMPTION-REQUIRED` rather than guessing.

Sources: [skills/kanchi-dividend-sop/SKILL.md:157-161]()

---

# Page: Kanchi Dividend Review Monitor

# Kanchi Dividend Review Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/kanchi-dividend-review-monitor/SKILL.md](skills/kanchi-dividend-review-monitor/SKILL.md)
- [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py](skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py)
- [skills/kanchi-dividend-sop/scripts/build_sop_plan.py](skills/kanchi-dividend-sop/scripts/build_sop_plan.py)
- [skills/kanchi-dividend-sop/scripts/tests/conftest.py](skills/kanchi-dividend-sop/scripts/tests/conftest.py)
- [skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py](skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py)
- [skills/kanchi-dividend-us-tax-accounting/SKILL.md](skills/kanchi-dividend-us-tax-accounting/SKILL.md)
- [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py)
- [zip-packages/kanchi-dividend-review-monitor.zip](zip-packages/kanchi-dividend-review-monitor.zip)
- [zip-packages/kanchi-dividend-sop.zip](zip-packages/kanchi-dividend-sop.zip)
- [zip-packages/kanchi-dividend-us-tax-accounting.zip](zip-packages/kanchi-dividend-us-tax-accounting.zip)

</details>



This page documents the **Kanchi Dividend Review Monitor** skill, which detects dividend-risk anomalies in a portfolio and routes them into a human review queue. It covers the five forced-review triggers (T1–T5), the `OK/WARN/REVIEW` state machine, the `build_review_queue.py` rule engine, input schema requirements, monitoring cadence, review ticket format, and handoff protocols to the other Kanchi skills.

This skill sits between the screening and tax layers of the Kanchi system. For the initial screening and entry-signal logic that produces the ticker universe this monitor consumes, see [Kanchi Dividend SOP](#5.1). For distribution classification and account-placement decisions that may follow a risk event, see [Kanchi Dividend Tax Accounting](#5.3).

---

## Purpose

The monitor's role is **anomaly detection, not trade execution**. It converts raw portfolio data into deterministic `OK/WARN/REVIEW` states so that a human can act, rather than triggering automatic sells. This constraint is explicit in the `SKILL.md` non-negotiable rule:

> Never auto-sell based only on machine triggers. Always create `WARN` or `REVIEW` evidence for human confirmation first.

---

## Skill Layout

```
skills/kanchi-dividend-review-monitor/
├── SKILL.md
├── references/
│   ├── input-schema.md
│   ├── trigger-matrix.md
│   └── review-ticket-template.md
└── scripts/
    ├── build_review_queue.py
    └── tests/
        ├── conftest.py
        └── test_build_review_queue.py
```

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:1-125]()

---

## State Machine

Every ticker in the input is assigned exactly one state.

**State definitions:**

| State | Meaning | Prescribed Action |
|---|---|---|
| `OK` | No trigger fired | No action required |
| `WARN` | Soft threshold breached | Add to next check cycle; pause optional adds |
| `REVIEW` | Hard threshold breached | Generate immediate human review ticket; pause all adds |

When multiple triggers fire for the same ticker, all findings are preserved for audit trail. The final state is escalated to the highest severity among all findings.

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:37-43]()

---

## Trigger Catalogue (T1–T5)

The five triggers map to functions in `build_review_queue.py`. Each function receives a single holding dict and returns either a finding object or `None`.

**State machine diagram — triggers to functions:**

```mermaid
flowchart TD
    subgraph "Trigger Functions in build_review_queue.py"
        T1["t1_dividend_cut_or_suspension()"]
        T2["t2_coverage_deterioration()"]
        T3["t3_credit_stress_proxy()"]
        T4["t4_governance_or_filing_alert()"]
        T5["t5_structural_decline()"]
    end

    T1 -->|"latest_regular < prior_regular OR is_missing"| REVIEW["REVIEW"]
    T2 -->|"two consecutive coverage breaches OR FCF <= 0 with distribution"| REVIEW
    T2 -->|"single breach OR ratio trending toward threshold"| WARN["WARN"]
    T3 -->|"net_debt rising AND interest_coverage weakening"| REVIEW
    T3 -->|"net_debt rising, coverage stable"| WARN
    T4 -->|"8-K keyword match in recent_text"| REVIEW
    T5 -->|"two or more structural decline signals"| WARN

    REVIEW --> SM["State Machine Escalation"]
    WARN --> SM
    SM --> OK["OK (no trigger)"]
    SM --> WARN2["WARN (final)"]
    SM --> REVIEW2["REVIEW (final)"]
```

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:1-167]()

### T1 — Dividend Cut or Suspension

Compares `dividend.latest_regular` to `dividend.prior_regular`. Also checks the `dividend.is_missing` flag. A reduction of any size, or a missing/zero dividend where one previously existed, fires `REVIEW`.

**Input fields used:**
```
dividend.latest_regular
dividend.prior_regular
dividend.is_missing
```

**Always fires `REVIEW`** — no `WARN` path.

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:14-22]()

---

### T2 — Coverage Deterioration

Evaluates whether the company's ability to fund its dividend from cash flow is declining. Uses `cashflow.fcf`, `cashflow.dividends_paid`, and `cashflow.coverage_ratio_history`.

| Condition | State |
|---|---|
| FCF ≤ 0 and dividends being paid | `REVIEW` |
| Two consecutive history periods below threshold | `REVIEW` |
| Single period breach only | `WARN` |
| Ratio above 0.8 and trending upward toward threshold | `WARN` |

The metric differs by `instrument_type`:
- `stock` → uses FCF coverage
- REITs and BDCs use FFO; CEFs use NII (specified in `references/input-schema.md`)

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:25-81]()

---

### T3 — Proxy Credit Stress

A balance-sheet stress proxy. Examines `balance_sheet.net_debt_history` and `balance_sheet.interest_coverage_history`, plus `capital_returns` (buybacks vs dividends vs FCF).

| Condition | State |
|---|---|
| Net debt rising AND interest coverage weakening | `REVIEW` |
| Net debt rising, coverage flat/stable | `WARN` |

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:83-108]()

---

### T4 — SEC 8-K Keyword Scan

Scans `filings.recent_text` for governance alert keywords. Matching any keyword immediately fires `REVIEW`. Known keyword examples from tests: `Item 4.02`, `non-reliance`.

Monitored on a **daily cadence** (see Monitoring Cadence section below).

The `SKILL.md` includes a guardrail for live SEC fetcher implementations: include a compliant `User-Agent` header and apply caching and throttling to respect SEC fair-access guidance.

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:111-118](), [skills/kanchi-dividend-review-monitor/SKILL.md:98-104]()

---

### T5 — Structural Decline Scoring

Evaluates the operational health of the business. Reads from an `operations` block.

**Input fields used:**
```
operations.revenue_cagr_5y
operations.margin_trend      ("up" | "flat" | "down")
operations.guidance_trend    ("up" | "flat" | "down")
operations.dividend_growth_stalled   (bool)
```

Two or more signals in decline produces `WARN`. T5 never directly fires `REVIEW` on its own; escalation to `REVIEW` happens only if another trigger fires concurrently.

Monitored on a **quarterly cadence**.

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:121-133]()

---

## Monitoring Cadence

| Cadence | Triggers |
|---|---|
| Daily | T1 (dividend cut/suspension), T4 (SEC 8-K keyword scan) |
| Weekly | T3 (proxy credit stress) |
| Quarterly | T2 (coverage deterioration), T5 (structural decline scoring) |

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:46-53]()

---

## Rule Engine: `build_review_queue.py`

### CLI Interface

```bash
python3 skills/kanchi-dividend-review-monitor/scripts/build_review_queue.py \
  --input /path/to/monitor_input.json \
  --output /path/to/review_queue.json \
  --markdown /path/to/review_queue.md
```

| Argument | Description |
|---|---|
| `--input` | Path to normalized holdings JSON |
| `--output` | Path for output JSON queue report |
| `--markdown` | Path for output Markdown dashboard |

### Key Functions

```mermaid
flowchart LR
    subgraph "build_review_queue.py"
        BR["build_report(payload)"]
        RM["render_markdown(report)"]
        T1F["t1_dividend_cut_or_suspension(holding)"]
        T2F["t2_coverage_deterioration(holding)"]
        T3F["t3_credit_stress_proxy(holding)"]
        T4F["t4_governance_or_filing_alert(holding)"]
        T5F["t5_structural_decline(holding)"]
    end

    INPUT["monitor_input.json"] --> BR
    BR --> T1F & T2F & T3F & T4F & T5F
    T1F & T2F & T3F & T4F & T5F --> BR
    BR --> REPORTJSON["review_queue.json"]
    BR --> RM
    RM --> REPORTMD["review_queue.md"]
```

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:69-81](), [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:1-12]()

### Output JSON Shape

The `build_report()` function returns a dict with this structure:

```json
{
  "generated_at": "<ISO 8601 timestamp>",
  "as_of": "YYYY-MM-DD",
  "summary": {
    "OK": 1,
    "WARN": 0,
    "REVIEW": 1
  },
  "results": [
    {
      "ticker": "AAA",
      "status": "REVIEW",
      "actions": ["immediate_review_ticket", "pause_adds"],
      "findings": [
        { "trigger": "T1", "evidence": "latest_regular 0.20 < prior_regular 0.25" }
      ]
    }
  ]
}
```

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:136-166]()

### Markdown Report Header

`render_markdown()` produces a dashboard whose title line follows the format:

```
# Dividend Review Queue (as_of: YYYY-MM-DD)
```

Sources: [skills/kanchi-dividend-review-monitor/scripts/tests/test_build_review_queue.py:136-146]()

---

## Input Schema

The input JSON must contain an `as_of` date and a `holdings` list. Each holding object must include at minimum:

```
ticker
instrument_type
dividend.latest_regular
dividend.prior_regular
```

Full optional fields by trigger:

| Trigger | Required Fields |
|---|---|
| T1 | `dividend.latest_regular`, `dividend.prior_regular`, `dividend.is_missing` |
| T2 | `cashflow.fcf`, `cashflow.dividends_paid`, `cashflow.coverage_ratio_history` |
| T3 | `balance_sheet.net_debt_history`, `balance_sheet.interest_coverage_history`, `capital_returns.buybacks`, `capital_returns.fcf` |
| T4 | `filings.recent_text` |
| T5 | `operations.revenue_cagr_5y`, `operations.margin_trend`, `operations.guidance_trend`, `operations.dividend_growth_stalled` |

If a trigger's required fields are absent for a holding, that trigger silently skips the holding (returns `None`).

Full schema and sample payload: `skills/kanchi-dividend-review-monitor/references/input-schema.md`

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:22-31]()

---

## Review Ticket Format

For every ticker with a final state of `REVIEW`, a structured human review ticket is generated using the template in `references/review-ticket-template.md`. Each ticket includes:

- Trigger IDs that fired and their evidence strings.
- Suspected failure mode.
- Required manual checks before the next decision.

The ticket is the primary output consumed by a human analyst. It does not prescribe a sell action — it prescribes a checklist.

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:89-96]()

---

## Four-Step Workflow

```mermaid
flowchart TD
    S1["1. Normalize input dataset\n(collect per-ticker fields into JSON)"]
    S2["2. Run build_review_queue.py\n(map each ticker to OK/WARN/REVIEW)"]
    S3["3. Prioritize and deduplicate\n(escalate to highest severity, keep audit trail)"]
    S4["4. Generate human review tickets\n(one per REVIEW ticker using review-ticket-template.md)"]

    S1 --> S2 --> S3 --> S4
```

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:56-96]()

---

## Multi-Skill Handoff

The Review Monitor is the middle layer of the three-skill Kanchi Dividend System.

```mermaid
flowchart LR
    SOP["kanchi-dividend-sop\n(ticker universe +\nbaseline assumptions)"]
    MON["kanchi-dividend-review-monitor\n(T1–T5 anomaly detection)"]
    TAX["kanchi-dividend-us-tax-accounting\n(distribution classification +\naccount placement)"]

    SOP -->|"ticker universe\nand baseline assumptions"| MON
    MON -->|"REVIEW findings trigger\nre-underwriting + position-size review"| SOP
    MON -->|"WARN/REVIEW context\nimplies account relocation decisions"| TAX
```

| Direction | Payload |
|---|---|
| SOP → Monitor | Ticker universe and initial underwriting assumptions |
| Monitor → SOP | `REVIEW` status triggers re-underwriting and position sizing review |
| Monitor → Tax | `WARN/REVIEW` events that may imply account relocation |

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:113-116]()

---

## Reference Files

| File | Purpose |
|---|---|
| `scripts/build_review_queue.py` | Core rule engine: T1–T5 logic, state escalation, report generation |
| `scripts/tests/test_build_review_queue.py` | Unit tests for all five triggers and report rendering |
| `references/trigger-matrix.md` | Canonical trigger definitions, thresholds, and prescribed actions |
| `references/input-schema.md` | Normalized input JSON schema with field definitions and sample payload |
| `references/review-ticket-template.md` | Standardized layout for human review tickets |

Sources: [skills/kanchi-dividend-review-monitor/SKILL.md:119-124]()

---

# Page: Kanchi Dividend Tax Accounting

# Kanchi Dividend Tax Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/kanchi-dividend-review-monitor/SKILL.md](skills/kanchi-dividend-review-monitor/SKILL.md)
- [skills/kanchi-dividend-sop/scripts/build_sop_plan.py](skills/kanchi-dividend-sop/scripts/build_sop_plan.py)
- [skills/kanchi-dividend-sop/scripts/tests/conftest.py](skills/kanchi-dividend-sop/scripts/tests/conftest.py)
- [skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py](skills/kanchi-dividend-sop/scripts/tests/test_build_sop_plan.py)
- [skills/kanchi-dividend-us-tax-accounting/SKILL.md](skills/kanchi-dividend-us-tax-accounting/SKILL.md)
- [skills/kanchi-dividend-us-tax-accounting/references/account-location-matrix.md](skills/kanchi-dividend-us-tax-accounting/references/account-location-matrix.md)
- [skills/kanchi-dividend-us-tax-accounting/references/qualified-dividend-checklist.md](skills/kanchi-dividend-us-tax-accounting/references/qualified-dividend-checklist.md)
- [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py)
- [skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py](skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py)
- [zip-packages/kanchi-dividend-review-monitor.zip](zip-packages/kanchi-dividend-review-monitor.zip)
- [zip-packages/kanchi-dividend-sop.zip](zip-packages/kanchi-dividend-sop.zip)
- [zip-packages/kanchi-dividend-us-tax-accounting.zip](zip-packages/kanchi-dividend-us-tax-accounting.zip)

</details>



This page documents the **Kanchi Dividend US Tax Accounting** skill (`kanchi-dividend-us-tax-accounting`), which provides a deterministic workflow for classifying dividend distributions, validating holding-period eligibility, and generating account-location recommendations for US income-focused equity portfolios.

This skill is the third component of the three-skill Kanchi Dividend System. For the screening and entry workflow, see [Kanchi Dividend SOP](#5.1). For anomaly detection and forced-review triggers, see [Kanchi Dividend Review Monitor](#5.2). For a system-level overview of how all three interact, see [Kanchi Dividend System](#5).

---

## Trigger Conditions

The skill is invoked when a user asks about:

- Qualified vs. ordinary dividend classification for specific holdings.
- Interpreting 1099-DIV boxes for REIT, BDC, or common-stock positions.
- Holding-period eligibility checks before year-end tax planning.
- Taxable vs. IRA/tax-advantaged account placement for dividend assets.
- Generating a standardized annual dividend tax memo.

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:1-4]()

---

## Five-Step Workflow

The skill executes a fixed five-step sequence. Steps 1–4 are analytical; step 5 produces the deliverable memo.

**Five-Step Tax Accounting Workflow**

```mermaid
flowchart TD
    S1["Step 1\nClassify distribution stream\n(qualified / ordinary / REIT-BDC / MLP)"]
    S2["Step 2\nValidate holding-period eligibility\n(ex-div window check, flag ASSUMPTION-REQUIRED)"]
    S3["Step 3\nMap to IRS reporting fields\n(ordinary total, qualified subset, REIT components)"]
    S4["Step 4\nBuild account-location recommendation\n(account-location-matrix.md)"]
    S5["Step 5\nProduce annual planning memo\n(annual-tax-memo-template.md)"]
    S1 --> S2 --> S3 --> S4 --> S5
```

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:44-87]()

---

## Script: `build_tax_planning_sheet.py`

The single script `build_tax_planning_sheet.py` automates steps 1–4 for a batch of holdings and writes two output files.

### CLI Interface

```bash
python3 skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py \
  --input /path/to/tax_input.json \
  --output-dir reports/ \
  --as-of 2025-12-31
```

| Argument | Required | Default | Purpose |
|---|---|---|---|
| `--input` | Yes | — | Path to JSON file with a `holdings` list |
| `--output-dir` | No | `reports` | Directory for output files |
| `--as-of` | No | Today's date | Stamp on output filenames and header |

Output files:
- `tax_planning_sheet_{as_of}.md` — Markdown table
- `tax_planning_sheet_{as_of}.csv` — CSV table

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:155-185]()

### Input Schema

The input JSON must contain a non-empty `holdings` list. Each item supports the following fields:

| Field | Type | Required | Notes |
|---|---|---|---|
| `ticker` | string | Yes | Normalized to uppercase |
| `instrument_type` | string | Yes | `stock`, `reit`, `bdc`, `mlp` |
| `account_type` | string | Yes | `taxable`, `ira`, `roth`, etc. |
| `security_type` | string | No | `common` or `preferred`; affects holding-period threshold |
| `hold_days_in_window` | int | No | Days held inside the relevant ex-div window |

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:32-44]()

### `PlanningRow` Dataclass

`PlanningRow` is the internal record produced for each holding. Every output row maps directly to one `PlanningRow` instance.

**`PlanningRow` Fields and Downstream Mapping**

```mermaid
classDiagram
    class PlanningRow {
        +str ticker
        +str instrument_type
        +str account_type
        +int_or_None hold_days_in_window
        +str classification
        +str location_hint
        +str note
    }
    class MarkdownTable {
        "render_markdown(rows, as_of)"
        "tax_planning_sheet_DATE.md"
    }
    class CSVFile {
        "write_csv(path, rows)"
        "tax_planning_sheet_DATE.csv"
    }
    PlanningRow --> MarkdownTable : "rendered per row"
    PlanningRow --> CSVFile : "written per row"
```

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:16-24]()

### `classify_holding` Decision Logic

`classify_holding` reads one holding dict and returns a `PlanningRow`. The decision tree is:

**`classify_holding` Decision Tree**

```mermaid
flowchart TD
    A["classify_holding(holding)"]
    B{"instrument_type\nin reit or bdc?"}
    C["classification = ordinary_likely\nlocation_hint = tax_advantaged_preferred"]
    D{"instrument_type\n== mlp?"}
    E["classification = out_of_scope_mlp\nlocation_hint = case_by_case"]
    F{"hold_days_in_window\n== None?"}
    G["classification = assumption_required\nlocation_hint = taxable_preferred"]
    H{"hold_days_in_window\n>= required_days(security_type)?"}
    I["classification = qualified_likely\nlocation_hint = taxable_preferred"]
    J["classification = ordinary_likely\nlocation_hint = taxable_preferred"]

    A --> B
    B -- "Yes" --> C
    B -- "No" --> D
    D -- "Yes" --> E
    D -- "No" --> F
    F -- "Yes" --> G
    F -- "No" --> H
    H -- "Yes" --> I
    H -- "No" --> J
```

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:32-94]()

### `required_days` Thresholds

The `required_days(security_type)` helper encodes IRS holding-period planning baselines:

| `security_type` | Return value | Meaning |
|---|---|---|
| `"preferred"` | `91` | >90 days in a 181-day window around ex-div date |
| Anything else | `61` | >60 days in a 121-day window around ex-div date |

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:26-29]()

### Classification Values

| `classification` | Meaning | Typical `location_hint` |
|---|---|---|
| `qualified_likely` | Hold days meet the IRS baseline threshold | `taxable_preferred` |
| `ordinary_likely` | Hold days below threshold, or REIT/BDC structure | `tax_advantaged_preferred` or `taxable_preferred` |
| `assumption_required` | `hold_days_in_window` absent; cannot verify | `taxable_preferred` |
| `out_of_scope_mlp` | MLP instrument; K-1/UBTI rules apply | `case_by_case` |

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:45-94]()

---

## Reference: Qualified Dividend Checklist

`references/qualified-dividend-checklist.md` codifies the US federal holding-period baseline used to populate `required_days`.

**Common stock rule:** held for more than 60 days during the 121-day period beginning 60 days before the ex-dividend date.

**Preferred stock rule:** held for more than 90 days during the 181-day period beginning 90 days before the ex-dividend date.

If any condition is uncertain, the preliminary classification must be marked `ASSUMPTION-REQUIRED`.

Recommended source hierarchy for final filing:
1. Broker tax documents and distribution breakdowns.
2. IRS Publication 550 and Form 1099-DIV instructions for the current year.
3. Issuer or fund notices when classification is revised.

Common pitfalls flagged in the checklist:
- Assuming all common-stock dividends are qualified without verifying hold days.
- Ignoring short hold periods from frequent tactical trading.
- Treating REIT/BDC distributions identically to standard qualified-dividend flows.

Sources: [skills/kanchi-dividend-us-tax-accounting/references/qualified-dividend-checklist.md:1-44]()

---

## Reference: Account Location Matrix

`references/account-location-matrix.md` maps instrument profiles to placement recommendations. The `location_hint` field in `PlanningRow` is derived from this logic.

| Instrument Profile | Taxable Account | Tax-Advantaged Account | Rationale |
|---|---|---|---|
| Qualified-dividend-heavy US equity | Usually preferred | Optional | Potentially better ongoing tax efficiency |
| REIT-heavy income holdings | Less preferred | Often preferred | Distributions may include higher ordinary-income components |
| BDC / high-distribution structures | Less preferred | Often preferred | Tax treatment can be less favorable in taxable |
| MLP (partnership units) | Case-by-case | Caution | UBTI and K-1 complexity |
| Broad index ETF (low turnover) | Often acceptable | Also acceptable | Depends on overall asset-location design |

**Conflict Resolution Priority** (when recommendation conflicts with other constraints):
1. Concentration and risk controls.
2. Liquidity/withdrawal constraints.
3. Tax optimization.

Sources: [skills/kanchi-dividend-us-tax-accounting/references/account-location-matrix.md:1-31]()

---

## Output Artifacts

Every run of `build_tax_planning_sheet.py` produces exactly two files and always appends two standard sections.

**Output Artifacts from `build_tax_planning_sheet.py`**

```mermaid
flowchart LR
    input["tax_input.json\n(holdings list)"]
    script["build_tax_planning_sheet.py\nmain()"]
    row["classify_holding()\nfor each holding"]
    md["render_markdown(rows, as_of)\ntax_planning_sheet_DATE.md"]
    csv["write_csv(path, rows)\ntax_planning_sheet_DATE.csv"]
    open_items["Open Items section\n(CPA escalation note)"]

    input --> script --> row --> md
    row --> csv
    md --> open_items
```

The Markdown output always ends with an **Open Items** section containing two fixed lines:

1. Confirm final classification against broker 1099-DIV and IRS current-year guidance.
2. Escalate unresolved assumptions to CPA/tax advisor.

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/build_tax_planning_sheet.py:97-124]()

The four required outputs from the skill as a whole (including conversational use, not just script output):

1. Holding-level distribution classification table.
2. Account-location recommendation table with rationale.
3. Open-risk checklist for unresolved tax assumptions.
4. Optional generated artifacts from `build_tax_planning_sheet.py`.

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:90-96]()

---

## Multi-Skill Handoff

The tax accounting skill sits at the end of the Kanchi pipeline for any given holding review cycle but can also feed constraints back upstream.

**Inter-Skill Data Flow in the Kanchi Dividend System**

```mermaid
flowchart TD
    sop["kanchi-dividend-sop\n(ticker universe, entry signals)"]
    monitor["kanchi-dividend-review-monitor\n(WARN / REVIEW risk context)"]
    tax["kanchi-dividend-us-tax-accounting\n(classification, location_hint)"]

    sop -- "candidate list\nand holdings" --> tax
    monitor -- "risk-event context\n(WARN/REVIEW state)" --> tax
    tax -- "account-location constraints\nbefore new entries" --> sop
```

| Data flow | Direction | Content |
|---|---|---|
| `kanchi-dividend-sop` → tax skill | Inbound | Candidate and current holding list |
| `kanchi-dividend-review-monitor` → tax skill | Inbound | `WARN`/`REVIEW` risk-event context, potential account-relocation signals |
| Tax skill → `kanchi-dividend-sop` | Outbound | Account-location constraints to apply before new entries are made |

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:98-103](), [skills/kanchi-dividend-review-monitor/SKILL.md:113-117]()

---

## Guardrail

The skill must always include this disclaimer in its output:

> Tax outcomes depend on individual facts and jurisdiction. Treat this skill as planning support, then escalate final filing decisions to a tax professional.

The automated classification in `classify_holding` produces planning-baseline labels (`qualified_likely`, `ordinary_likely`, etc.), not legal determinations. All `assumption_required` rows must be explicitly surfaced for human resolution before year-end filing.

Sources: [skills/kanchi-dividend-us-tax-accounting/SKILL.md:37-40]()

---

## Test Coverage

Tests live in `skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py` and cover the following cases:

| Test | Scenario Covered |
|---|---|
| `test_classify_stock_with_sufficient_days_is_qualified_likely` | Common stock with `hold_days_in_window=75` → `qualified_likely` |
| `test_classify_missing_days_is_assumption_required` | Missing `hold_days_in_window` → `assumption_required` |
| `test_classify_mlp_is_out_of_scope` | MLP instrument → `out_of_scope_mlp`, `case_by_case` |
| `test_markdown_and_csv_generation` | REIT row renders as `ordinary_likely`; CSV header and rows correct |

The `conftest.py` adds `scripts/` to `sys.path` so tests can import `build_tax_planning_sheet` directly without package installation.

Sources: [skills/kanchi-dividend-us-tax-accounting/scripts/tests/test_build_tax_planning_sheet.py:1-75](), [skills/kanchi-dividend-us-tax-accounting/scripts/tests/conftest.py:1-6]()

---

# Page: Institutional Flow Tracker

# Institutional Flow Tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/institutional-flow-tracker/SKILL.md](skills/institutional-flow-tracker/SKILL.md)
- [skills/institutional-flow-tracker/scripts/analyze_single_stock.py](skills/institutional-flow-tracker/scripts/analyze_single_stock.py)
- [skills/institutional-flow-tracker/scripts/data_quality.py](skills/institutional-flow-tracker/scripts/data_quality.py)
- [skills/institutional-flow-tracker/scripts/tests/__init__.py](skills/institutional-flow-tracker/scripts/tests/__init__.py)
- [skills/institutional-flow-tracker/scripts/tests/conftest.py](skills/institutional-flow-tracker/scripts/tests/conftest.py)
- [skills/institutional-flow-tracker/scripts/tests/test_filters.py](skills/institutional-flow-tracker/scripts/tests/test_filters.py)
- [skills/institutional-flow-tracker/scripts/tests/test_matching.py](skills/institutional-flow-tracker/scripts/tests/test_matching.py)
- [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py](skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py)
- [skills/institutional-flow-tracker/scripts/tests/test_single_stock.py](skills/institutional-flow-tracker/scripts/tests/test_single_stock.py)
- [skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py](skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py)
- [skills/institutional-flow-tracker/scripts/track_institution_portfolio.py](skills/institutional-flow-tracker/scripts/track_institution_portfolio.py)
- [skills/institutional-flow-tracker/scripts/track_institutional_flow.py](skills/institutional-flow-tracker/scripts/track_institutional_flow.py)

</details>



This page documents the Institutional Flow Tracker skill, which analyzes SEC 13F quarterly filings to identify stocks where institutional investors ("smart money") are accumulating or distributing positions. It covers the data pipeline from FMP API calls through the `data_quality` module, the `InstitutionalFlowTracker` screening class, the `SingleStockAnalyzer` single-stock deep dive, and the markdown report output.

For general API key setup and FMP endpoint conventions shared across skills, see [API Integrations](#1.2). For the skill packaging format and how Claude loads this skill, see [Skill System Architecture](#1.1).

---

## Overview

The skill analyzes 13F filing data provided by the FMP API to compute quarter-over-quarter changes in institutional ownership. Because FMP returns highly asymmetric holder counts across quarters (e.g., 5,415 holders one quarter vs. 201 the next), a dedicated `data_quality` module classifies each holder record before computing any metrics. Stocks with unreliable data are excluded from screening results entirely.

**Key constraint:** 13F filings have a 45-day reporting lag after each quarter end. The skill is designed for 3–12 month horizon use, not real-time or intraday signals.

Sources: [skills/institutional-flow-tracker/SKILL.md:1-30]()

---

## High-Level Architecture

**Skill component map**

```mermaid
flowchart TD
    A["SKILL.md\n(frontmatter + workflow)"] --> B["track_institutional_flow.py\nInstitutionalFlowTracker"]
    A --> C["analyze_single_stock.py\nSingleStockAnalyzer"]
    A --> D["track_institution_portfolio.py\n(not implemented)"]

    B --> E["data_quality.py\nShared module"]
    C --> E

    B --> F["FMP API\n/v3/stock-screener\n/v3/institutional-holder/{symbol}"]
    C --> G["FMP API\n/v3/institutional-holder/{symbol}\n/v3/profile/{symbol}"]

    E --> H["classify_holder()"]
    E --> I["calculate_filtered_metrics()"]
    E --> J["reliability_grade()"]
    E --> K["is_tradable_stock()"]
    E --> L["deduplicate_share_classes()"]

    B --> M["Markdown report\ninstitutional_flow_screening_DATE.md"]
    C --> N["Markdown report\ninstitutional_analysis_SYMBOL_DATE.md"]
```

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:1-50](), [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:1-45](), [skills/institutional-flow-tracker/scripts/data_quality.py:1-30]()

---

## The `data_quality` Module

The core problem this module solves: FMP's `/v3/institutional-holder/{symbol}` endpoint returns different numbers of holders each quarter. Without filtering, computing a simple percentage change from aggregate totals produces numbers like +400%, which are meaningless artifacts of data asymmetry rather than actual accumulation.

**Module file:** `skills/institutional-flow-tracker/scripts/data_quality.py`

### Holder Classification: `classify_holder()`

Every holder record in a quarter is classified into one of four categories before any metric is computed.

[skills/institutional-flow-tracker/scripts/data_quality.py:29-53]()

| Classification | Condition | Meaning |
|---|---|---|
| `"genuine"` | `shares > 0` and `change != shares` | Partial position change from prior quarter |
| `"new_full"` | `shares > 0` and `change == shares` | First-time appearance; entire position is the change |
| `"exited"` | `shares == 0` | Holder has fully sold their position |
| `"unknown"` | `"change"` key absent | Missing FMP field; cannot classify |

Only `"genuine"` holders are used in percent-change calculations. `"new_full"` and `"exited"` holders are excluded to prevent inflated metrics.

**FMP field contract:** The module uses `"shares"` and `"change"` fields from the FMP v3 schema. The nonexistent fields `"totalShares"` and `"totalInvested"` are never referenced.

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:29-53](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:1-57]()

---

### Filtered Metrics: `calculate_filtered_metrics()`

[skills/institutional-flow-tracker/scripts/data_quality.py:92-129]()

Computes the following from the genuine-holder subset only:

| Field | Calculation |
|---|---|
| `genuine_count` | Count of genuine-classified holders |
| `net_change` | `sum(change)` for genuine holders |
| `total_shares_genuine` | `sum(shares)` for genuine holders |
| `previous_total` | `total_shares_genuine - net_change` |
| `pct_change` | `net_change / previous_total * 100` |
| `buyers` | Genuine holders where `change > 0` |
| `sellers` | Genuine holders where `change < 0` |

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:92-129](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:64-105]()

---

### Reliability Grading: `reliability_grade()`

[skills/institutional-flow-tracker/scripts/data_quality.py:132-147]()

Takes three ratios computed across current and previous quarter data:

- **`coverage_ratio`**: `len(current_holders) / len(previous_holders)` — a high ratio (e.g., 27×) flags asymmetric data
- **`match_ratio`**: fraction of current holder names that also appear in the previous quarter
- **`genuine_ratio`**: `genuine_count / total_holder_count`

**Grade assignment (evaluated in order):**

```
Grade A: coverage_ratio < 3  AND  match_ratio >= 0.5  AND  genuine_ratio >= 0.7
Grade B: genuine_ratio >= 0.3   (fails A criteria)
Grade C: everything else        → EXCLUDED from all screening outputs
```

**Grade A** is safe for investment decisions. **Grade B** is displayed with a caution warning. **Grade C** stocks are silently dropped from `screen_stocks()` results and prominently flagged in single-stock reports.

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:132-147](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:108-143](), [skills/institutional-flow-tracker/scripts/tests/test_matching.py:119-154]()

---

### Stock Universe Filters

**`is_tradable_stock(profile)`** [skills/institutional-flow-tracker/scripts/data_quality.py:150-169]()

Returns `False` for:
- Empty profiles or missing `"symbol"`
- ETFs (`isEtf == True`)
- Funds (`isFund == True`)
- Inactive/delisted stocks (`isActivelyTrading == False`)

Missing fields default to tradable (avoids over-filtering new tickers).

---

**`deduplicate_share_classes(results)`** [skills/institutional-flow-tracker/scripts/data_quality.py:180-212]()

Removes duplicate share class entries from results lists. Known groups are defined in `SHARE_CLASS_GROUPS` — a list of `(regex_pattern, group_key)` tuples. When multiple symbols from the same group appear, the one with the highest `market_cap` is kept.

Covered groups include: `BRK-A/B`, `GOOG/GOOGL`, `PBR/PBR-A`, `LBTYA/B/K`, `DISCA/B/K`, `GOOG/GOOGL`, `VIACA/VIAC`, and others.

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:13-26](), [skills/institutional-flow-tracker/scripts/data_quality.py:172-212](), [skills/institutional-flow-tracker/scripts/tests/test_filters.py:66-162]()

---

## Screening Pipeline: `InstitutionalFlowTracker`

**Class:** `InstitutionalFlowTracker` in `skills/institutional-flow-tracker/scripts/track_institutional_flow.py`

**Screening pipeline diagram**

```mermaid
flowchart TD
    S1["get_stock_screener()\nFMP /v3/stock-screener\nmarketCapMoreThan, limit"] --> S2["sector filter\n(if --sector passed)"]
    S2 --> S3["is_tradable_stock()\nETF / fund / inactive filter\n(saves API calls)"]
    S3 --> S4["Loop: calculate_ownership_metrics()\nper symbol"]
    S4 --> S5["get_institutional_holders()\nFMP /v3/institutional-holder/{symbol}"]
    S5 --> S6["Group holders by dateReported\nSort quarters descending"]
    S6 --> S7["calculate_filtered_metrics()\ngenuine holders only"]
    S7 --> S8["calculate_coverage_ratio()\ncalculate_match_ratio()"]
    S8 --> S9["reliability_grade()"]
    S9 -->|"Grade C"| DROP["return None\n(excluded)"]
    S9 -->|"Grade A or B"| S10["Apply filters:\nabs(percent_change) >= min_change_percent\ncurrent_institution_count >= min_institutions"]
    S10 --> S11["deduplicate_share_classes()"]
    S11 --> S12["Sort by sort_by param\nSlice to top N"]
    S12 --> S13["generate_report()\nMarkdown output"]
```

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:47-254]()

### `screen_stocks()` Parameters

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:178-254]()

| Parameter | Default | Description |
|---|---|---|
| `min_market_cap` | `1_000_000_000` | Minimum market cap passed to FMP screener |
| `min_change_percent` | `10.0` | Minimum absolute `percent_change` to include |
| `min_institutions` | `10` | Minimum `current_institution_count` |
| `sector` | `None` | Case-insensitive sector filter applied before API calls |
| `top` | `50` | Maximum results returned after all filtering |
| `sort_by` | `"ownership_change"` | Sort key: `"ownership_change"` or `"institution_count_change"` |
| `limit` | `100` | Number of stocks fetched from FMP screener (controls API usage) |

**Rate limiting:** A `time.sleep(0.2)` delay is inserted between each `get_institutional_holders()` call, capping the request rate at ~5/second.

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:224-234]()

### `calculate_ownership_metrics()` Output Fields

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:81-176]()

| Field | Type | Notes |
|---|---|---|
| `symbol` | `str` | Ticker |
| `company_name` | `str` | From FMP screener |
| `market_cap` | `float` | From FMP screener |
| `current_quarter` | `str` | Most recent `dateReported` value |
| `previous_quarter` | `str` | Second most recent `dateReported` |
| `current_total_shares` | `int` | Sum of `shares` across all current holders |
| `previous_total_shares` | `int` | `total_shares_genuine - net_change` (genuine-based estimate) |
| `shares_change` | `int` | `net_change` from genuine holders only |
| `percent_change` | `float` | `pct_change` from `calculate_filtered_metrics()` |
| `current_institution_count` | `int` | Raw count of all current-quarter holders |
| `buyers` / `sellers` / `unchanged` | `int` | Genuine-holder breakdown |
| `top_holders` | `list[dict]` | Top 10 by shares: `{name, shares, change}` |
| `reliability_grade` | `str` | `"A"` or `"B"` (C is never returned, filtered out) |
| `genuine_ratio` | `float` | Rounded to 4 decimal places |

Removed fields (not present in output): `value_change`, `current_value`, `previous_value` — previously computed from nonexistent FMP fields.

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:157-176](), [skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py:200-265]()

---

## Single-Stock Analysis: `SingleStockAnalyzer`

**Class:** `SingleStockAnalyzer` in `skills/institutional-flow-tracker/scripts/analyze_single_stock.py`

Performs a deep-dive analysis of one ticker covering up to `N` quarters of history (default 8, i.e., two years).

**Single stock analysis flow**

```mermaid
flowchart TD
    A["analyze_stock(symbol, quarters)"] --> B["get_company_profile()\nFMP /v3/profile/{symbol}"]
    A --> C["get_institutional_holders()\nFMP /v3/institutional-holder/{symbol}"]
    C --> D["Group by dateReported\nSort descending, take top N quarters"]
    D --> E["Per quarter:\nsum shares, count holders\nbuild top_holders[:20]"]
    E --> F["Data quality for most recent quarter:\ncalculate_filtered_metrics(current_all)\ncalculate_coverage_ratio(current, previous)\ncalculate_match_ratio(current, previous)\nreliability_grade()"]
    F --> G{"genuine_ratio >= 0.7\n(current AND oldest quarter)"}
    G -->|"Yes"| H["Calculate shares_trend\n(total shares change over N quarters)"]
    G -->|"No"| I["shares_trend = None\n('insufficient data quality')"]
    E --> J["Classify ALL current holders\nclassify_holder() for each"]
    J --> K["new_positions: new_full holders\nincreased_positions: genuine with change > 0\ndecreased_positions: genuine with change < 0"]
    K --> L["Sort by change magnitude"]
    L --> M["generate_report()\nMarkdown with grade-appropriate warnings"]
```

Sources: [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:79-249]()

### `analyze_stock()` Output Structure

[skills/institutional-flow-tracker/scripts/analyze_single_stock.py:237-249]()

| Key | Description |
|---|---|
| `symbol`, `company_name`, `sector`, `market_cap` | From FMP profile endpoint |
| `quarterly_metrics` | List of per-quarter dicts: `{quarter, total_shares, num_holders, top_holders}` |
| `shares_trend` | `float` (percent change over N quarters) or `None` if data quality is insufficient |
| `holders_trend` | `int` — difference in holder count between most recent and oldest quarter |
| `new_positions` | `list[{name, shares}]` — `new_full` classified holders |
| `increased_positions` | `list[{name, current_shares, change, pct_change}]` — sorted descending by `change` |
| `decreased_positions` | `list[{name, current_shares, change, pct_change}]` — sorted ascending by `change` |
| `data_quality` | `{grade, genuine_ratio, coverage_ratio, match_ratio, genuine_count, total_holders}` |

Note: `closed_positions` is intentionally absent — exits are unreliable with asymmetric quarter data, so the key does not appear in the output dict.

Sources: [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:237-249](), [skills/institutional-flow-tracker/scripts/tests/test_single_stock.py:139-143]()

---

## Report Output Format

Both scripts generate Markdown reports. Filename conventions:

| Script | Filename |
|---|---|
| `track_institutional_flow.py` | `institutional_flow_screening_YYYYMMDD.md` |
| `analyze_single_stock.py` | `institutional_analysis_SYMBOL_YYYYMMDD.md` |

Output directory defaults to `reports/` (created if it doesn't exist). Both scripts accept `--output FILE` and `--output-dir DIR` overrides.

### Screening Report Sections (`generate_report()` in `InstitutionalFlowTracker`)

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:256-403]()

1. **Summary** — Top Accumulators table + Top Distributors table, each showing symbol, company, `percent_change`, grade, institution count change, top holder
2. **Detailed Results** — Per-stock block for top 20: signal direction, data reliability grade, metrics table, top 5 holders list
3. **Methodology** — Explanation of holder classification, grade thresholds, and interpretation guide

Grade C stocks are excluded from all sections. Grade B stocks are labeled "(Reference Only)".

### Single-Stock Report Sections (`generate_report()` in `SingleStockAnalyzer`)

[skills/institutional-flow-tracker/scripts/analyze_single_stock.py:251-482]()

1. **Data quality warning** — "WARNING: UNRELIABLE DATA" for Grade C; "CAUTION: Reference Only" for Grade B
2. **Executive Summary** — Signal label (Strong Accumulation / Moderate Accumulation / Neutral / Moderate Distribution / Strong Distribution) with thresholds based on `shares_trend` and `holders_trend`
3. **Data Quality Assessment** — Table with grade, genuine ratio, coverage ratio, match ratio, genuine count
4. **Historical Institutional Ownership Trend** — Quarter-by-quarter table with QoQ change column
5. **Recent Quarter Changes** — New Positions, Increased Positions (top 10), Decreased Positions (top 10)
6. **Top 20 Current Holders** — Ranked table with shares held, percent of institutional total, latest change
7. **Concentration Analysis** — Top 10 holders' share of total institutional ownership
8. **Methodology Note** — Explains genuine/new_full/exited classification used

---

## CLI Reference

### `track_institutional_flow.py`

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:406-530]()

```
python3 track_institutional_flow.py [OPTIONS]

Required (one of):
  --api-key KEY         FMP API key
  FMP_API_KEY env var

Options:
  --top N               Max results returned (default: 50)
  --min-change-percent  Minimum |percent_change| (default: 10.0)
  --min-market-cap      Minimum market cap in dollars (default: 1B)
  --sector NAME         Filter by sector name
  --min-institutions N  Minimum holder count (default: 10)
  --sort-by FIELD       ownership_change | institution_count_change
  --limit N             Stocks to fetch from screener (default: 100)
  --output FILE         JSON output path
  --output-dir DIR      Report directory (default: reports/)
```

### `analyze_single_stock.py`

[skills/institutional-flow-tracker/scripts/analyze_single_stock.py:485-546]()

```
python3 analyze_single_stock.py SYMBOL [OPTIONS]

Required:
  SYMBOL                Ticker symbol (positional)

Required (one of):
  --api-key KEY         FMP API key
  FMP_API_KEY env var

Options:
  --quarters N          Quarters of history (default: 8)
  --output FILE         Markdown output path
  --output-dir DIR      Report directory (default: reports/)
  --compare-to TICKER   (future feature, not yet implemented)
```

### `track_institution_portfolio.py`

**Status: Not implemented.** This script prints a message directing users to external resources (WhaleWisdom, SEC EDGAR, DataRoma) and exits with code 1. The FMP API organizes institutional data by stock rather than by institution, making full portfolio reconstruction impractical via this API alone.

Sources: [skills/institutional-flow-tracker/scripts/track_institution_portfolio.py:1-107]()

---

## Data Quality: The Asymmetry Problem

The following illustrates why the `data_quality` module is necessary.

**AAPL vs. NFLX data asymmetry comparison**

```mermaid
flowchart LR
    subgraph "AAPL-like (Grade A)"
        A1["~910 genuine holders\nchange << shares"]
        A2["~50 new_full\n~40 exited"]
        A3["genuine_ratio ~0.91\ncoverage_ratio ~1.0\nGrade A"]
        A1 --> A3
        A2 --> A3
    end

    subgraph "NFLX-like (Grade C)"
        N1["~50 genuine holders"]
        N2["~5365 new_full\nchange == shares"]
        N3["genuine_ratio ~0.009\ncoverage_ratio ~27x\nGrade C → excluded"]
        N1 --> N3
        N2 --> N3
    end
```

Without filtering, a stock with 5,415 holders in Q4 and only 201 in Q3 would show a +2,594% change in total shares held — purely an artifact of FMP returning different holder populations per quarter. The `classify_holder()` + `calculate_filtered_metrics()` pipeline reduces this to a reliable percent change derived only from institutions that appear in both quarters.

Sources: [skills/institutional-flow-tracker/scripts/tests/test_matching.py:119-154](), [skills/institutional-flow-tracker/SKILL.md:205-218]()

---

## FMP API Endpoints Used

| Endpoint | Used By | Purpose |
|---|---|---|
| `GET /v3/stock-screener` | `InstitutionalFlowTracker.get_stock_screener()` | Initial universe fetch with `marketCapMoreThan` |
| `GET /v3/institutional-holder/{symbol}` | Both `get_institutional_holders()` methods | All quarterly holder data for a stock |
| `GET /v3/profile/{symbol}` | `SingleStockAnalyzer.get_company_profile()` | Company name, sector, market cap |

All requests use a 30-second timeout. API key is passed via `apikey` query parameter. The free FMP tier allows 250 requests/day, sufficient for analyzing 20–30 stocks in a single screening run.

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:54-79](), [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:51-77]()

---

## Integration With Other Skills

The `SKILL.md` describes three recommended skill combinations:

- **Value Dividend Screener → Institutional Flow Tracker**: Screen for dividend candidates first, then validate with institutional ownership trends. See [Dividend Screeners](#2.3).
- **Portfolio Manager → Institutional Flow Tracker**: Fetch current Alpaca portfolio, run institutional analysis on each holding, flag positions with deteriorating institutional support. See [Additional Skills](#8).
- **Technical Analyst → Institutional Flow Tracker**: Identify technical setups (e.g., VCP breakout), then confirm with institutional accumulation. See [VCP Screener](#2.1).

Sources: [skills/institutional-flow-tracker/SKILL.md:323-353]()

---

## Test Coverage Summary

Tests are located in `skills/institutional-flow-tracker/scripts/tests/` and are imported via `conftest.py` which inserts the `scripts/` directory into `sys.path`.

| Test File | What It Covers |
|---|---|
| `test_filters.py` | `is_tradable_stock()`, `deduplicate_share_classes()`, `_get_share_class_group()` regex anchoring |
| `test_parser_contract.py` | `classify_holder()` field contract (must use `shares`/`change`, not `totalShares`), `calculate_filtered_metrics()`, `reliability_grade()` boundary conditions |
| `test_matching.py` | `calculate_coverage_ratio()`, `calculate_match_ratio()`, AAPL-like and NFLX-like scenario validation |
| `test_single_stock.py` | `SingleStockAnalyzer.analyze_stock()` output structure, source code contract (no `totalShares` references), data quality propagation, `shares_trend = None` when `genuine_ratio < 0.7` |
| `test_tracker_integration.py` | End-to-end `InstitutionalFlowTracker.screen_stocks()`: Grade C exclusion, ETF filtering, missing screener fields, BRK deduplication, output field cleanliness, report generation |

Sources: [skills/institutional-flow-tracker/scripts/tests/test_filters.py:1-163](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:1-143](), [skills/institutional-flow-tracker/scripts/tests/test_matching.py:1-154](), [skills/institutional-flow-tracker/scripts/tests/test_single_stock.py:1-253](), [skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py:1-344]()

---

# Page: Skill Quality and Improvement

# Skill Quality and Improvement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launchd/com.trade-analysis.skill-improvement.plist](launchd/com.trade-analysis.skill-improvement.plist)
- [scripts/run_skill_improvement.sh](scripts/run_skill_improvement.sh)
- [scripts/run_skill_improvement_loop.py](scripts/run_skill_improvement_loop.py)
- [scripts/tests/test_skill_improvement_loop.py](scripts/tests/test_skill_improvement_loop.py)
- [skills/backtest-expert/SKILL.md](skills/backtest-expert/SKILL.md)
- [skills/backtest-expert/references/methodology.md](skills/backtest-expert/references/methodology.md)
- [skills/backtest-expert/scripts/evaluate_backtest.py](skills/backtest-expert/scripts/evaluate_backtest.py)
- [skills/backtest-expert/scripts/tests/conftest.py](skills/backtest-expert/scripts/tests/conftest.py)
- [skills/backtest-expert/scripts/tests/test_evaluate_backtest.py](skills/backtest-expert/scripts/tests/test_evaluate_backtest.py)
- [skills/dual-axis-skill-reviewer/SKILL.md](skills/dual-axis-skill-reviewer/SKILL.md)
- [skills/dual-axis-skill-reviewer/references/llm_review_schema.md](skills/dual-axis-skill-reviewer/references/llm_review_schema.md)
- [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](skills/dual-axis-skill-reviewer/references/scoring_rubric.md)
- [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/__init__.py](skills/dual-axis-skill-reviewer/scripts/tests/__init__.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](skills/dual-axis-skill-reviewer/scripts/tests/conftest.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py)

</details>



This page documents the two systems that maintain quality across all skills in the repository: the **Dual-Axis Skill Reviewer**, which produces reproducible quality scores, and the **Skill Improvement Loop**, which runs those scores on a schedule and applies automated fixes via pull requests.

For detailed documentation of the Dual-Axis Skill Reviewer as a standalone skill, see [7.1](#7.1). For the orchestration logic of the improvement loop, see [7.2](#7.2). For how skills are structured and packaged, see [1.1](#1.1).

---

## System Overview

The two systems form a closed feedback loop. The reviewer produces structured scores and improvement items; the loop consumes those scores, triggers the reviewer and an LLM agent for remediation, and opens pull requests when quality improves.

**Quality Feedback Loop**

```mermaid
flowchart TD
    sched["launchd scheduler\n(daily 05:00)"]
    loop["run_skill_improvement_loop.py\nrun()"]
    lock["acquire_lock()"]
    git["git_safe_check()"]
    state["load_state()\npick_next_skill()"]
    reviewer["run_dual_axis_review.py\nscore_skill()"]
    llm_review["run_llm_review()\nclaude -p"]
    merge["combine_reviews()"]
    threshold{"auto_review.score\n>= SCORE_THRESHOLD (90)?"}
    apply["apply_improvement()\nclaude -p --allowedTools Edit"]
    rescore["run_auto_score()\n(skip_tests=False)"]
    gate{"re_score > pre_score?"}
    pr["gh pr create"]
    summary["write_daily_summary()\nsave_state()"]

    sched --> loop
    loop --> lock
    lock --> git
    git --> state
    state --> reviewer
    reviewer --> llm_review
    llm_review --> merge
    merge --> threshold
    threshold -- "Yes" --> summary
    threshold -- "No" --> apply
    apply --> rescore
    rescore --> gate
    gate -- "Yes" --> pr
    gate -- "No" --> summary
    pr --> summary
```

Sources: [scripts/run_skill_improvement_loop.py:749-858](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-792]()

---

## Dual-Axis Skill Reviewer

The reviewer (`skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py`) evaluates a single `SKILL.md` file along two independent axes and produces a final weighted score.

### Auto-Axis: Deterministic Checks

The `score_skill()` function [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-792]() runs five rule-based checks against the skill's `SKILL.md` and its directory structure. No LLM is involved.

**Auto-Axis Score Components**

| Component | Max Points | What Is Checked |
|---|---|---|
| `metadata_use_case` | 20 | YAML frontmatter exists; `name` matches directory name |
| `workflow_coverage` | 25 | Required section headings present (5 pts each) |
| `execution_safety_reproducibility` | 25 | Bash examples, script path anchoring, `--output-dir` safety, API key setup |
| `supporting_artifacts` | 10 | Files exist: `references/*.md` (4), `scripts/*.py` (3), `tests/test_*.py` (3) |
| `test_health` | 20 | Tests discovered and executed via `run_tests()` |
| **Total** | **100** | |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:462-752](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:1-41]()

**Required Section Headings for `workflow_coverage`**

The reviewer checks for any matching pattern from each group:

| Section | Accepted Headings |
|---|---|
| When to Use | `## When to Use`, `## When to Use This Skill` |
| Prerequisites | `## Prerequisites`, `## Input Requirements` |
| Workflow | `## Workflow`, `## Execution Workflow`, `## <X> Workflow` |
| Output | `## Output`, `## Output Files` |
| Resources | `## Resources`, `## Reference Documents`, `## Data Sources`, `## Available Reference Documentation` |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:504-546]()

**`knowledge_only` Skill Classification**

A skill with zero `scripts/*.py` files but at least one `references/*.md` file is classified as `knowledge_only` by the `score_skill()` function. This avoids penalizing documentation-only skills for the absence of bash command examples and test files. Adjustments include:

- `execution_safety`: grants 8 points without requiring bash blocks
- `supporting_artifacts`: grants partial credit for missing scripts and tests
- `test_health`: marks as `not_applicable` and grants 12 points

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:460-461](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:32-40]()

**Test Discovery and Execution**

The `discover_test_dirs()` function looks for test files in two layouts:

```
skills/<name>/scripts/tests/test_*.py
skills/<name>/tests/test_*.py
```

`run_tests()` invokes `uv run --extra dev pytest` first, falling back to `sys.executable -m pytest` if `uv` is unavailable.

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:187-251]()

### LLM-Axis: Qualitative Review

When `--emit-llm-prompt` is passed, `build_llm_prompt()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:323-388]() generates a structured prompt file listing the skill's files and auto-axis findings. An external LLM (Claude) reads the prompt and returns JSON following this schema:

```json
{
  "score": 0,
  "summary": "one-paragraph assessment",
  "findings": [
    {
      "severity": "high|medium|low",
      "path": "skills/<name>/file.ext",
      "line": 0,
      "message": "problem statement",
      "improvement": "concrete fix"
    }
  ]
}
```

The LLM review JSON is ingested via `load_llm_review()` using `--llm-review-json`.

Sources: [skills/dual-axis-skill-reviewer/references/llm_review_schema.md:1-32](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:262-302]()

### Score Combination

`combine_reviews()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439]() computes the final score as a weighted average:

```
final_score = round(auto_score * auto_weight_norm + llm_score * llm_weight_norm)
```

Default weights are `--auto-weight 0.5` and `--llm-weight 0.5`. When no LLM review is provided, the auto score is used directly (`auto_weight = 1.0`).

Findings from both axes are merged and sorted by severity (`high → medium → low`). If `final_score < 90`, `improvement_items` are populated from the combined findings list.

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439]()

### Score Threshold Policy

| Score Range | Status |
|---|---|
| 90–100 | Production-ready; no improvement required |
| 80–89 | Usable; targeted improvements recommended |
| 70–79 | Notable gaps; strengthen before regular use |
| < 70 | High risk; treat as draft |

Sources: [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:22-27]()

### Report Outputs

Each run of `review_single_skill()` writes two files to `--output-dir` (default: `reports/`):

| File | Format | Contents |
|---|---|---|
| `skill_review_<name>_<timestamp>.json` | JSON | Full report with `auto_review`, `llm_review`, `final_review` |
| `skill_review_<name>_<timestamp>.md` | Markdown | Score breakdown, findings list, improvement items |
| `skill_review_prompt_<name>_<timestamp>.md` | Markdown | LLM prompt (only when `--emit-llm-prompt`) |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:863-929](), [skills/dual-axis-skill-reviewer/SKILL.md:93-97]()

**Reviewer Data Flow (Code Entities)**

```mermaid
flowchart LR
    SKILL_MD["SKILL.md\n(frontmatter + body)"]
    score_skill["score_skill()"]
    parse_frontmatter["parse_frontmatter()"]
    has_heading["has_heading()"]
    extract_bash_blocks["extract_bash_blocks()"]
    run_tests["run_tests()"]
    discover_test_dirs["discover_test_dirs()"]
    auto_review["auto_review dict\n(score, findings,\nscore_breakdown)"]
    build_llm_prompt["build_llm_prompt()"]
    prompt_file["skill_review_prompt_*.md"]
    load_llm_review["load_llm_review()\n--llm-review-json"]
    llm_json["llm_review dict"]
    combine_reviews["combine_reviews()"]
    final_review["final_review dict\n(score, weights,\nimprovement_items)"]
    json_report["skill_review_*.json"]
    md_report["skill_review_*.md"]

    SKILL_MD --> score_skill
    score_skill --> parse_frontmatter
    score_skill --> has_heading
    score_skill --> extract_bash_blocks
    score_skill --> run_tests
    run_tests --> discover_test_dirs
    score_skill --> auto_review
    auto_review --> build_llm_prompt
    build_llm_prompt --> prompt_file
    load_llm_review --> llm_json
    auto_review --> combine_reviews
    llm_json --> combine_reviews
    combine_reviews --> final_review
    final_review --> json_report
    final_review --> md_report
```

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-929]()

---

## Skill Improvement Loop

`scripts/run_skill_improvement_loop.py` is the orchestrator that runs daily, selects the next skill to review, applies scoring, optionally runs LLM review, and submits a pull request if the skill improves.

### Key Constants

| Constant | Value | Purpose |
|---|---|---|
| `SCORE_THRESHOLD` | 90 | Minimum auto score; below this triggers improvement |
| `HISTORY_LIMIT` | 60 | Maximum entries kept in state history |
| `LOG_RETENTION_DAYS` | 30 | Log files older than this are deleted |
| `CLAUDE_TIMEOUT` | 300 s | Timeout for LLM review call |
| `CLAUDE_BUDGET_REVIEW` | $0.50 | Budget cap for review invocation |
| `CLAUDE_BUDGET_IMPROVE` | $2.00 | Budget cap for improvement invocation |
| `IMPROVEMENT_TIMEOUT` | 600 s | Timeout for improvement call |

Sources: [scripts/run_skill_improvement_loop.py:29-36]()

### Lock and State Management

**Lock**: `acquire_lock()` writes the current PID to `logs/.skill_improvement.lock`. If the file exists and the PID is alive, the run exits immediately. Stale PIDs are cleaned up automatically.

**State**: `load_state()` and `save_state()` read and write `logs/.skill_improvement_state.json`. The state records `last_skill_index` (for round-robin) and a `history` array (capped at `HISTORY_LIMIT`).

Sources: [scripts/run_skill_improvement_loop.py:42-131]()

### Git Safety

`git_safe_check()` [scripts/run_skill_improvement_loop.py:69-111]() enforces three preconditions before any mutating operation:

1. Working tree is clean (`git status --porcelain` returns empty output)
2. Current branch is `main`
3. `git pull --ff-only` succeeds

If any check fails, the loop aborts without running improvement.

### Skill Selection

`discover_skills()` [scripts/run_skill_improvement_loop.py:137-146]() scans `skills/*/SKILL.md`, excludes `dual-axis-skill-reviewer` itself (`SELF_SKILL_NAME`), and returns a sorted list of skill names.

`pick_next_skill()` [scripts/run_skill_improvement_loop.py:149-154]() advances `last_skill_index` by one modulo the total skill count, implementing simple round-robin selection across runs.

Sources: [scripts/run_skill_improvement_loop.py:137-154]()

### Scoring and LLM Review

`run_auto_score()` [scripts/run_skill_improvement_loop.py:167-216]() invokes `run_dual_axis_review.py` as a subprocess (via `uv run` with fallback to `sys.executable`), then reads the most recent `reports/skill_review_<name>_*.json` file.

When `emit_prompt=True`, the reviewer generates an LLM prompt file. `run_llm_review()` [scripts/run_skill_improvement_loop.py:219-299]() then calls `claude -p --output-format json --json-schema <schema>` with the prompt as stdin. The response is parsed by `_extract_json_from_claude()`, which uses `json.JSONDecoder.raw_decode()` to extract the first valid JSON object containing a `score` field from potentially prose-wrapped output.

If the LLM review succeeds, the result is written to `reports/llm_review_<name>.json` and `run_auto_score()` is called again with `--llm-review-json` to produce a merged report.

**Improvement trigger**: The loop compares `auto_review.score` (not `final_review.score`) against `SCORE_THRESHOLD`. This prevents the LLM's higher qualitative score from masking deterministic check failures.

Sources: [scripts/run_skill_improvement_loop.py:167-299](), [scripts/run_skill_improvement_loop.py:811-813]()

### Improvement Application

`apply_improvement()` [scripts/run_skill_improvement_loop.py:362-590]() executes the following sequence when the auto score is below 90:

**Improvement Sequence**

```mermaid
sequenceDiagram
    participant loop as "run()"
    participant git as "git"
    participant claude as "claude -p\n--allowedTools Edit"
    participant reviewer as "run_auto_score()"
    participant ruff as "ruff check/format"
    participant precommit as "pre-commit"
    participant gh as "gh pr create"

    loop->>git: "checkout -b skill-improvement/<date>-<name>"
    loop->>claude: "improvement prompt\n(top 10 findings)"
    claude-->>loop: "edits applied"
    loop->>reviewer: "re-score (skip_tests=False)"
    reviewer-->>loop: "re_score"
    alt "re_score > pre_score"
        loop->>ruff: "check --fix + format"
        loop->>git: "add skills/<name>/"
        loop->>precommit: "run --files <staged>"
        loop->>git: "commit + push"
        loop->>gh: "pr create"
    else "re_score <= pre_score"
        loop->>git: "_rollback(): reset + checkout + clean + branch -D"
    end
    loop->>git: "checkout main"
```

Sources: [scripts/run_skill_improvement_loop.py:362-590]()

Key behaviors:

- **Branch naming**: `skill-improvement/<YYYY-MM-DD>-<skill-name>`
- **Duplicate PR guard**: `check_existing_pr()` queries `gh pr list --head <branch> --state open` before creating a new branch
- **Quality gate**: If `re_score <= pre_score` (auto score from `run_auto_score()`), changes are rolled back via `_rollback()` [scripts/run_skill_improvement_loop.py:602-633]()
- **Lint pass**: `ruff check --fix` and `ruff format` run before commit
- **Pre-commit**: Two-pass pre-commit execution; if the second pass still fails, the branch is rolled back

### Daily Summary and Housekeeping

`write_daily_summary()` appends a Markdown entry to `reports/skill-improvement-log/<YYYY-MM-DD>_summary.md` for each skill processed.

At the end of each run (non-dry-run mode):

- `cleanup_merged_branches()`: deletes local `skill-improvement/*` branches whose PRs are in `MERGED` or `CLOSED` state
- `rotate_logs()`: removes `.log` files in `logs/` older than `LOG_RETENTION_DAYS`

Sources: [scripts/run_skill_improvement_loop.py:653-734]()

### Scheduling via launchd

The loop is scheduled on macOS using a launchd agent defined in `launchd/com.trade-analysis.skill-improvement.plist`. It runs daily at 05:00 via the shell wrapper `scripts/run_skill_improvement.sh`.

| Property | Value |
|---|---|
| Label | `com.trade-analysis.skill-improvement` |
| Schedule | Daily at 05:00 |
| Stdout log | `logs/launchd_skill_improvement.log` |
| Stderr log | `logs/launchd_skill_improvement_error.log` |

```bash
# Install
cp launchd/com.trade-analysis.skill-improvement.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.trade-analysis.skill-improvement.plist

# Manual dry-run
bash scripts/run_skill_improvement.sh --dry-run
```

Sources: [launchd/com.trade-analysis.skill-improvement.plist:1-43](), [scripts/run_skill_improvement.sh:1-23]()

---

## Integration with CI

The CI pipeline (see [1.3](#1.3)) enforces quality independently of the improvement loop. The improvement loop operates post-merge on `main`, while CI acts as the merge gate.

**Responsibilities by System**

| Concern | CI Pipeline | Improvement Loop |
|---|---|---|
| Lint (`ruff`) | ✅ Blocks merge | ✅ Auto-fixes before commit |
| Tests (`pytest`) | ✅ Blocks merge | ✅ Re-runs after improvement |
| Security (`bandit`) | ✅ Blocks merge | ❌ Not involved |
| SKILL.md structure | ❌ Not checked | ✅ Auto-axis checks |
| Qualitative content | ❌ Not checked | ✅ LLM-axis review |
| Automated remediation | ❌ Not performed | ✅ PR via `claude -p` |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:1-11](), [scripts/run_skill_improvement_loop.py:1-36]()

---

# Page: Dual-Axis Skill Reviewer

# Dual-Axis Skill Reviewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dual-axis-skill-reviewer/SKILL.md](skills/dual-axis-skill-reviewer/SKILL.md)
- [skills/dual-axis-skill-reviewer/references/llm_review_schema.md](skills/dual-axis-skill-reviewer/references/llm_review_schema.md)
- [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](skills/dual-axis-skill-reviewer/references/scoring_rubric.md)
- [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/__init__.py](skills/dual-axis-skill-reviewer/scripts/tests/__init__.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](skills/dual-axis-skill-reviewer/scripts/tests/conftest.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py)

</details>



This page documents the Dual-Axis Skill Reviewer skill: its scoring model, CLI interface, two-phase review workflow, and output formats. This skill is part of the quality infrastructure described in section [7](). For the automated loop that calls this reviewer as part of continuous improvement, see [7.2]().

---

## Purpose

The Dual-Axis Skill Reviewer evaluates any skill in a `skills/*/SKILL.md` layout against a two-axis rubric:

- **Auto-axis**: Fully deterministic checks implemented in Python — frontmatter validation, required section headings, bash command safety, API key documentation, artifact presence, and live test execution.
- **LLM-axis**: Qualitative deep review covering instruction correctness, script logic, test coverage gaps, and operator usability. The LLM is invoked externally and its result is ingested as JSON.

The final score is a configurable weighted average of the two axes. Scores below 90 trigger a mandatory improvement item list in the report.

The reviewer is cross-project: `--project-root` points it at any repository following the `skills/*/SKILL.md` convention.

---

## File Layout

```
skills/dual-axis-skill-reviewer/
├── SKILL.md
├── scripts/
│   ├── run_dual_axis_review.py          ← single-file CLI tool
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_run_dual_axis_review.py
└── references/
    ├── scoring_rubric.md
    └── llm_review_schema.md
```

Sources: [skills/dual-axis-skill-reviewer/SKILL.md:1-119](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:1-32]()

---

## High-Level Architecture

**Diagram: Data Flow Through the Two Axes**

```mermaid
flowchart TD
    A["skills/*/SKILL.md"] --> B["discover_skills()"]
    B --> C["pick_skill()"]
    C --> D["score_skill()\n(auto-axis)"]
    D --> E["auto_review dict"]

    E -->|"--emit-llm-prompt"| F["build_llm_prompt()"]
    F --> G["reports/skill_review_prompt_*.md"]

    G -->|"human routes to LLM"| H["External LLM"]
    H --> I["llm_review.json\n(per llm_review_schema.md)"]

    I -->|"--llm-review-json"| J["load_llm_review()"]
    J --> K["llm_review dict"]

    E --> L["combine_reviews()"]
    K --> L
    L --> M["final_review dict"]

    M --> N["to_markdown()"]
    M --> O["json.dumps()"]
    N --> P["reports/skill_review_*.md"]
    O --> Q["reports/skill_review_*.json"]
```

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:863-929]()

---

## Auto-Axis Scoring Model

The `score_skill()` function [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-792]() applies five independent scoring components. Each component has a fixed point budget; the components sum to 100.

| Component | Max Points | What is checked |
|---|---|---|
| `metadata_use_case` | 20 | YAML frontmatter present, `name` field matches directory name |
| `workflow_coverage` | 25 | Required section headings present (`When to Use`, `Prerequisites`, `Workflow`, `Output`, `Resources`) |
| `execution_safety_reproducibility` | 25 | Bash examples exist, repo-root script paths used, `--output-dir` not pointing inside `scripts/`, API key setup commands present |
| `supporting_artifacts` | 10 | `references/*.md` files present, `scripts/*.py` files present, `test_*.py` test files present |
| `test_health` | 20 | Live `pytest` execution result: passed / failed / not_found / timeout / skipped |

**Diagram: score_skill() Internal Flow and Point Allocation**

```mermaid
flowchart LR
    subgraph "score_skill()"
        FM["parse_frontmatter()\n→ metadata_use_case\n(max 20)"]
        WF["has_heading()\nper required_sections dict\n→ workflow_coverage\n(max 25)"]
        ES["extract_bash_blocks()\ncollect_output_dir_values()\n→ execution_safety_reproducibility\n(max 25)"]
        SA["glob scripts/*.py\nglob references/*.md\ndiscover_test_dirs()\n→ supporting_artifacts\n(max 10)"]
        TH["run_tests()\n→ test_health\n(max 20)"]
    end

    FM --> TOTAL["total_score\n= sum, capped 0–100"]
    WF --> TOTAL
    ES --> TOTAL
    SA --> TOTAL
    TH --> TOTAL
```

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:462-792](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:1-41]()

---

### Skill Type Classification

Before scoring, `score_skill()` classifies the skill as either `knowledge_only` or `execution_or_hybrid`:

```
skill_type = "knowledge_only" if script_count == 0 and ref_count > 0 else "execution_or_hybrid"
```
[skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:460-460]()

`knowledge_only` skills receive adjusted scoring:

- **No bash examples required**: `exec_score += 8` instead of a medium-severity finding.
- **No scripts required**: `supporting_artifacts` awards 3 points as if scripts were present.
- **No tests required**: `supporting_artifacts` awards 2 points; `test_health` awards 12 points with status `not_applicable`.
- **Output section**: Missing `## Output` is a `low` finding (not `medium`), and partial credit (3 pts) is still awarded.

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:584-598](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:680-706](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:33-41]()

---

### Required Section Headings

The `workflow_coverage` check uses the `required_sections` dictionary with regex patterns, allowing alternate heading names:

| Logical Section | Accepted Headings |
|---|---|
| When to Use | `## When to Use`, `## When to Use This Skill` |
| Prerequisites | `## Prerequisites`, `## Input Requirements` |
| Workflow | `## Workflow`, `## Execution Workflow`, `## Evaluation Process`, `## <X> Workflow` |
| Output | `## Output`, `## Output Files` |
| Resources | `## Resources`, `## Reference Documents`, `## Data Sources`, `## Available Reference Documentation`, `## <X> Reference Documentation` |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:505-521]()

---

### Execution Safety Checks

The `execution_safety_reproducibility` component checks three distinct properties:

1. **Bash blocks exist** (`extract_bash_blocks()`) — 6 points.
2. **Script paths are repo-root anchored** — checks that at least one bash block contains `skills/<skill-name>/scripts/` — 5 points.
3. **`--output-dir` is not inside `scripts/`** (`collect_output_dir_values()`) — 5 points if clean; finding if `"/scripts"` appears in the value.
4. **API key setup** — 4 points if skill does not use APIs; 4 points if an `export FMP_API_KEY=...` pattern or `--api-key <value>` is found; 2 points if API key is mentioned but no setup command shown.
5. **Reference paths are fully qualified** — 5 points if all backtick-quoted reference paths start with `skills/<skill-name>/references/`; 3 points if no reference paths appear; 2 points if mixed.

The `requires_api_key` frontmatter field overrides the auto-detection of API usage:

```yaml
requires_api_key: false   # skip API key checks entirely
```

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:549-660]()

---

### Test Execution

`run_tests()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:197-251]() discovers test directories via `discover_test_dirs()`, which checks both `scripts/tests/` and `tests/` layouts. It prefers `uv run --extra dev pytest` and falls back to `sys.executable -m pytest`. A 180-second timeout is enforced.

| `test_status` | `test_score` | Condition |
|---|---|---|
| `passed` | 20 | All tests pass |
| `not_found` or `tool_missing` | 6 if test files exist, else 0 | Test runner unavailable |
| `timeout` | 2 | Tests exceed 180 s |
| `failed` | 0 + high finding | Any test failure |
| `skipped` | 8 if test files exist, else 0 | `--skip-tests` passed |
| `not_applicable` | 12 | `knowledge_only` with no scripts |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:708-751]()

---

## Score Threshold Policy

| Score Range | Interpretation |
|---|---|
| 90–100 | Production-ready baseline |
| 80–89 | Usable with targeted improvements |
| 70–79 | Notable gaps; strengthen before regular use |
| < 70 | High risk; treat as draft |

When `final_score < 90`, `combine_reviews()` populates `improvement_items` from all findings with non-empty `message` and `improvement` fields. These appear as a mandatory section in the Markdown report.

Sources: [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:23-31](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:422-438]()

---

## LLM-Axis Workflow

The LLM axis is a three-step decoupled process:

**Diagram: LLM-Axis Interaction Protocol**

```mermaid
sequenceDiagram
    participant "Operator" as op
    participant "run_dual_axis_review.py" as script
    participant "External LLM" as llm
    participant "reports/" as reports

    op->>script: "--emit-llm-prompt"
    script->>script: "score_skill() → auto_review"
    script->>script: "collect_skill_inventory()"
    script->>script: "build_llm_prompt()"
    script->>reports: "skill_review_prompt_<skill>_<ts>.md"

    op->>llm: "Submit prompt file"
    llm->>op: "JSON: {score, summary, findings[]}"
    op->>reports: "Save as llm_review.json"

    op->>script: "--llm-review-json llm_review.json"
    script->>script: "load_llm_review()"
    script->>script: "combine_reviews(auto_review, llm_review, auto_weight, llm_weight)"
    script->>reports: "skill_review_<skill>_<ts>.json"
    script->>reports: "skill_review_<skill>_<ts>.md"
```

Sources: [skills/dual-axis-skill-reviewer/SKILL.md:48-82](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:323-388](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:262-302]()

---

### LLM Prompt Generation

`build_llm_prompt()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:323-388]() calls `collect_skill_inventory()` to enumerate:
- `skill_md`: path to `SKILL.md`
- `scripts`: all `scripts/*.py` files
- `tests`: all `test_*.py` files in both supported test layouts
- `references`: all `references/*.md` files

The prompt includes the auto-axis baseline score and findings as "for reference only; verify independently" context. The LLM is instructed to output strict JSON matching the schema in `references/llm_review_schema.md`.

### LLM Review JSON Schema

The expected JSON shape, as defined in [skills/dual-axis-skill-reviewer/references/llm_review_schema.md:1-32]():

```json
{
  "score": 0,
  "summary": "one-paragraph assessment",
  "findings": [
    {
      "severity": "high|medium|low",
      "path": "skills/<skill-name>/file.ext",
      "line": 0,
      "message": "problem statement",
      "improvement": "concrete fix"
    }
  ]
}
```

`load_llm_review()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:262-302]() validates:
- `score` must be numeric; clamped to `[0, 100]`.
- `findings` must be a list of dicts.
- `severity` values are normalized via `normalize_severity()` (invalid values fall back to `"medium"`).

---

## Score Combination

`combine_reviews()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439]() computes the weighted final score:

```
final_score = round(auto_score * (auto_weight / (auto_weight + llm_weight))
                  + llm_score  * (llm_weight  / (auto_weight + llm_weight)))
```

If both weights are zero, they default to `0.5 / 0.5`. If no LLM review is provided, `final_score = auto_score` and `auto_weight = 1.0`.

Findings from both axes are merged into a single list, tagged with `"axis": "auto"` or `"axis": "llm"`, and sorted by severity (`high → medium → low`).

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439]()

---

## CLI Reference

All arguments are handled by `parse_args()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:38-98]():

| Argument | Default | Description |
|---|---|---|
| `--project-root` | `.` | Root of the project containing `skills/*/SKILL.md` |
| `--skill` | _(random)_ | Skill name (e.g. `vcp-screener`) or path to `SKILL.md` |
| `--seed` | _(none)_ | Integer seed for reproducible random skill selection |
| `--output-dir` | `reports` | Directory where JSON and Markdown reports are written |
| `--skip-tests` | `false` | Skip live test execution |
| `--emit-llm-prompt` | `false` | Write LLM prompt file to `--output-dir` |
| `--llm-review-json` | _(none)_ | Path to LLM review JSON for axis merge |
| `--all` | `false` | Review all skills sequentially; print summary table |
| `--auto-weight` | `0.5` | Auto-axis weight when LLM score is provided |
| `--llm-weight` | `0.5` | LLM-axis weight when LLM score is provided |

### Skill Selection

`discover_skills()` globs `skills/*/SKILL.md` from `--project-root`. `pick_skill()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:106-122]() resolves `--skill` by:
1. Direct path if it ends in `SKILL.md` and exists.
2. Directory-relative path if `/` is present in the value.
3. Skill folder name match.
4. Falls back to random choice (with optional `--seed`).

---

## Batch Review (`--all`)

`_run_all()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:974-1027]() iterates over all discovered skill files, calls `review_single_skill()` for each, and prints a summary table:

```
Skill                                    Score Pass High
---------------------------------------------------------
vcp-screener                                88   NO    1
canslim-screener                            92  YES    0
dual-axis-skill-reviewer                    95  YES    0

Total: 3 skills, 2 passed, 1 failed
```

A summary JSON is written to `reports/skill_review_all_<timestamp>.json`. The exit code is `0` only if all skills score ≥ 90.

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:974-1027]()

---

## Output Files

| File | When created |
|---|---|
| `reports/skill_review_<skill>_<timestamp>.json` | Always (single-skill mode) |
| `reports/skill_review_<skill>_<timestamp>.md` | Always (single-skill mode) |
| `reports/skill_review_prompt_<skill>_<timestamp>.md` | Only with `--emit-llm-prompt` |
| `reports/skill_review_all_<timestamp>.json` | Only with `--all` |

The JSON report mirrors the full `report` dict assembled in `review_single_skill()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:914-929]():

```
report
├── generated_at
├── seed
├── selection_mode         ("manual" | "random")
├── skill_name
├── skill_file
├── auto_review            (from score_skill())
│   ├── score
│   ├── score_breakdown    {metadata_use_case, workflow_coverage, ...}
│   ├── skill_type         ("knowledge_only" | "execution_or_hybrid")
│   ├── findings[]
│   ├── test_status
│   ├── test_command
│   └── test_output
├── llm_review             (from load_llm_review())
│   ├── provided           (bool)
│   ├── score
│   ├── summary
│   └── findings[]
├── final_review           (from combine_reviews())
│   ├── score
│   ├── weights            {auto_weight, llm_weight}
│   ├── improvements_required
│   ├── improvement_items[]
│   └── findings[]         (merged, tagged with "axis")
└── llm_prompt_file        (path | null)
```

The Markdown report is produced by `to_markdown()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:795-860]() and includes sections: Auto Score Breakdown, Score Weights, Findings (Combined), Test Verification (Auto Axis), and — when triggered — Improvement Items (Final Score < 90).

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:863-929](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:795-860]()

---

## Cross-Project Usage

The script requires only `pyyaml>=6.0` (declared via inline script metadata at [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:1-5]()) and runs standalone with `uv run`. To review a different project:

```bash
REVIEWER=~/.claude/skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py

uv run "$REVIEWER" \
  --project-root /path/to/other/project \
  --skill vcp-screener \
  --emit-llm-prompt \
  --output-dir reports/
```

The global install method uses a symlink:

```bash
ln -sfn /path/to/claude-trading-skills/skills/dual-axis-skill-reviewer \
  ~/.claude/skills/dual-axis-skill-reviewer
```

Sources: [skills/dual-axis-skill-reviewer/SKILL.md:99-107](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:6-11]()

---

## Integration with the Skill Improvement Loop

The Skill Improvement Loop (see [7.2]()) calls this reviewer programmatically via `run_auto_score`, which wraps `score_skill()` directly. It also drives the `run_llm_review` step that submits the generated prompt to the `claude` CLI, then feeds the resulting JSON back through `--llm-review-json`. The `improvements_required` flag and `improvement_items` list in `final_review` are the primary signals consumed by the improvement loop to decide whether to apply edits and open a pull request.

---

## Key Functions Reference

**Diagram: Function Dependency Map**

```mermaid
flowchart TD
    main["main()"] --> discover_skills["discover_skills()"]
    main --> pick_skill["pick_skill()"]
    main --> review_single_skill["review_single_skill()"]
    main --> _run_all["_run_all()"]

    review_single_skill --> score_skill["score_skill()"]
    review_single_skill --> load_llm_review["load_llm_review()"]
    review_single_skill --> combine_reviews["combine_reviews()"]
    review_single_skill --> build_llm_prompt["build_llm_prompt()"]
    review_single_skill --> to_markdown["to_markdown()"]

    score_skill --> parse_frontmatter["parse_frontmatter()"]
    score_skill --> has_heading["has_heading()"]
    score_skill --> extract_bash_blocks["extract_bash_blocks()"]
    score_skill --> collect_output_dir_values["collect_output_dir_values()"]
    score_skill --> discover_test_dirs["discover_test_dirs()"]
    score_skill --> run_tests["run_tests()"]
    score_skill --> find_line["find_line()"]

    build_llm_prompt --> collect_skill_inventory["collect_skill_inventory()"]
    build_llm_prompt --> discover_test_dirs

    load_llm_review --> normalize_severity["normalize_severity()"]

    _run_all --> review_single_skill
```

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:101-251](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:305-439](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:932-1031]()

| Function | Lines | Role |
|---|---|---|
| `main()` | 932–971 | Argument parsing, skill selection, single-skill dispatch |
| `_run_all()` | 974–1027 | Batch mode; summary table and JSON |
| `review_single_skill()` | 863–929 | Full pipeline: score → prompt → merge → write files |
| `score_skill()` | 442–792 | All auto-axis checks; returns `auto_review` dict |
| `load_llm_review()` | 262–302 | Parse, validate, and normalize LLM JSON |
| `combine_reviews()` | 391–439 | Weighted average + merged findings list |
| `build_llm_prompt()` | 323–388 | Construct LLM review request from inventory + auto baseline |
| `collect_skill_inventory()` | 305–320 | Enumerate `SKILL.md`, scripts, tests, references |
| `run_tests()` | 197–251 | Execute pytest via `uv` or `python -m pytest` |
| `discover_test_dirs()` | 187–194 | Find `scripts/tests/` and `tests/` layouts |
| `parse_frontmatter()` | 138–167 | Extract YAML block from top of SKILL.md |
| `to_markdown()` | 795–860 | Render `report` dict to Markdown |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:101-1031]()

---

# Page: Skill Improvement Loop

# Skill Improvement Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launchd/com.trade-analysis.skill-improvement.plist](launchd/com.trade-analysis.skill-improvement.plist)
- [scripts/run_skill_improvement.sh](scripts/run_skill_improvement.sh)
- [scripts/run_skill_improvement_loop.py](scripts/run_skill_improvement_loop.py)
- [scripts/tests/test_skill_improvement_loop.py](scripts/tests/test_skill_improvement_loop.py)
- [skills/backtest-expert/SKILL.md](skills/backtest-expert/SKILL.md)
- [skills/backtest-expert/references/methodology.md](skills/backtest-expert/references/methodology.md)
- [skills/backtest-expert/scripts/evaluate_backtest.py](skills/backtest-expert/scripts/evaluate_backtest.py)
- [skills/backtest-expert/scripts/tests/conftest.py](skills/backtest-expert/scripts/tests/conftest.py)
- [skills/backtest-expert/scripts/tests/test_evaluate_backtest.py](skills/backtest-expert/scripts/tests/test_evaluate_backtest.py)
- [skills/dual-axis-skill-reviewer/SKILL.md](skills/dual-axis-skill-reviewer/SKILL.md)
- [skills/dual-axis-skill-reviewer/references/llm_review_schema.md](skills/dual-axis-skill-reviewer/references/llm_review_schema.md)
- [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](skills/dual-axis-skill-reviewer/references/scoring_rubric.md)
- [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/__init__.py](skills/dual-axis-skill-reviewer/scripts/tests/__init__.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](skills/dual-axis-skill-reviewer/scripts/tests/conftest.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py)

</details>



This page documents the automated skill improvement orchestration system in `scripts/run_skill_improvement_loop.py`. It covers how skills are selected, scored, improved by Claude, and submitted as pull requests without human intervention.

For information about the scoring methodology itself (auto-axis checks and LLM score merging), see the [Dual-Axis Skill Reviewer](#7.1). This page focuses on the orchestration loop that drives the reviewer and acts on its output.

---

## Overview

The Skill Improvement Loop is a scheduled process that cycles through every skill in the repository one at a time, scores it with the Dual-Axis Skill Reviewer, invokes Claude via the `claude` CLI to apply improvements when the score falls below a threshold, and opens a GitHub pull request with the changes. State is persisted across runs so the loop advances to the next skill on each invocation.

| Constant | Value | Purpose |
|---|---|---|
| `SCORE_THRESHOLD` | `90` | Minimum auto score to skip improvement |
| `HISTORY_LIMIT` | `60` | Max history entries retained in state file |
| `LOG_RETENTION_DAYS` | `30` | Age at which log files are deleted |
| `CLAUDE_TIMEOUT` | `300` s | Timeout for `claude -p` review call |
| `IMPROVEMENT_TIMEOUT` | `600` s | Timeout for `claude -p` improvement call |
| `CLAUDE_BUDGET_REVIEW` | `$0.50` | Max spend for LLM review step |
| `CLAUDE_BUDGET_IMPROVE` | `$2.00` | Max spend for improvement step |
| `CLAUDE_RETRIES` | `2` | LLM review retry attempts |

Sources: [scripts/run_skill_improvement_loop.py:23-36]()

---

## Scheduling and Entry Points

The loop is designed to run on a schedule via macOS `launchd`. Three files form the entry-point chain:

**Scheduled execution diagram**

```mermaid
flowchart LR
  plist["launchd/com.trade-analysis.skill-improvement.plist"]
  shell["scripts/run_skill_improvement.sh"]
  python["scripts/run_skill_improvement_loop.py\nmain()"]
  run["run()"]

  plist -->|"5:00 AM daily"| shell
  shell -->|"python3"| python
  python --> run
```

Sources: [launchd/com.trade-analysis.skill-improvement.plist:1-42](), [scripts/run_skill_improvement.sh:1-22](), [scripts/run_skill_improvement_loop.py:861-868]()

The plist fires the shell script at 05:00 daily. The shell script sets `PATH`, loads `.envrc` for `GH_TOKEN`, and invokes `run_skill_improvement_loop.py`. The `main()` function resolves `--project-root` and delegates to `run()`, which contains all orchestration logic.

A `--dry-run` flag is accepted: when set, git checks are skipped, LLM review is skipped, and `apply_improvement` returns `None` without creating branches or PRs.

---

## Full Orchestration Flow

**Main run() control flow**

```mermaid
flowchart TD
  start["run()"]
  lock["acquire_lock()\nwrites PID to logs/.skill_improvement.lock"]
  git["git_safe_check()\nclean tree + main branch + git pull"]
  discover["discover_skills()\nfinds skills/*/SKILL.md\nexcludes dual-axis-skill-reviewer"]
  state["load_state()\nlogs/.skill_improvement_state.json"]
  pick["pick_next_skill()\nround-robin by last_skill_index"]
  score["run_auto_score()\n--emit-llm-prompt"]
  llm["run_llm_review()\nclaude -p"]
  merge["run_auto_score()\n--llm-review-json"]
  threshold{{"auto_score\n>= 90?"}}
  improve["apply_improvement()"]
  summary["write_daily_summary()\nreports/skill-improvement-log/"]
  save["save_state()"]
  cleanup["cleanup_merged_branches()\nrotate_logs()"]
  release["release_lock()"]

  start --> lock
  lock -->|"acquired"| git
  git -->|"ok"| discover
  discover --> state
  state --> pick
  pick --> score
  score --> llm
  llm -->|"JSON saved"| merge
  merge --> threshold
  threshold -->|"yes"| summary
  threshold -->|"no"| improve
  improve --> summary
  summary --> save
  save --> cleanup
  cleanup --> release
```

Sources: [scripts/run_skill_improvement_loop.py:749-858]()

---

## Lock Management

The lock prevents concurrent executions. `acquire_lock` writes the current process PID to `logs/.skill_improvement.lock`. On entry it checks whether the PID in an existing lock file corresponds to a live process via `os.kill(old_pid, 0)`. A stale PID (process not found) causes the lock file to be removed and re-acquired. `release_lock` deletes the file unconditionally.

Sources: [scripts/run_skill_improvement_loop.py:42-64]()

---

## Git Safety Check

`git_safe_check` performs three sequential checks before any write operations:

1. **Clean working tree**: `git status --porcelain` must be empty.
2. **Main branch**: `git rev-parse --abbrev-ref HEAD` must return `main`.
3. **Fast-forward pull**: `git pull --ff-only` must succeed.

Any failure causes an early return of `False` and the loop exits with code `1`. The check is bypassed in `--dry-run` mode.

Sources: [scripts/run_skill_improvement_loop.py:69-111]()

---

## State Management

State is a JSON object persisted at `logs/.skill_improvement_state.json`.

```
{
  "last_skill_index": 4,
  "history": [
    {
      "skill": "vcp-screener",
      "score": 87,
      "improved": true,
      "timestamp": "2025-06-01T05:03:12"
    },
    ...
  ]
}
```

| Field | Type | Purpose |
|---|---|---|
| `last_skill_index` | `int` | Index of the last skill processed; drives round-robin |
| `history` | `list` | Per-run records trimmed to `HISTORY_LIMIT` (60) entries |

`load_state` returns `{"last_skill_index": -1, "history": []}` when no file exists. `save_state` trims the history list before writing.

Sources: [scripts/run_skill_improvement_loop.py:117-131]()

---

## Skill Selection

**Skill discovery and round-robin selection**

```mermaid
flowchart LR
  skills_dir["skills/ directory"]
  discover["discover_skills()\nglob skills/*/SKILL.md\nsorted alphabetically\nexcludes SELF_SKILL_NAME"]
  pick["pick_next_skill()\nidx = (last_skill_index + 1) % len(skills)\nupdates state"]
  skill["selected skill name"]

  skills_dir --> discover --> pick --> skill
```

Sources: [scripts/run_skill_improvement_loop.py:137-154]()

`discover_skills` returns skill folder names (not paths) for every child of `skills/` that contains a `SKILL.md` and is not `dual-axis-skill-reviewer` (the constant `SELF_SKILL_NAME`). The reviewer is excluded to prevent it from improving itself.

`pick_next_skill` advances `last_skill_index` by one modulo the total skill count, ensuring all skills are reviewed in rotation regardless of how many runs occur between each.

---

## Scoring: run_auto_score

`run_auto_score` invokes `skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py` as a subprocess and returns the parsed JSON report.

**Invocation detail**

```mermaid
sequenceDiagram
  participant loop as "run_skill_improvement_loop.py"
  participant cmd as "_build_reviewer_cmd()"
  participant reviewer as "run_dual_axis_review.py"
  participant reports as "reports/skill_review_<skill>_<ts>.json"

  loop->>cmd: "resolve uv or sys.executable"
  loop->>reviewer: "uv run --extra dev python ... --project-root --skill --output-dir [--skip-tests] [--emit-llm-prompt] [--llm-review-json]"
  reviewer-->>reports: "writes JSON report"
  loop->>reports: "glob skill_review_<skill>_*.json (newest)"
  reports-->>loop: "parsed dict"
```

Sources: [scripts/run_skill_improvement_loop.py:160-216]()

`_build_reviewer_cmd` prefers `uv run --extra dev` if `uv` is on `PATH`; otherwise falls back to `sys.executable`. If the `uv` invocation fails (non-zero return), the function retries with `sys.executable`.

The function is called three times during a single loop iteration:

| Call | Flags | Purpose |
|---|---|---|
| 1st | `--emit-llm-prompt`, `--skip-tests` | Initial score + prompt generation |
| 2nd | `--llm-review-json`, `--skip-tests` | Merge LLM review into final score |
| 3rd (inside `apply_improvement`) | `--skip-tests=False` | Quality gate re-score after edits |

---

## LLM Review: run_llm_review

`run_llm_review` reads the prompt file emitted by `--emit-llm-prompt` from the first `run_auto_score` call and passes it to the `claude` CLI.

**LLM review call parameters**

```
claude -p
  --output-format json
  --json-schema <inline schema>
  --max-turns 1
  --max-budget-usd=0.50
```

The inline JSON schema enforces the structure `{score, summary, findings[]}` where each finding has `{severity, path, line, message, improvement}`.

`_extract_json_from_claude` parses the response. It first tries to unwrap the `claude --output-format json` envelope (which places the model's text in `result` or `content[].text`), then uses `json.JSONDecoder.raw_decode` scanning for the first `{` that yields a dict containing a `score` key. This approach handles braces inside string values and trailing JSON objects without greedy regex failures.

On success, the result is written to `reports/llm_review_<skill>.json` and passed back into `run_auto_score` via `--llm-review-json` to produce a merged final score.

Sources: [scripts/run_skill_improvement_loop.py:219-336]()

---

## Improvement: apply_improvement

`apply_improvement` is called when `auto_review.score < SCORE_THRESHOLD`. It performs the following sequence:

**Improvement branch workflow**

```mermaid
flowchart TD
  check_pr["check_existing_pr()\ngh pr list --head <branch>"]
  branch_name["branch: skill-improvement/YYYY-MM-DD-<skill>"]
  delete_old["git branch -D <branch> (cleanup stale)"]
  checkout["git checkout -b <branch>"]
  build_prompt["build improvement prompt\nfrom final_review.improvement_items[:10]"]
  claude_improve["claude -p\n--allowedTools Read,Edit,Write,Glob,Grep\n--max-budget-usd=2.00\ntimeout=600s"]
  rescore["run_auto_score(skip_tests=False)\nquality gate"]
  compare{{"re_score\n> pre_score\n(auto_review)?"}}
  rollback["_rollback()\ngit reset / checkout / clean / branch -D"]
  ruff["ruff check --fix\nruff format"]
  stage["git add skills/<skill>/"]
  precommit["pre-commit run --files <staged>"]
  commit["git commit -m 'Improve <skill> (score A -> B)'"]
  push["git push -u origin <branch>"]
  pr["gh pr create\n--head <branch>\n--title / --body"]
  ret_report["return re_report"]

  check_pr -->|"no open PR"| delete_old
  delete_old --> checkout
  checkout --> build_prompt
  build_prompt --> claude_improve
  claude_improve -->|"returncode 0"| rescore
  claude_improve -->|"failure"| rollback
  rescore --> compare
  compare -->|"yes"| ruff
  compare -->|"no"| rollback
  ruff --> stage
  stage --> precommit
  precommit -->|"ok or auto-fixed"| commit
  precommit -->|"still failing"| rollback
  commit --> push
  push --> pr
  pr --> ret_report
```

Sources: [scripts/run_skill_improvement_loop.py:362-599]()

Key design decisions:

- **Score comparison uses `auto_review.score`**, not `final_review.score`. This prevents LLM score inflation from masking regressions in deterministic checks. [scripts/run_skill_improvement_loop.py:395]()
- **Pre-commit hooks run twice**: once to auto-fix, once to verify the fixes resolved all issues. [scripts/run_skill_improvement_loop.py:486-520]()
- **`check_existing_pr`** prevents duplicate PRs if the loop runs again before the previous PR is resolved. [scripts/run_skill_improvement_loop.py:342-359]()
- **`_rollback`** resets staged files, checks out originals, removes untracked files, and deletes the branch before returning to `main`. [scripts/run_skill_improvement_loop.py:602-633]()

The `finally` block on `apply_improvement` always runs `git checkout main`, ensuring the working directory is left on `main` regardless of outcome. [scripts/run_skill_improvement_loop.py:592-599]()

---

## Quality Gate Summary

```mermaid
flowchart LR
  pre["pre_score = report[auto_review][score]"]
  edits["Claude edits skills/<skill>/"]
  rescore["run_auto_score(skip_tests=False)"]
  re_score["re_score = re_report[auto_review][score]"]
  gate{{"re_score > pre_score?"}}
  commit_path["ruff → pre-commit → git commit → gh pr create"]
  rollback_path["_rollback()"]

  pre --> edits --> rescore --> re_score --> gate
  gate -->|"yes"| commit_path
  gate -->|"no"| rollback_path
```

Sources: [scripts/run_skill_improvement_loop.py:443-458]()

---

## Daily Summary and State Update

After each run (regardless of improvement), `write_daily_summary` appends a Markdown entry to `reports/skill-improvement-log/YYYY-MM-DD_summary.md`. Each entry records the skill name, final score, whether improvement occurred, and the count of high-severity findings.

The `state["history"]` list is updated with `{skill, score, improved, timestamp}` and saved via `save_state`. The list is automatically trimmed to `HISTORY_LIMIT` (60) entries.

Sources: [scripts/run_skill_improvement_loop.py:653-671](), [scripts/run_skill_improvement_loop.py:840-848]()

---

## Cleanup

Two cleanup functions run at the end of each non-dry-run invocation:

| Function | Action |
|---|---|
| `cleanup_merged_branches` | Queries `gh pr view` for each local `skill-improvement/*` branch; deletes branches whose PR state is `MERGED` or `CLOSED` |
| `rotate_logs` | Deletes `.log` files in `logs/` older than `LOG_RETENTION_DAYS` (30 days) |

Both functions are no-ops if the required CLI tools (`gh`, log directory) are absent.

Sources: [scripts/run_skill_improvement_loop.py:677-734]()

---

## File and Directory Reference

| Path | Role |
|---|---|
| `scripts/run_skill_improvement_loop.py` | Main orchestrator |
| `scripts/run_skill_improvement.sh` | Shell wrapper for launchd |
| `launchd/com.trade-analysis.skill-improvement.plist` | macOS launchd schedule (05:00 daily) |
| `logs/.skill_improvement_state.json` | Persistent run state (index + history) |
| `logs/.skill_improvement.lock` | PID lock file |
| `logs/skill_improvement.log` | Rotating run log |
| `reports/skill_review_<skill>_<ts>.json` | Auto-score report from reviewer |
| `reports/llm_review_<skill>.json` | LLM review JSON before merging |
| `reports/skill_review_prompt_<skill>_<ts>.md` | Prompt sent to LLM axis |
| `reports/skill-improvement-log/<date>_summary.md` | Daily summary |
| `skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py` | Invoked by `run_auto_score` |

Sources: [scripts/run_skill_improvement_loop.py:23-36](), [scripts/run_skill_improvement_loop.py:209-216]()

---

## Integration with CI

The improvement loop runs outside of CI (via launchd) but produces pull requests that then flow through the standard GitHub Actions pipeline. The CI pipeline runs `ruff` linting and per-skill `pytest` isolation on every PR, so any improvements submitted by the loop are validated by the same checks applied to all other changes. See [1.3](#1.3) for the CI pipeline details.

---

# Page: Additional Skills

# Additional Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [zip-packages/theme-detector.zip](zip-packages/theme-detector.zip)

</details>



This page documents the skills in the `claude-trading-skills` repository that are not covered by dedicated top-level wiki sections. It covers three primary skills with non-trivial scripted logic — Options Strategy Advisor, Pair Trade Screener, and Portfolio Manager — followed by a reference catalog of lighter-weight utility skills (chart analysts, research assistants, calendar tools, and timing detectors).

For skills covered elsewhere: stock screeners (VCP, CANSLIM, Dividend, Theme, Earnings Trade) are documented in [Stock Screening Skills](#2); market breadth, bubble, and regime tools are in [Market Analysis Skills](#3); the edge pipeline is in [Edge Strategy Pipeline](#4); the Kanchi dividend system is in [Kanchi Dividend System](#5); the institutional flow tracker is in [Institutional Flow Tracker](#6); and quality/review infrastructure is in [Skill Quality and Improvement](#7).

---

## Skill-to-Code Reference Map

The following diagram maps each skill covered in this page to its folder name and primary scripts. Skills are organized by API dependency.

**Diagram: Additional Skills — Folders and Key Scripts**

```mermaid
graph TD
  subgraph "FMP API Optional"
    OSA["options-strategy-advisor/"] --> BSPY["scripts/black_scholes.py"]
  end
  subgraph "FMP API Required"
    PTS["pair-trade-screener/"] --> FPY["scripts/find_pairs.py"]
    PTS --> ASPY["scripts/analyze_spread.py"]
    EC["earnings-calendar/"] --> FEMP["scripts/fetch_earnings_fmp.py"]
    FTDD["ftd-detector/"] --> FTDS["scripts/detect_ftd.py"]
    PEAD["pead-screener/"] --> SPEADPY["scripts/screen_pead.py"]
  end
  subgraph "Alpaca MCP Required"
    PM["portfolio-manager/"] --> TAPY["scripts/test_alpaca_connection.py"]
    PM --> AMCPREF["references/alpaca-mcp-setup.md"]
  end
  subgraph "No API Required"
    SA["sector-analyst/"] --> SAREFS["references/"]
    BCA["breadth-chart-analyst/"] --> BCAREFS["references/"]
    TA["technical-analyst/"] --> TAREFS["references/"]
    MNA["market-news-analyst/"] --> MNAREFS["references/"]
    MEA["market-environment-analysis/"] --> MEAUTILS["scripts/market_utils.py"]
    USA["us-stock-analysis/"] --> USAREFS["references/"]
    SCNA["scenario-analyzer/"] --> SCNAREFS["references/"]
    BE["backtest-expert/"] --> BEREFS["references/"]
    SDI["stanley-druckenmiller-investment/"] --> SDIREFS["references/"]
    UA["uptrend-analyzer/"] --> UAREFS["references/"]
  end
```

Sources: [README.md:144-270](), [CLAUDE.md:115-342]()

---

## Options Strategy Advisor

**Folder:** `options-strategy-advisor/`  
**Primary Script:** `scripts/black_scholes.py`  
**API:** FMP (optional, for live stock price data)

### Purpose

An educational options tool that computes theoretical option prices and Greeks using the Black-Scholes model. It does not require real-time options data (which typically costs $99–500/month from brokers); instead it derives theoretical prices from stock price, strike, time-to-expiry, and implied volatility inputs.

### Supported Strategies

The skill covers 17+ options strategies including:

| Category | Examples |
|---|---|
| Single-leg | Long call, long put, covered call |
| Vertical spreads | Bull call spread, bear put spread |
| Multi-leg | Iron condor, straddle, strangle |
| Income | Cash-secured put, covered call |

### Greeks Computed

| Greek | Measures |
|---|---|
| Delta | Price sensitivity to underlying move |
| Gamma | Rate of delta change |
| Theta | Time decay per day |
| Vega | Sensitivity to implied volatility |
| Rho | Sensitivity to interest rate |

### CLI Interface

The `black_scholes.py` script accepts ticker, strike, expiry, and option type:

```bash
# Price a single option and compute Greeks
python3 options-strategy-advisor/scripts/black_scholes.py \
  --ticker AAPL \
  --strike 150 \
  --days-to-expiry 30 \
  --option-type call

# Analyze a covered call strategy with current stock price
python3 options-strategy-advisor/scripts/black_scholes.py \
  --ticker AAPL \
  --strategy covered_call \
  --stock-price 155
```

When FMP API key is available (via `FMP_API_KEY` env var), the script fetches the current stock price automatically. Without it, `--stock-price` must be supplied manually.

### Data Flow

**Diagram: Options Strategy Advisor — Pricing Pipeline (black_scholes.py)**

```mermaid
flowchart LR
  A["User Input\n(ticker, strike, DTE, type)"] --> B["black_scholes.py"]
  C["FMP API\n(optional stock price)"] --> B
  B --> D["Black-Scholes\nPricing Engine"]
  D --> E["Theoretical Price\n(call/put)"]
  D --> F["Greeks\n(Delta,Gamma,Theta,Vega,Rho)"]
  E --> G["P/L Simulation\nby underlying price"]
  F --> G
  G --> H["Strategy Comparison\nReport (Markdown)"]
```

Sources: [README.md:144-151](), [CLAUDE.md:307-321]()

---

## Pair Trade Screener

**Folder:** `pair-trade-screener/`  
**Primary Scripts:** `scripts/find_pairs.py`, `scripts/analyze_spread.py`  
**API:** FMP (required)

### Purpose

A statistical arbitrage tool that identifies pairs of stocks with a long-term cointegrated price relationship. The approach is market-neutral: profit comes from relative price convergence rather than directional market movement.

### Statistical Methods

| Method | Role |
|---|---|
| Pearson correlation | Initial filter for related stocks |
| Augmented Dickey-Fuller (ADF) test | Cointegration significance test |
| OLS regression | Hedge ratio estimation |
| Half-life calculation | Mean-reversion speed estimate |
| Z-score | Entry/exit signal generation |

A pair passes screening when the ADF test rejects the null hypothesis of no cointegration, indicating the spread is stationary and will revert to its mean.

### CLI Interface

```bash
# Screen all pairs within a sector
python3 pair-trade-screener/scripts/find_pairs.py --sector Technology

# Analyze a specific pair
python3 pair-trade-screener/scripts/analyze_spread.py AAPL MSFT

# Custom cointegration parameters
python3 pair-trade-screener/scripts/find_pairs.py \
  --sector Financials \
  --min-correlation 0.7 \
  --lookback-days 365
```

### Pipeline Architecture

**Diagram: Pair Trade Screener — Two-Stage Pipeline**

```mermaid
flowchart TD
  A["Input: sector or ticker list"] --> B["find_pairs.py"]
  B --> C["FMP API\n(historical price data)"]
  C --> D["Correlation matrix\n(min-correlation filter)"]
  D --> E["ADF cointegration test\nper candidate pair"]
  E --> F{{"Cointegrated?"}}
  F -- "Yes" --> G["Compute hedge ratio\n(OLS regression)"]
  G --> H["Compute half-life\n(mean-reversion speed)"]
  H --> I["JSON output\n(ranked pairs)"]
  F -- "No" --> J["Discard pair"]
  I --> K["analyze_spread.py\n(single pair deep-dive)"]
  K --> L["Rolling z-score\n(spread standardized)"]
  L --> M["Entry signal: z < -2\nExit signal: z > 0\nStop: z < -3"]
```

Sources: [README.md:265-271](), [CLAUDE.md:267-280]()

### Output

`find_pairs.py` produces structured JSON output with pair metadata: cointegration p-value, hedge ratio, spread half-life, and current z-score. `analyze_spread.py` produces a detailed time-series report on one pair with entry/exit signal history.

---

## Portfolio Manager

**Folder:** `portfolio-manager/`  
**Script:** `scripts/test_alpaca_connection.py`  
**Reference:** `references/alpaca-mcp-setup.md`  
**API:** Alpaca (required via MCP Server)

### Purpose

Portfolio analysis and rebalancing using live or paper trading account data fetched via the Alpaca MCP Server. The skill does not use FMP or FINVIZ — all holdings data comes from Alpaca's API through Claude Code's MCP tool integration.

### Alpaca MCP Architecture

**Diagram: Portfolio Manager — Alpaca MCP Integration**

```mermaid
flowchart LR
  A["Claude Code\nconversation"] --> B["portfolio-manager\nSKILL.md"]
  B --> C["Alpaca MCP Server\n(configured in Claude Code settings)"]
  C --> D["Alpaca Trading API\n(paper or live account)"]
  D --> E["Holdings data\n(positions, P/L, allocation)"]
  E --> B
  B --> F["Asset allocation\nanalysis"]
  B --> G["Risk metrics\n(beta, volatility, drawdown)"]
  B --> H["HOLD/ADD/TRIM/SELL\nrecommendations"]
  H --> I["Rebalancing plan\n(Markdown report)"]
```

### Environment Setup

Three environment variables are required before using the Portfolio Manager:

```bash
export ALPACA_API_KEY="your_api_key_id"
export ALPACA_SECRET_KEY="your_secret_key"
export ALPACA_PAPER="true"   # or "false" for live trading
```

The Alpaca MCP Server must also be configured in Claude Code settings. Setup details are in `portfolio-manager/references/alpaca-mcp-setup.md`.

### Analysis Dimensions

| Dimension | Output |
|---|---|
| Asset allocation | Current vs target weights by asset class |
| Sector diversification | Concentration heatmap |
| Risk metrics | Portfolio beta, volatility, max drawdown |
| Position evaluation | Per-position HOLD/ADD/TRIM/SELL recommendation |
| Model comparison | Conservative / Moderate / Growth / Aggressive benchmarks |
| Rebalancing plan | Specific buy/sell actions with quantities |

### Connection Testing

`test_alpaca_connection.py` verifies API credentials and MCP connectivity before running full analysis:

```bash
python3 portfolio-manager/scripts/test_alpaca_connection.py
```

Sources: [README.md:152-159](), [CLAUDE.md:337-344]()

---

## PEAD Screener

**Folder:** `pead-screener/`  
**Primary Script:** `scripts/screen_pead.py`  
**API:** FMP (required)

### Purpose

Screens post-earnings gap-up stocks for Post-Earnings Announcement Drift (PEAD) patterns using weekly candle analysis. The skill is designed to operate as a pipeline stage downstream from the Earnings Trade Analyzer (see [Stock Screening Skills](#2)), though it also runs standalone.

### Operating Modes

| Mode | Input | Use Case |
|---|---|---|
| Mode A | FMP earnings calendar | Standalone screening |
| Mode B | `earnings-trade-analyzer` JSON output | Pipeline integration |

### State Machine

Stocks move through stages after a qualifying earnings gap:

```
MONITORING → SIGNAL_READY → BREAKOUT → EXPIRED
```

- **MONITORING**: gap-up identified, watching for pullback red candle
- **SIGNAL_READY**: first red weekly candle detected (defines stop level)
- **BREAKOUT**: price breaks above the red candle's high (entry trigger)
- **EXPIRED**: no signal after 5 weeks; stage exits

### Scoring Components

| Component | Weight |
|---|---|
| Setup Quality | 30% |
| Breakout Strength | 25% |
| Liquidity | 25% |
| Risk/Reward | 20% |

### Liquidity Filters

Applied before scoring:
- ADV20 ≥ $25M
- Average volume ≥ 1M shares
- Price ≥ $10

### CLI Interface

```bash
# Mode A: standalone FMP calendar scan
python3 skills/pead-screener/scripts/screen_pead.py \
  --lookback-days 14 --min-gap 3.0 --max-api-calls 200 \
  --output-dir reports/

# Mode B: consume earnings-trade-analyzer output
python3 skills/pead-screener/scripts/screen_pead.py \
  --candidates-json reports/earnings_trade_*.json \
  --min-grade B --output-dir reports/
```

Sources: [README.md:200-208](), [CLAUDE.md:294-305]()

---

## FTD Detector

**Folder:** `ftd-detector/`  
**API:** FMP (required)

### Purpose

Detects Follow-Through Day (FTD) signals for confirming market bottoms using William O'Neil's methodology. Operates as a complement to the Market Top Detector (see [Market Analysis Skills](#3)): the Market Top Detector is defensive (identifying distribution), while the FTD Detector is offensive (confirming re-entry points after corrections).

### Detection Logic

The skill tracks a state machine across dual indices (S&P 500 + NASDAQ):

| State | Condition |
|---|---|
| Watching | Market in decline |
| Rally Attempt | Index closes up from a low; day 1 of attempt |
| FTD Qualified | Day 4+ of rally attempt: index surges ≥1.7% on higher volume than prior day |
| FTD Failed | Index undercuts rally attempt low |

### Output

Produces a quality score (0–100) with exposure guidance for re-entering the market after corrections. Higher scores indicate stronger FTD signals with broader confirmation.

Sources: [README.md:182-188]()

---

## Earnings Calendar

**Folder:** `earnings-calendar/`  
**Primary Script:** `scripts/fetch_earnings_fmp.py`  
**API:** FMP (required)

### Purpose

Retrieves upcoming earnings announcements for US stocks via FMP API, filtered to mid-cap+ companies (market cap > $2B). Organizes results by date and reporting timing.

### CLI Interface

```bash
# Default: next 7 days, market cap > $2B
python3 earnings-calendar/scripts/fetch_earnings_fmp.py --api-key YOUR_KEY

# Custom date range
python3 earnings-calendar/scripts/fetch_earnings_fmp.py \
  --from 2025-11-01 --to 2025-11-07 \
  --api-key YOUR_KEY
```

### Output Format

Results are rendered as a Markdown table organized by date, with columns for ticker, company name, market cap, reporting time (BMO/AMC/DMH), and EPS estimate.

Sources: [README.md:110-115](), [CLAUDE.md:226-234]()

---

## Uptrend Analyzer

**Folder:** `uptrend-analyzer/`  
**API:** None (uses free GitHub CSV data)

### Purpose

Diagnoses market breadth health using Monty's Uptrend Ratio Dashboard, which tracks approximately 2,800 US stocks across 11 sectors. Related to the Market Breadth Analyzer (see [Market Analysis Skills](#3)), but uses a different underlying dataset (the Uptrend Ratio Dashboard rather than the S&P Breadth Index CSV).

### Scoring

Five-component composite score (0–100):

| Component | Description |
|---|---|
| Market Breadth | Overall uptrend ratio level |
| Sector Participation | Number of sectors above threshold |
| Sector Rotation | Rate of sector participation change |
| Momentum | Short-term breadth trend direction |
| Historical Context | Percentile vs 52-week range |

### Warning Overlays

Two flags tighten exposure guidance when active:

- **Late Cycle**: elevated breadth with deteriorating internals
- **High Selectivity**: few sectors carrying the rally

### Fallback Logic

When `sector_summary.csv` is unavailable, the skill automatically constructs sector-level summaries from the timeseries data.

Sources: [README.md:70-76]()

---

## Chart Analysis Skills (Image-Based)

Three skills operate exclusively on uploaded chart images, with no scripts and no API requirements. Claude performs all analysis by reading the image and applying the frameworks documented in each skill's `references/` directory.

| Skill | Folder | Analysis Type |
|---|---|---|
| Sector Analyst | `sector-analyst/` | Sector/industry rotation charts; market cycle positioning |
| Breadth Chart Analyst | `breadth-chart-analyst/` | S&P 500 Breadth Index; uptrend ratio charts |
| Technical Analyst | `technical-analyst/` | Weekly price charts; stocks, indices, crypto, forex |

**Workflow (all three skills):**
1. User uploads a chart screenshot.
2. Skill loads the relevant reference framework from `references/`.
3. Claude generates scenario-based probability assessments with specific trigger levels.
4. Report saved to `reports/`.

### Reference Frameworks by Skill

| Skill | Key References |
|---|---|
| Sector Analyst | Sector rotation patterns across all market cycle phases |
| Breadth Chart Analyst | Bull market phase identification (Healthy / Narrowing / Distribution) |
| Technical Analyst | Elliott Wave, Dow Theory, Japanese candlesticks, indicator interpretation |

Sources: [README.md:28-47](), [CLAUDE.md:405-418]()

---

## Research and Analysis Skills (Knowledge-Based)

These skills primarily use Claude's language capabilities, WebSearch/WebFetch tools, or user-supplied data. They do not require external API keys.

### Market News Analyst

**Folder:** `market-news-analyst/`

Collects recent market-moving news via WebSearch/WebFetch and ranks events using the formula:

```
Impact Score = (Price Impact × Breadth) × Forward Significance
```

Focus areas: FOMC decisions, central bank policy, mega-cap earnings, geopolitical events, commodity drivers.

Key reference files:
- `references/trusted_news_sources.md` — source credibility tiers
- `references/market_event_patterns.md` — historical reaction patterns
- `references/geopolitical_commodity_correlations.md` — event-commodity relationships

### US Stock Analysis

**Folder:** `us-stock-analysis/`

Comprehensive equity research covering fundamentals, technicals, peer comparisons, and investment memo generation. User supplies financial data; Claude applies the analytical frameworks.

Reference files:
- `references/fundamental-analysis.md`
- `references/technical-analysis.md`
- `references/financial-metrics.md`
- `references/report-template.md`

### Market Environment Analysis

**Folder:** `market-environment-analysis/`

Guides comprehensive global macro briefings across equity indices, FX, commodities, yields, and sentiment.

Includes `scripts/market_utils.py` for report formatting and data visualization, and `references/indicators.md` as an indicator cheat sheet.

### Scenario Analyzer

**Folder:** `scenario-analyzer/`

Analyzes news headlines to build 18-month scenario projections. Uses a dual-agent architecture:
- `scenario-analyst`: primary scenario analysis with 1st/2nd/3rd-order effects
- `strategy-reviewer`: second opinion and critical review

No API key required; uses WebSearch for news gathering.

### Backtest Expert

**Folder:** `backtest-expert/`

Framework for professional-grade strategy validation. Key references:
- `references/methodology.md` — walk-forward testing, slippage modeling, survivorship bias
- `references/failed_tests.md` — documented failure post-mortems

### Stanley Druckenmiller Investment Advisor

**Folder:** `stanley-druckenmiller-investment/`

Encodes Druckenmiller's macro positioning philosophy: liquidity analysis, asymmetric risk/reward assessment, and conviction-based position sizing. Reference pack includes content in both English and Japanese.

Sources: [README.md:48-68](), [README.md:118-134](), [CLAUDE.md:406-430]()

---

## API Requirements Summary

The following table consolidates all skills documented on this page:

| Skill | FMP API | FINVIZ Elite | Alpaca | Notes |
|---|---|---|---|---|
| Options Strategy Advisor | Optional | — | — | FMP for live stock price; Black-Scholes works without |
| Pair Trade Screener | Required | — | — | Free tier sufficient for sector scans |
| Portfolio Manager | — | — | Required | Alpaca MCP Server must be configured |
| PEAD Screener | Required | — | — | Free tier sufficient for 14-day lookback |
| FTD Detector | Required | — | — | Index price data |
| Earnings Calendar | Required | — | — | Free tier sufficient |
| Uptrend Analyzer | — | — | — | Free GitHub CSV data |
| Sector Analyst | — | — | — | Image input only |
| Breadth Chart Analyst | — | — | — | Image input only |
| Technical Analyst | — | — | — | Image input only |
| Market News Analyst | — | — | — | WebSearch/WebFetch |
| US Stock Analysis | — | — | — | User-supplied data |
| Market Environment Analysis | — | — | — | User-supplied data; `market_utils.py` for formatting |
| Scenario Analyzer | — | — | — | WebSearch for news |
| Backtest Expert | — | — | — | User-supplied strategy parameters |
| Stanley Druckenmiller Investment Advisor | — | — | — | Knowledge-only |

Sources: [README.md:415-436](), [CLAUDE.md:121-141]()