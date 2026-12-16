# Finance Last Exam — Public Harbor 1.4 Tasks (`public_tasks`)

This directory bundles **5 open-source scenarios × 2 prompt variants (`short` / `long`) = 10 standalone [Harbor](https://docs.harborframework.com/tasks/overview) (`schema_version = "1.4"`) task folders** spanning four Finance Last Exam verticals: **PE & Fundamental Research**, **Strategy Consulting & CDD**, **Asset Management & Risk**, and **Insurance & Actuarial**.

Every task folder is self-contained and includes its own `task.toml`, `environment/Dockerfile`, offline data room, `instruction.md` (or multi-step `steps/`), atomic rubric with embedded hard red-line gates (`per_judge` protocol), and `tests/` verifier.

## Task Catalog (10 Harbor Folders)

| # | Folder | Vertical | Variant | Lang | Steps | Workspace Files | Rubric & Hard Red-Line Gates | Oracle Ref | Size |
| --- | --- | --- | --- | --- | --- | ---: | --- | :---: | ---: |
| 1 | `canada-commercial-auto-actuarial-short/` | Insurance & Actuarial | `short` | `en` | 1 | 21 | 40 items / 96 checkpoints (182 raw pts); **6 gates**: `G1–G6` | No | 232.5 MB |
| 2 | `canada-commercial-auto-actuarial-long/` | Insurance & Actuarial | `long` | `en` | 1 | 21 | 40 items / 96 checkpoints (182 raw pts); **6 gates**: `G1–G6` | No | 232.5 MB |
| 3 | `cn-redemption-shock-short/` | Asset Management & Risk | `short` *(Brief)* | `en/zh` | 1 | 35 | 21 items; **3 gates**: `R05b`, `R09b`, `R14` | No | 0.3 MB |
| 4 | `cn-redemption-shock-long/` | Asset Management & Risk | `long` *(Detailed)* | `en/zh` | 1 | 35 | 21 items; **3 gates**: `R05b`, `R09b`, `R14` | No | 0.3 MB |
| 5 | `maotai-valuation-short/` | PE & Fundamental Research | `short` | `zh-CN` | 2 (`q1→q2`) | 212 | 77 items (Q1 53 / 127 pts; Q2 24 / 70 pts); **6 gates**: `Q1-01..03`, `Q2-01..03` | No | 267.3 MB |
| 6 | `maotai-valuation-long/` | PE & Fundamental Research | `long` | `zh-CN` | 2 (`q1→q2`) | 212 | 77 items (Q1 53 / 127 pts; Q2 24 / 70 pts); **6 gates**: `Q1-01..03`, `Q2-01..03` | No | 267.3 MB |
| 7 | `samsonite-china-survey-short/` | Strategy Consulting & CDD | `short` | `zh-CN` | 1 | 4 | 76 items (268 pts); **6 gates**: `M1–M6` | Yes | 0.3 MB |
| 8 | `samsonite-china-survey-long/` | Strategy Consulting & CDD | `long` | `zh-CN` | 1 | 4 | 76 items (268 pts); **6 gates**: `M1–M6` | Yes | 0.3 MB |
| 9 | `us-megacap-earnings-short/` | Asset Management & Risk | `short` *(Brief)* | `en/zh` | 1 | 72 | 43 items; **3 gates**: `G03`, `S01a`, `S16` | No | 35.1 MB |
| 10 | `us-megacap-earnings-long/` | Asset Management & Risk | `long` *(Detailed)* | `en/zh` | 1 | 72 | 43 items; **3 gates**: `G03`, `S01a`, `S16` | No | 35.1 MB |

Total uncompressed size: **~1.07 GB** (see [`dataset_manifest.json`](./dataset_manifest.json) for machine-readable metadata).

### Source Folder Mapping

- `canada-commercial-auto-actuarial-{short,long}` ← `Actuarial_canada_commercial_auto_{short,long}`
- `cn-redemption-shock-{short,long}` ← `cn-redemption-shock-{brief,detailed}`
- `us-megacap-earnings-{short,long}` ← `us-megacap-earnings-{brief,detailed}`
- `maotai-valuation-{short,long}` ← `maotai-valuation-{short,long}`
- `samsonite-china-survey-{short,long}` ← `samsonite-china-survey-{short,long}` (`v1.0`)

## Repository Layout

```text
public_tasks/
├── README.md
├── dataset_manifest.json
├── canada-commercial-auto-actuarial-short/
├── canada-commercial-auto-actuarial-long/
├── cn-redemption-shock-short/
├── cn-redemption-shock-long/
├── maotai-valuation-short/
├── maotai-valuation-long/
├── samsonite-china-survey-short/
├── samsonite-china-survey-long/
├── us-megacap-earnings-short/
└── us-megacap-earnings-long/
```

## Quickstart (`harbor >= 0.25.0`)

```bash
# Static schema & lint check
harbor lint ./public_tasks/<task-folder>

# Single-step tasks (e.g. cn-redemption-shock, us-megacap-earnings, canada-commercial-auto-actuarial)
harbor run --path ./public_tasks/cn-redemption-shock-short --agent claude-code --model <model-id>

# Consulting task with built-in oracle reference & offline deterministic pre-audit
harbor run --path ./public_tasks/samsonite-china-survey-short --env docker --agent nop --yes
harbor run --path ./public_tasks/samsonite-china-survey-short --env docker --agent oracle --yes

# Multi-step task (maotai-valuation): requires --resume-trajectory for q1 -> q2 session continuity
harbor run \
  --path ./public_tasks/maotai-valuation-short \
  --agent claude-code \
  --model <model-id> \
  --resume-trajectory \
  --ve JUDGE_MODEL=<judge-model-id> \
  --ve ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY"
```

### Per-Vertical Verifier Interfaces

- **`canada-commercial-auto-actuarial-*`**: Separate verifier (`tests/test.sh` → `judge_driver.py`) runs deterministic gate/triangle checks (`G1–G6` + 4 scripted checkpoints) followed by a 4-part agentic judge (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, `JUDGE_MODEL`, `JUDGE_REASONING_EFFORT`, or custom `JUDGE_COMMAND`). Requires **16 GiB RAM** in `[environment]`.
- **`cn-redemption-shock-*` & `us-megacap-earnings-*`**: Separate offline verifier image (`tests/Dockerfile`, `tests/verify.py`) performs structural deliverable validation and aggregates an external judge verdict passed via `RUBRIC_JUDGE_RESULT` (includes `tests/recalc_xlsx.py` for headless LibreOffice recalculation).
- **`maotai-valuation-*`**: Two sequential steps (`steps/q1`, `steps/q2`) scored independently (`0–100` each) via `tests/grading_runtime/verifier_main.py` (`JUDGE_AGENT`, `JUDGE_MODEL`, `JUDGE_CMD`, `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`). Read per-step outputs under `steps/q1/verifier/` and `steps/q2/verifier/`.
- **`samsonite-china-survey-*`**: Separate verifier (`tests/grading_runtime/verifier_main.py`) runs offline LibreOffice formula recalc, PDF/PNG rendering, Python + Node.js regex audit (`L4`), and supports pre-computed single/multi-judge verdicts (`RUBRIC_JUDGE_RESULT` / `JUDGE_VERDICT_FILE`), live `JUDGE_CMD`, and strict `REQUIRE_JUDGE=1`. Primary `reward` uses `per_judge` hard-gate averaging (`M1–M6`).

## Network & Runtime Notes

- **Three-phase network isolation (requires `harbor >= 0.25.0`)**: All 10 tasks use a uniform strict offline answering policy:
  - **`[environment] network_mode = "public"`**: Allows Harbor to install agent CLIs (e.g., `claude-code`, `codex`) during container setup before answering begins.
  - **`[agent] network_mode = "no-network"`**: Blocks general internet access and automatically disables built-in `WebSearch` / `WebFetch` during `agent.run()`. On `harbor >= 0.25.0`, Harbor automatically allowlists **only** the active installed agent's inferred LLM API endpoint (`inference_base_url`) without hardcoding vendor domains; for custom gateways or proxies, pass `--allow-agent-host <your-api-host>`.
  - **`[verifier]` (`environment_mode = "separate"`)**:
    - Offline verifiers (`cn-redemption-shock-*`, `us-megacap-earnings-*`, `samsonite-china-survey-*`) enforce `network_mode = "no-network"` (for live `JUDGE_CMD` calling an external API on `samsonite`, allow the judge host at runtime).
    - Online agentic-judge verifiers (`canada-commercial-auto-actuarial-*`, `maotai-valuation-*`) inherit `public` so the in-container judge can reach its LLM API.
  - *Container runtime note*: Dynamic `public → no-network` switching requires Linux Docker (with iptables/`docker0`) or macOS **OrbStack** (Docker Desktop on macOS does not support iptables/nftables egress filtering).
- **Large files (GitHub / Hugging Face)**: `canada-commercial-auto-actuarial-{short,long}` each contain `claim_data.csv` (**81.1 MB**) and `claim_data_extract.csv` (**79.6 MB**). All files are below GitHub's 100 MB hard limit, but exceed GitHub's 50 MB warning threshold — track `*.csv` with **Git LFS** (or host on Hugging Face with Xet/LFS) before pushing.
- **Scoring & Hard Red-Line Gates**: Under the benchmark's `per_judge` protocol, each independent judge computes the task's binary weighted score and zeroes its own gated score (`0.0`) if any embedded hard gate fails; multi-judge final score is the arithmetic mean of per-judge gated scores (alongside ungated raw scores for comparison).
