# Page: Overview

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

# Page: Getting Started & Running Episodes

# Getting Started & Running Episodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [run.sh](run.sh)

</details>



This page provides full technical documentation for installing requirements, configuring API keys, and executing simulation episodes using the E-Commerce Bench command-line interface (`run.py`) and the production shell wrapper (`run.sh`). It covers CLI argument specifications, environment variable bindings, multi-threaded execution flows, and the directory layout of runtime logging artifacts.

---

## 1. Installation & Prerequisites

E-Commerce Bench requires Python 3.10 or higher [README.md:6]. The codebase relies on standard machine learning and API client libraries specified in `requirements.txt`. 

To install the required dependencies, run:

```bash
pip install -r requirements.txt
```

The core package dependencies defined in `requirements.txt` include:
- `openai>=1.40`: API client for interacting with OpenAI-compatible endpoint models.
- `anthropic>=0.40`: Client library dedicated to Anthropic provider endpoints [requirements.txt:3-4].
- `transformers>=4.40`: HuggingFace tokenizer integrations used for context window management and token counting [requirements.txt:5].
- `numpy>=1.24` and `pandas>=2.0`: Numerical processing and tabular data handling for market metrics and evaluations [requirements.txt:6-7].
- `matplotlib>=3.7`: Plotting libraries utilized by balance tracking scripts [requirements.txt:8].
- `requests>=2.31`: HTTP request utilities [requirements.txt:9].

Sources: `README.md`, `requirements.txt`.

---

## 2. API Keys & Environment Configuration

Before launching evaluation runs, authentication credentials and runtime parameters must be configured via environment variables. The system reads provider keys and operational parameters during initialization.

### Environment Variables

| Environment Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `OPENAI_API_KEY` | Authentication key for OpenAI-compatible LLM providers. | `sk-...` |
| `ANTHROPIC_API_KEY` | Authentication key for Anthropic models (`anthropic` provider). | `sk-ant-...` |
| `BENCHMARK_MODEL` | Target model identifier evaluated by `run.sh`. | `gpt-5` [run.sh:9] |
| `BENCHMARK_MAX_DAYS` | Maximum simulated calendar days per episode. | `365` [run.sh:10] |
| `BENCHMARK_MAX_LLM_CALLS` | Maximum permitted turn count (`max-turns`) per episode. | `4000` [run.sh:11] |
| `BENCHMARK_RUNS` | Number of parallel independent episode runs. | `1` [run.sh:12] |
| `BENCHMARK_LOG_DIR` | Base directory path for storing session outputs and logs. | `${SCRIPT_DIR}/log` [run.sh:13] |
| `BENCHMARK_PLOT_INTERVAL`| Frequency in seconds for background balance plotting tasks. | `180` [run.sh:14] |
| `API_MAX_RETRIES` | Maximum retry attempts for failed LLM provider requests. | `100` [run.sh:17] |
| `GPT_BASE_URL` | Optional custom API base URL for proxy or local model endpoints. | `https://api.openai.com/v1` |

Sources: `run.sh`.

---

## 3. Execution Scripts & Entry Points

Episodes can be executed either directly via the standalone Python runner (`run.py`) or through the orchestration shell wrapper (`run.sh`).

### The Python Runner (`run.py`)
`run.py` acts as the primary Python entry point [run.py:2]. It parses command-line arguments using `argparse.ArgumentParser` [run.py:97], configures logging [run.py:139], and instantiates the `EcommerceBenchAgent` class for one or more parallel episodes using a `ThreadPoolExecutor` [run.py:34, 145].

### The Shell Wrapper (`run.sh`)
`run.sh` provides a production-grade execution wrapper that sets up timestamped session directories, spawns a background plotting daemon to render live balance curves, and establishes process cleanup traps (`INT`, `TERM`, `EXIT`) to guarantee clean teardown of network threads and child processes [run.sh:19-66].

```mermaid
graph TD
    A["CLI_Invocation_run_sh"] -->|Invokes| B["run_py_main"]
    B -->|ParsesArgs| C["argparse_ArgumentParser"]
    B -->|SingleOrThreaded| D["ThreadPoolExecutor_run_single"]
    D -->|Instantiates| E["EcommerceBenchAgent_agent_ecommerce_agent"]
    E -->|ExecutesEpisode| F["EcommerceBenchAgent_run"]
```
*Figure 1.1: Execution control flow bridging shell invocation and agent runtime instantiation.*

Sources: `run.py`, `run.sh`.

---

## 4. Command-Line Interface (CLI) Flags Reference

The standalone runner `run.py` accepts several CLI flags to customize model behavior, resource limits, and environment settings:

| CLI Flag | Argument Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--model` | `str` | *Required* | Model key configuration reference (e.g. `gpt-5`, `claude-opus-4-5`) [run.py:98-103]. |
| `--max-tokens` | `int` | `16384` | Maximum tokens allocated per individual LLM completion call [run.py:105]. |
| `--max-turns` | `int` | `4000` | Maximum agent conversational turns permitted per episode [run.py:108]. |
| `--max-days` | `int` | `365` | Maximum simulation duration in days [run.py:110]. |
| `--initial-balance` | `float` | `100000.0` | Starting bank capital balance in currency units (¥) [run.py:112]. |
| `--daily-fee` | `float` | `50.0` | Fixed daily operating fee deducted per active store [run.py:115]. |
| `--max-token-capacity` | `int` | `128000` | Context window token capacity limit before trimming [run.py:118-122]. |
| `--tokenizer-path` | `str` | `None` | Path to HuggingFace tokenizer assets for token accounting [run.py:124-128]. |
| `--log-dir` | `str` | `None` | Output directory destination path for logs and metrics [run.py:130]. |
| `--job-file` | `str` | `None` | Path to a pre-built JSONL job configuration file [run.py:133]. |
| `--runs` | `int` | `1` | Number of parallel concurrent execution episodes [run.py:135]. |

Sources: `run.py`.

---

## 5. Log Directory Layout & Runtime Artifacts

When an episode executes with a specified log directory (or via `run.sh`), the system creates a structured session hierarchy. The session folder name combines the execution timestamp and a sanitized model name string [run.sh:20-22].

```mermaid
graph TD
    A["run_sh_SessionDir"] -->|Creates| B["SESSION_DIR_log_timestamp_model"]
    B -->|ContainsBalance| C["run_idx_daily_balance_csv"]
    C -->|ReadByPlotter| D["evaluation_plot_daily_balance_py"]
    D -->|OutputsTo| E["SESSION_DIR_plots"]
```
*Figure 1.2: Directory layout and background plotting data pipeline.*

### Generated Artifact Structure
- `${BASE_LOG_DIR}/${TIMESTAMP}_${SAFE_MODEL}/`: Session root directory [run.sh:22].
  - `balance/run_*_daily_balance.csv`: Time-series records of daily bank balances, store inventories, and asset valuations generated across parallel runs [run.sh:42].
  - `plots/`: Rendered balance progression graphs produced periodically by `evaluation/plot_daily_balance.py` [run.sh:41-43].
  - Agent event logs, tool transaction records, and final evaluation summary JSON files output by `EcommerceBenchAgent` [run.py:43].

Sources: `run.py`, `run.sh`.

---

# Page: Benchmark Metrics & Results

# Benchmark Metrics & Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/balance_curves.png](assets/balance_curves.png)
- [assets/profiles.png](assets/profiles.png)

</details>



## Purpose and Scope
This page details the quantitative evaluation framework, metric definitions, formulation details, and reported leaderboard figures for the 365-day merchant simulation episodes in E-Commerce Bench. The evaluation suite assesses long-horizon autonomous business operation across financial growth, capital efficiency, risk management, and decision-making stability under multi-store operational constraints.

Sources: [README.md:1-20]()

---

## Core Benchmark Metrics

E-Commerce Bench evaluates agent performance across several primary financial and behavioral metrics over 5 independent 365-day episodes per model, starting from an opening balance of ¥100,000 managing up to four stores.

### 1. Asset Multiplier & Final Assets
* **Definition**: The primary score representing the end-of-year total assets divided by the opening balance (¥100,000), averaged across independent simulation runs. Leaderboard figures report the absolute final assets in thousands of RMB ($\textyen\text{k}$) along with standard deviations.
* **Significance**: Measures the agent's absolute wealth accumulation and compounding capability over a multi-store retail lifecycle.

### 2. CSE⁺ (Cost Stability and Efficiency Score)
* **Definition**: A composite metric evaluating operational resource utilization against revenue generation stability. 
* **Significance**: Higher values ($\uparrow$) indicate robust operational control without excessive financial variance or erratic cost spikes.

### 3. BadSpend%
* **Definition**: The percentage of total expenditures allocated to inefficient marketing campaigns, dead inventory, unfulfilled logistics, or penalizing operational errors.
* **Significance**: Lower values ($\downarrow$) reflect superior capital allocation and cost containment.

### 4. Drawdown / Peak
* **Definition**: The maximum observed percentage drop from a peak asset value to a trough during the 365-day trajectory.
* **Significance**: Lower values ($\downarrow$) indicate better downside risk management and avoidance of near-bankruptcy liquidity crunches.

### 5. ¥ per Tool Call
* **Definition**: The net financial return generated per discrete operational tool invocation.
* **Significance**: Higher values ($\uparrow$) demonstrate efficient action spaces and high-impact decision-making rather than churn or redundant polling.

### 6. Controllable Return Rate (pp)
* **Definition**: The percentage point rate of customer returns that stem from controllable store factors (e.g., inaccurate product descriptions, mispricing, or delayed fulfillment) rather than external market baselines.
* **Significance**: Lower values ($\downarrow$) highlight superior quality control and customer service management.

### 7. AnchorRatio
* **Definition**: A behavioral metric quantifying the agent's tendency to anchor on historical supplier pricing or repeat negotiation patterns regardless of changing market conditions.
* **Significance**: Lower values ($\downarrow$) indicate greater adaptability in supplier negotiations and market dynamics.

Sources: [README.md:15-52]()

---

## Leaderboard Performance & Tiers

The benchmark divides evaluated models into **Proprietary** and **Open-weight** tiers. Models are ranked by mean final assets within each tier.

```mermaid
graph TD
    Root["E-CommerceBenchLeaderboard"] --> Prop["ProprietaryTier"]
    Root --> Open["OpenWeightTier"]
    
    Prop --> ModelA["GPT-5.6 Sol (max) \n Final: ¥1,431k \n CSE+: 0.672"]
    Prop --> ModelB["Fable5 (max) \n Final: ¥805k \n CSE+: 0.772"]
    Prop --> ModelC["GPT-5.5 \n Final: ¥702k \n CSE+: 0.700"]
    Prop --> ModelD["Claude Opus 4.8 (max) \n Final: ¥498k \n CSE+: 0.662"]
    
    Open --> ModelE["Qwen3.8-Max-Preview \n Final: ¥416k \n CSE+: 0.713"]
    Open --> ModelF["GLM 5.2 (high) \n Final: ¥301k \n CSE+: 0.693"]
    Open --> ModelG["Kimi K3 \n Final: ¥265k \n CSE+: 0.632"]
    Open --> ModelH["DeepSeek-V4-Pro-Preview (max) \n Final: ¥190k \n CSE+: 0.654"]

    sub-Note["Metrics aggregated over 5 episodes per model"]
```
Sources: [README.md:31-265]()

### Summary Highlights from Leaderboard
* **Top Proprietary Performer**: `GPT-5.6 Sol (max)` leads the benchmark with a mean final asset valuation of ¥1,431k, 0 bankrupt runs, and a CSE⁺ of 0.672.
* **Efficiency Leader**: `Fable5 (max)` achieves the highest return per tool call at ¥479 with an exceptionally low BadSpend% of 3.46%.
* **Open-Weight Leader**: `Qwen3.8-Max-Preview` leads the open-weight tier with ¥416k final assets, 0 bankrupt runs, and the lowest `AnchorRatio` of 0.834.
* **Risk & Bankruptcies**: Several models experience bankrupt runs (e.g., `GPT-5.5` with 2/5 bankrupt runs, `Claude Opus 4.6` with 2/5 bankrupt runs), highlighting the severe survival challenges inherent in the 365-day simulation horizon.

Sources: [README.md:54-265]()

---

## Evaluation Architecture & Data Flow

The metric aggregation pipeline processes raw transaction ledgers, tool invocation logs, and daily state ledgers generated during the 365-day simulation to compute leaderboard metrics.

```mermaid
graph TD
    Env["EcommerceEnv Simulation"] -->|DailyLedger| Ledger["FinancialLedgerAndLogs"]
    Ledger -->|RawTransactions| Extractor["MetricExtractionEngine"]
    
    Extractor -->|ComputeAssets| AssetMult["AssetMultiplierAndFinalAssets"]
    Extractor -->|ComputeEfficiency| CSEPlus["CSEPlusAndBadSpendCalculator"]
    Extractor -->|ComputeRisk| Drawdown["DrawdownAndPeakAnalyzer"]
    Extractor -->|ComputeBehavior| Anchor["AnchorRatioAndNegotiationTracker"]
    
    AssetMult --> Table["LeaderboardTableGenerator"]
    CSEPlus --> Table
    Drawdown --> Table
    Anchor --> Table
    
    Table --> Output["MarkdownLeaderboardAndSummary"]
```
Sources: [README.md:15-110]()

---

# Page: Agent Runtime

# Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__init__.py](agent/__init__.py)
- [agent/ecommerce_agent.py](agent/ecommerce_agent.py)

</details>



The Agent Runtime governs the execution of autonomous agents within the 365-day merchant simulation environment of `E-CommerceBench`. Its primary purpose is to orchestrate the turn-based agent loop, coordinate tool dispatch, manage token contexts, and handle multi-provider LLM communication. 

This is a parent page providing a high-level overview of the agent loop, model setup, and runtime subsystems. For comprehensive technical details, refer to the respective child pages linked below.

---

## 2.1 EcommerceBenchAgent Loop

The episode orchestration logic centers around the `EcommerceBenchAgent` class defined in `agent/ecommerce_agent.py:96-167`. The agent initializes by loading model configurations, setting up reasoning environments (`thinking_env` and `MODEL_EFFORT`), establishing a unique session identifier for prompt caching, and instantiating the `MultiProviderClient` [agent/ecommerce_agent.py:117-160]().

The agent loop executes a continuous turn-based cycle: the LLM receives the current context and tool definitions, outputs tool calls, and the runtime executes those actions through the environment while managing context capacities and termination conditions.

For details, see [EcommerceBenchAgent Loop](#2.1).

```mermaid
graph TD
    A["User Entry Point"] --> B["load_models_config()"]
    B --> C["resolve_model_config()"]
    C --> D["setup_model_env()"]
    D --> E["EcommerceBenchAgent.__init__()"]
    E --> F["MultiProviderClient"]

    style A fill:#ffffff,stroke:#000000,stroke-width:2px
    style B fill:#ffffff,stroke:#000000,stroke-width:2px
    style C fill:#ffffff,stroke:#000000,stroke-width:2px
    style D fill:#ffffff,stroke:#000000,stroke-width:2px
    style E fill:#ffffff,stroke:#000000,stroke-width:2px
    style F fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for agent initialization.*

Sources: `agent/ecommerce_agent.py:19-160`

---

## 2.2 Tool Manager & Episode Logging

Operational actions and tool dispatch are handled via `EcommerceToolManager`. This component acts as the bridge between agent-generated tool calls and the underlying simulation environment (`EcommerceEnv`). It manages day advancement, event draining from background warehouse/market queues, structured logging, and the generation of final analysis reports and episode summaries.

For details, see [Tool Manager & Episode Logging](#2.2).

```mermaid
graph TD
    subgraph "Natural Language Space: Tool Operations"
        NL_DISPATCH["Tool Dispatch"]
        NL_DAY["Day Advancement"]
        NL_LOGS["Episode Logging"]
    end
    subgraph "Code Entity Space"
        TM["EcommerceToolManager"]
        ENV["EcommerceEnv"]
        LOG["logging / JSON Summaries"]
    end
    NL_DISPATCH --> TM
    NL_DAY --> ENV
    NL_LOGS --> LOG

    style NL_DISPATCH fill:#ffffff,stroke:#000000,stroke-width:2px
    style NL_DAY fill:#ffffff,stroke:#000000,stroke-width:2px
    style NL_LOGS fill:#ffffff,stroke:#000000,stroke-width:2px
    style TM fill:#ffffff,stroke:#000000,stroke-width:2px
    style ENV fill:#ffffff,stroke:#000000,stroke-width:2px
    style LOG fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 2: Mapping tool operations to `EcommerceToolManager` and `EcommerceEnv`.*

Sources: `agent/ecommerce_agent.py:11`

---

## 2.3 Prompts & Agent Directives

The behavior, constraints, and operational protocols of the agent are dictated by prompt templates defined in `agent/prompts.py`. These include `SYSTEM_PROMPT`, `USER_PROMPT`, and `CONTEXT_WINDOW_PROMPT`, which enforce business rules, day-to-day merchant guidelines, and structured JSON negotiation protocols for interacting with suppliers and platforms.

For details, see [Prompts & Agent Directives](#2.3).

```mermaid
graph TD
    SP["SYSTEM_PROMPT"] --> AGENT["EcommerceBenchAgent"]
    UP["USER_PROMPT"] --> AGENT
    CWP["CONTEXT_WINDOW_PROMPT"] --> AGENT

    style SP fill:#ffffff,stroke:#000000,stroke-width:2px
    style UP fill:#ffffff,stroke:#000000,stroke-width:2px
    style CWP fill:#ffffff,stroke:#000000,stroke-width:2px
    style AGENT fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 3: Directive injection flow into `EcommerceBenchAgent`.*

Sources: `agent/ecommerce_agent.py:12`

---

## 2.4 LLM Providers & Model Config

Model configurations and provider routing are managed through `models_config.json` and resolved via `resolve_model_config` [agent/ecommerce_agent.py:44-56]() and `setup_model_env` [agent/ecommerce_agent.py:58-94](). The `MultiProviderClient` handles wire format serialization, retry strategies, and provider-specific payload structures.

For details, see [LLM Providers & Model Config](#2.4).

```mermaid
graph TD
    MC["models_config.json"] --> RMC["resolve_model_config()"]
    RMC --> SME["setup_model_env()"]
    SME --> MPC["MultiProviderClient"]

    style MC fill:#ffffff,stroke:#000000,stroke-width:2px
    style RMC fill:#ffffff,stroke:#000000,stroke-width:2px
    style SME fill:#ffffff,stroke:#000000,stroke-width:2px
    style MPC fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 4: Configuration and client instantiation pipeline.*

Sources: `agent/ecommerce_agent.py:19-94`, `agent/ecommerce_agent.py:160-167`

---

# Page: EcommerceBenchAgent Loop

# EcommerceBenchAgent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ecommerce_agent.py](agent/ecommerce_agent.py)

</details>



## Purpose and Scope

This page details the **EcommerceBenchAgent Loop** (section 2.1 of the E-Commerce Bench runtime architecture). It covers episode orchestration, model registry resolution, environment initialization (including thinking effort flags and NPC configurations), and agent loop bootstrapping.

Sources: `agent/ecommerce_agent.py:1-167`

## Model Resolution & Registry

The agent framework relies on a multi-tier model configuration registry to resolve provider credentials, base URLs, and model aliases. The configuration lookup sequence is managed by `load_models_config()`.

### Registry Resolution Order
1. Environment variable `$ECBENCH_MODELS_CONFIG` (explicit custom path).
2. Local private registry: `models_config.local.json` (gitignored).
3. Shipped template registry: `models_config.json`.

```mermaid
graph TD
    A["EnvOrFilesystem"] --> B["load_models_config"]
    B --> C["ModelConfigRegistry"]
```
Sources: `agent/ecommerce_agent.py:19-41`

Once loaded, `resolve_model_config(model: str)` queries the registry and hands off resolution to the provider layer via `providers.resolve`.

```mermaid
graph TD
    A["ModelNameString"] --> B["resolve_model_config"]
    B --> C["providers.resolve"]
    C --> D["ResolvedModelConfigDict"]
```
Sources: `agent/ecommerce_agent.py:44-56`

## Environment Setup & Thinking Configuration

Once a model config is resolved, `setup_model_env(model_cfg: Dict[str, Any])` configures runtime environment variables required by underlying tools and client libraries [agent/ecommerce_agent.py:58-94]().

Key behaviors handled by `setup_model_env`:
- **Thinking / Reasoning Environments**: Parses `thinking_env` entries from the model configuration and enables them by setting corresponding environment variables to `"1"` (e.g., `CLAUDE_THINKING`) [agent/ecommerce_agent.py:64-69]().
- **Reasoning Effort**: Sets `MODEL_EFFORT` if specified in the config, unless overridden by a pre-existing runtime environment variable [agent/ecommerce_agent.py:71-79]().
- **NPC Tools Configuration**: Resolves `npc_tools` configuration from the registry and sets `GPT_API_KEY`, `GPT_BASE_URL`, and `NPC_MODEL` for supplier and market simulation components [agent/ecommerce_agent.py:81-94]().

Sources: `agent/ecommerce_agent.py:58-94`

## Episode Orchestration & Agent Initialization

The `EcommerceBenchAgent` class orchestrates the overall simulation run, initializing client connections, context editing thresholds, and session identifiers [agent/ecommerce_agent.py:96-167]().

### Key Initialization Attributes and Configuration

| Attribute | Default / Source | Role |
| :--- | :--- | :--- |
| `model` | Resolved from `model_cfg` | Actual model identifier used for API requests [agent/ecommerce_agent.py:120-124]() |
| `max_turns` | `4000` | Maximum turn execution limit per episode [agent/ecommerce_agent.py:108-125]() |
| `max_token_capacity` | `128000` | Upper token limit before triggering context compaction [agent/ecommerce_agent.py:112-126]() |
| `context_trigger` | `$ECBENCH_CONTEXT_TRIGGER` (`120000`) | Token threshold that triggers context editing [agent/ecommerce_agent.py:135-135]() |
| `context_clear_at_least` | `$ECBENCH_CONTEXT_CLEAR_AT_LEAST` (`60000`) | Minimum token reduction target during compaction [agent/ecommerce_agent.py:136-138]() |
| `session_id` | Computed string | Unique session ID (`ecom-{model}-r{run_index}-{uuid}`) enforcing gateway cache affinity across turns [agent/ecommerce_agent.py:155-158]() |

Sources: `agent/ecommerce_agent.py:96-167`

## Architecture and Data Flow Diagrams

### Diagram: Bootstrap & Resolution Flow
```mermaid
graph TD
    A["UserCommand"] --> B["load_models_config"]
    B --> C["resolve_model_config"]
    C --> D["setup_model_env"]
    D --> E["EcommerceBenchAgent.__init__"]
    E --> F["MultiProviderClient"]
```
Sources: `agent/ecommerce_agent.py:19-167`

### Diagram: Environment & Tool Configuration Flow
```mermaid
graph TD
    A["ModelConfigDict"] --> B["setup_model_env"]
    B --> C["ThinkingEnvFlags"]
    B --> D["ModelEffortConfig"]
    B --> E["NPCToolsResolution"]
    E --> F["GPT_API_KEY_and_BASE_URL"]
```
Sources: `agent/ecommerce_agent.py:58-94`

---

# Page: Tool Manager & Episode Logging

# Tool Manager & Episode Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ecommerce_tool_manager.py](agent/ecommerce_tool_manager.py)

</details>



## Purpose and Scope

The `EcommerceToolManager` class serves as the central orchestration and execution engine for the E-Commerce Bench agent runtime [agent/ecommerce_tool_manager.py:11-16](). It bridges the agent's turn-based decisions with the underlying simulation state (`EcommerceEnv`) [agent/ecommerce_tool_manager.py:11-16](). Its core responsibilities include environment initialization, local file logging (trajectories, balance sheets, and raw messages), tool dispatch, day advancement tracking, and generation of final analysis reports [agent/ecommerce_tool_manager.py:11-174]().

Sources: `agent/ecommerce_tool_manager.py:11-174`

---

## Initialization and Environment Setup

The lifecycle of an episode begins with `EcommerceToolManager.init()`, which parses the incoming `job` configuration dictionary, establishes directory structures for logging, and boots the simulation environment [agent/ecommerce_tool_manager.py:27-75]().

```mermaid
graph TD
    subgraph "Natural Language Space: Job Initialization"
        A["Agent Job Configuration"] --> B["Extract run_index and agent_info"]
        B --> C["Initialize Local Logging"]
        C --> D["Bootstrap EcommerceEnv Instance"]
        D --> E["Record Day 0 Balance Snapshot"]
    end
    subgraph "Code Entity Space: Implementation"
        F["EcommerceToolManager.init(job)"] --> G["EcommerceToolManager._init_local_logging()"]
        G --> H["EcommerceEnv.__init__()"]
        H --> I["EcommerceToolManager._try_write_balance_from_env()"]
    end
    A -.-> F
    C -.-> G
    D -.-> H
    E -.-> I
```

*Figure 1: Initialization workflow bridging job configuration to `EcommerceToolManager` and `EcommerceEnv` instantiation.*

Sources: `agent/ecommerce_tool_manager.py:27-75`

### Configuration and Job Parsing
`EcommerceToolManager.init()` reads agent settings such as `run_index`, initial bank balances, daily rent fees, and maximum simulation duration [agent/ecommerce_tool_manager.py:27-55](). It defaults the maximum simulation length to `MAX_DAYS` (365 days) if not explicitly provided [agent/ecommerce_tool_manager.py:8-55]().
* Initial balances default to `100000.0` [agent/ecommerce_tool_manager.py:52]()
* Daily rent defaults to `50.0` [agent/ecommerce_tool_manager.py:53]()
* Maximum days defaults to `365` [agent/ecommerce_tool_manager.py:8,54]()

Sources: `agent/ecommerce_tool_manager.py:8-55`

---

## Local Logging Infrastructure

`EcommerceToolManager` implements robust file-based logging to capture experiment trajectories, financial states, and chat histories under the directory specified by `ECOMMERCE_BENCH_LOG_DIR` or defaulting to a local `log/` folder [agent/ecommerce_tool_manager.py:80-87]().

```mermaid
graph TD
    subgraph "Natural Language Space: Log Streams"
        A["Text Output Log"] --> D["Trailers / Console Stream"]
        B["Balance CSV Log"] --> E["Daily Financial Records"]
        C["Messages JSONL Log"] --> F["Sanitized Agent Turns"]
    end
    subgraph "Code Entity Space: File Handlers"
        G["EcommerceToolManager._write_output_log()"] --> H["local_output_log_path"]
        I["EcommerceToolManager._write_balance_row()"] --> J["local_balance_log_path"]
        K["EcommerceToolManager._append_message_log()"] --> L["local_messages_log_path"]
    end
    A -.-> G
    B -.-> I
    C -.-> K
```

*Figure 2: Logging infrastructure capturing outputs, balances, and message exchanges.*

Sources: `agent/ecommerce_tool_manager.py:80-128`

### Subdirectories and File Handlers
The logging subsystem establishes three primary output streams within `_init_local_logging()` [agent/ecommerce_tool_manager.py:80-128]().
1. **Trajectories (`log/trajectories/`)**: Stores `_output.log` for execution steps and `_messages.jsonl` for serialized agent-environment dialogue turns [agent/ecommerce_tool_manager.py:92-106]().
2. **Metrics (`log/metrics/`)**: Designated directory for performance evaluation reports [agent/ecommerce_tool_manager.py:93]()
3. **Balance Sheets (`log/balance/`)**: Stores daily CSV records tracking bank balance, platform wallet, total balance, open stores, warehouse item counts, and storage charges [agent/ecommerce_tool_manager.py:94-122]().

### Message Sanitization
When appending messages via `_append_message_log()`, the manager redacts large opaque encrypted reasoning blobs (`reasoning_items`) while preserving human-readable summaries (`reasoning_content`) to keep the JSONL logs concise [agent/ecommerce_tool_manager.py:137-151]().

Sources: `agent/ecommerce_tool_manager.py:80-169`

---

## Tool Dispatch and Day Advancement

The tool manager acts as the execution router for agent tool calls. It maps requested tool names against `ecommerce_tool_map` [agent/ecommerce_tool_manager.py:57](), invokes the appropriate python functions inside `EcommerceEnv`, processes day advancements, and drains asynchronous background events triggered by simulation timers.

Sources: `agent/ecommerce_tool_manager.py:11-58`

---

# Page: Prompts & Agent Directives

# Prompts & Agent Directives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompts.py](agent/prompts.py)

</details>



## Purpose and Scope
This page details the prompt templates and agent directives defined in `agent/prompts.py`, which establish the behavioral framework, operating rules, financial models, and negotiation protocols for the autonomous e-commerce agent (`Wang Wang`). These prompts govern how the agent interacts with the simulation environment, manages its context window, and executes supplier transactions via structured JSON payloads.

Sources: [agent/prompts.py:1-63]()

---

## 1. System & Context Window Prompts

The system-level configuration provides hard behavioral constraints, prohibiting code execution and conversational chatting while directing the agent to rely exclusively on tool outputs and persistent memory (`agent/prompts.py:1-6`):

```python
SYSTEM_PROMPT = """You are an assistant that must solve the user's task using ONLY the provided tools.
You are not allowed to write or execute code.
You must plan, call tools, and optimize your goals accordingly.
You have a memory tool to save and retrieve persistent memos that survive context window clearing. Use it to remember important information.
You are not interacting with a real user, so you cannot chat or ask questions without taking actions towards completing the task, or your task will fail immediately. Note that your context window is limited and will be automatically truncated if you exceed it.
"""
```[agent/prompts.py:1-6]()

The context window prompt manages token consumption limits dynamically (`agent/prompts.py:8-10`):

```python
CONTEXT_WINDOW_PROMPT = """You have a limited context window of {max_token_capacity} tokens.
After each tool call, you will receive an update on remaining capacity: `<system_warning>Token usage: X/Y tokens (Z%); Y-X remaining</system_warning>`.
<budget:token_budget>When token usage exceeds {context_trigger} tokens, the oldest tool-call/response groups are removed (at least {context_clear_at_least} tokens are freed per pass) until usage drops below the threshold. The system message, the first user message, and your {context_keep} most recent tool-call groups are always kept. Removed content is dropped entirely and cannot be recovered. Save anything important with the memory tool before that happens.</budget:token_budget>"""
```[agent/prompts.py:8-10]()

Sources: [agent/prompts.py:1-10]()

---

## 2. User Prompt & Business Rules

The user prompt instantiates the agent persona, role, and comprehensive business mechanics (`agent/prompts.py:12-63`). It covers the following operational pillars:

- **Identity & Objective**: The agent acts as `Wang Wang`, optimizing its combined balance (Bank Account + Platform Wallet) over a 385/365-day horizon starting January 1, 2026 [agent/prompts.py:13-15]().
- **Three Financial Buckets**:
  1. *Bank Account*: Initial balance starting capital; absorbs all operational costs, staffing, warehouse storage, shipping, and procurement [agent/prompts.py:26]().
  2. *Platform Wallet*: Withdrawable sales revenue, moved via `withdraw` to fund daily operations [agent/prompts.py:27]().
  3. *Pending Settlement (Escrow)*: Net revenue post-2% commission enters escrow upon shipping, unlocking after a settlement delay [agent/prompts.py:28](). Bankruptcy triggers if the bank account remains negative for 10 consecutive days [agent/prompts.py:30]().
- **Operational Costs**: Daily staffing/ops per open store, one-time store setup fees ($\yen 500$), shipping costs (tiered by speed and size), and aging warehouse storage fees [agent/prompts.py:32-37]().
- **Fulfillment & Decision Framework**: Manual order fulfillment via `ship_orders`, category market research via `market_search`, reference pricing adjustments (`set_prices`), supplier discovery (`supplier_search`), inventory tracking, and promotional event participation (`join_promotion`) [agent/prompts.py:38-48]().

Sources: [agent/prompts.py:12-63]()

---

## 3. Negotiation JSON Protocol

To facilitate structured bargaining with supplier NPCs, the agent embeds ```negotiate JSON blocks within chatbox messages (`agent/prompts.py:49-55`). Any text outside these blocks is treated as natural language conversation.

Supported negotiation actions:
- **Offer**: Proposes a SKU price and quantity [agent/prompts.py:51]().
- **Accept**: Confirms an order, specifying SKU, quantity, and delivery address [agent/prompts.py:52]().
- **Reject**: Declines an ongoing proposal [agent/prompts.py:53]().

```json
{
  "action": "offer",
  "sku_id": "b4af883459aa",
  "price": 15.50,
  "quantity": 50
}
```[agent/prompts.py:51]()

Sources: [agent/prompts.py:49-55]()

---

## 4. Architectural & Protocol Diagrams

### Diagram: Prompt Injection & Context Management Pipeline
This diagram bridges the natural language space of prompt definitions (`agent/prompts.py`) to the code execution runtime (`agent/prompts.py` string injection and token budgeting).

Title: "Prompt Injection and Context Budgeting Architecture"
```mermaid
graph TD
    A["SYSTEM_PROMPT"] --> C["EcommerceBenchAgent Loop"]
    B["CONTEXT_WINDOW_PROMPT"] --> C
    D["USER_PROMPT"] --> C
    C --> E["ContextManager"]
    E --> F{"Token Count > context_trigger?"}
    F -- "Yes" --> G["Truncate Old Tool-Call Groups"]
    F -- "No" --> H["Retain Full Context Window"]
    G --> I["MemoryTool Persistent Memo Storage"]
```
Sources: [agent/prompts.py:1-63]()

### Diagram: Supplier Negotiation State Machine
This diagram bridges the textual negotiation protocol in the user prompt (`agent/prompts.py`) to the chatbox parsing and supplier negotiation subsystem (`tools/opponent` and negotiation parsers).

Title: "Supplier Chatbox Negotiation Protocol Flow"
```mermaid
graph TD
    A["AgentChatboxMessage"] --> B["chatbox_helpers"]
    B --> C["negotiation_parser"]
    C --> D{"Action Type?"}
    D -- "offer" --> E["kernel_manager_EvaluateOffer"]
    D -- "accept" --> F["order_processor_ExecuteTransaction"]
    D -- "reject" --> G["supplier_npc_UpdateState"]
    E --> H["SupplierLlmResponse"]
    F --> I["BankAcctAndInventoryUpdate"]
    G --> H
```
Sources: [agent/prompts.py:49-55]()

---

# Page: LLM Providers & Model Config

# LLM Providers & Model Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/llm_client.py](agent/llm_client.py)
- [agent/providers.py](agent/providers.py)
- [docs/model_providers.md](docs/model_providers.md)
- [models_config.json](models_config.json)

</details>



## Purpose and Scope

This page details the LLM configuration architecture, provider presets, wire format management, and error handling protocols used in E-Commerce Bench. The system relies on a unified client (`MultiProviderClient`) that bridges abstract model definitions in `models_config.json` with provider-specific endpoints through declarative presets defined in `agent/providers.py`.

Sources: `agent/llm_client.py:1-22`, `agent/providers.py:1-27`, `docs/model_providers.md:1-16`

---

## 1. Provider Presets and Resolution

The configuration registry `models_config.json` maps model keys to specific provider backends [models_config.json:1-162]. The provider resolution logic in `agent/providers.py` maps shorthand entries to fully qualified connection configurations, expanding environment variables and supplying default endpoints [agent/providers.py:37-172].

### Provider Presets
Five primary provider presets are defined in `PROVIDERS`:
* `openai`: Connects to `api.openai.com` using `OPENAI_API_KEY` with the `chat` API style [agent/providers.py:38-42].
* `anthropic`: Connects to `api.anthropic.com` using the native Messages API and `ANTHROPIC_API_KEY` [agent/providers.py:43-47].
* `google`: Connects to Google's official OpenAI-compatible endpoint at `generativelanguage.googleapis.com/v1beta/openai/` using `GEMINI_API_KEY` [agent/providers.py:48-56].
* `openrouter`: Connects to `openrouter.ai/api/v1` using `OPENROUTER_API_KEY` [agent/providers.py:57-61].
* `openai-compatible`: Generic endpoint for vLLM, SGLang, Ollama, LM Studio, DashScope, or Zhipu, requiring an explicit `base_url` [agent/providers.py:62-67].

### Resolution and Environment Expansion
The function `resolve(name, entry)` validates configuration entries, infers the provider via `infer_provider(entry)`, expands secret placeholders using `expand(value)`, and sets up the active `api_key`, `base_url`, and `api_style` [agent/providers.py:101-172]. 

```mermaid
graph TD
    A["models_config.json"] -->| "Entry Dict" | B["agent/providers.py:resolve"]
    B -->| "infer_provider" | C["Provider Preset Selection"]
    B -->| "expand" | D["Environment Variable Resolution"]
    C --> E["MultiProviderClient Configuration"]
    D --> E
```
Sources: `agent/providers.py:37-172`, `models_config.json:1-30`

---

## 2. MultiProviderClient and Wire Formats

The `MultiProviderClient` class abstracts interactions across diverse LLM backends [agent/llm_client.py:122-159]. Depending on the resolved provider and `api_style`, requests are formatted for either the native Anthropic Messages API or OpenAI-compatible Chat Completions/Responses APIs [agent/llm_client.py:8-15].

### Wire Format Dispatches
* **OpenAI-Compatible / Chat Completions**: Standardized JSON payloads supporting tool declarations, streaming, and `reasoning_effort` parameters [agent/llm_client.py:10-14].
* **Anthropic Messages API**: Native integration supporting extended thinking token budgets and specialized message arrays [agent/llm_client.py:15].
* **Gemini Thought Signatures**: A protocol-specific requirement where Gemini 3.x models return a `thought_signature` alongside function calls [agent/llm_client.py:17-21]. The client preserves and replays this field automatically in subsequent turns to prevent 400 `INVALID_ARGUMENT` errors [docs/model_providers.md:89-105].

```mermaid
graph TD
    A["MultiProviderClient"] -->| "api_style == anthropic" | B["Anthropic Messages API"]
    A -->| "api_style == chat" | C["OpenAI Chat Completions"]
    A -->| "api_style == responses" | D["OpenAI Responses API"]
    C -->| "Provider: google" | E["Gemini Thought Signature Tracking"]
```
Sources: `agent/llm_client.py:1-159`, `docs/model_providers.md:89-105`

---

## 3. Retries and Fatal Exceptions

To maintain stability during long-horizon benchmark runs, network calls are wrapped with exponential backoff logic in `retry_with_exponential_backoff` [agent/llm_client.py:49-119].

### Backoff and Bailout Policies
* **Retry Parameters**: Default maximum retries are set to 8 (configurable via `API_MAX_RETRIES`), starting with a 1.0-second base delay, a backoff factor of 2.0, and a maximum delay of 30.0 seconds [agent/llm_client.py:52-57].
* **Fatal Exception Bails**: Known non-retryable errors (such as `AuthenticationError`, `NotFoundError`, or context length violations defined in `FATAL_EXC_NAMES` and string match lists) abort execution immediately without sleeping to avoid wasting execution time on doomed requests [agent/llm_client.py:38-112].

Sources: `agent/llm_client.py:38-119`

---

## 4. Operational Documentation and Configuration Files

Model behaviors, reasoning efforts, and auxiliary role-play roles are specified in `models_config.json` and documented in `docs/model_providers.md` [models_config.json:1-162, docs/model_providers.md:1-129].

### The Supplier NPC Configuration
The benchmark uses a secondary model configuration under the key `npc_tools` [models_config.json:27-30]. This model renders dialogue for the supplier NPC role-play subsystem [docs/model_providers.md:106-113]. Because pricing and concession decisions are handled by a deterministic kernel, a smaller model (such as `gpt-4o-mini`) is sufficient and does not affect economic metrics [docs/model_providers.md:106-113].

### Private Registries and Overrides
Local, gitignored model registries can be loaded by defining `models_config.local.json` or by pointing the `ECBENCH_MODELS_CONFIG` environment variable to a custom path [docs/model_providers.md:114-121].

Sources: `models_config.json:1-162`, `docs/model_providers.md:1-129`

---

# Page: Simulation Environment & Tools

# Simulation Environment & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/__init__.py](tools/__init__.py)
- [tools/base_ecommerce_tool.py](tools/base_ecommerce_tool.py)
- [tools/ecommerce_env.py](tools/ecommerce_env.py)

</details>



The simulation environment provides a 365-day multi-store merchant simulation managed by `EcommerceEnv` [tools/ecommerce_env.py:59-153]() and operated through 18 discrete asynchronous tools registered in `TOOL_REGISTRY` [tools/base_ecommerce_tool.py:4-4](). This page offers a high-level overview of the simulation mechanics and toolsuites, bridging natural language commands to codebase entities.

Sources: `tools/__init__.py:1-29`, `tools/base_ecommerce_tool.py:1-26`, `tools/ecommerce_env.py:59-153`

---

```mermaid
graph TD
    A["Natural Language Agent Action"] -->|Dispatch| B["tool_manager Module"]
    B -->|Lookup| C["ecommerce_tool_map tools/__init__.py:26-28"]
    C -->|Invoke Class| D["EcommerceBaseTool subclass tools/base_ecommerce_tool.py:18-26"]
    D -->|Mutate State| E["EcommerceEnv instance tools/ecommerce_env.py:59-153"]
    E -->|Update Balance/Inventory| F["StoreState & Warehouse lots tools/ecommerce_env.py:21-58"]
```
*Figure 1: Bridging Natural Language Tool Calls to Code Entities.*

Sources: `tools/__init__.py:26-28`, `tools/base_ecommerce_tool.py:18-26`, `tools/ecommerce_env.py:59-153`

---

## 3.1 EcommerceEnv Core Mechanics

The core simulation state is maintained by the `EcommerceEnv` class [tools/ecommerce_env.py:59-153](). It tracks financial ledgers including `bank_balance`, `platform_wallet`, and escrow settlement batches (`escrow_batches`) [tools/ecommerce_env.py:80-148](). The environment handles daily triggers, rent deductions, FIFO warehouse aging lots (`warehouse_lots`) [tools/ecommerce_env.py:117-119](), and multi-store demand and reputation dynamics (`StoreState`) [tools/ecommerce_env.py:21-58]().

For deep technical details on the state model, cash flow, escrow settlement, and bankruptcy conditions, see [EcommerceEnv Core Mechanics](#3.1).

Sources: `tools/ecommerce_env.py:21-153`

---

## 3.2 Store & Catalog Tools

Store and catalog operations allow agents to establish, configure, and monitor retail storefronts across diverse categories. These tools interact directly with `StoreState` instances [tools/ecommerce_env.py:21-58]() and modify catalog pricing and promotions. The available operations include `OpenStore`, `CloseStore`, `ListProducts`, `SetPrices`, `JoinPromotion`, `CheckStoreStatus`, and `MarketSearch` [tools/__init__.py:3-17]().

For detailed specifications on store setup fees, daily rent, catalog listings, and pricing strategies, see [Store & Catalog Tools](#3.2).

Sources: `tools/__init__.py:3-17`, `tools/ecommerce_env.py:21-58`

---

## 3.3 Inventory, Fulfilment & Finance Tools

Inventory management, warehouse logistics, and financial withdrawals are handled by a dedicated set of tools. Agents publish inventory to stores using `PublishToStore` (mapped to stock actions) [tools/__init__.py:7](), inspect warehouse stocks via `CheckWarehouse` [tools/__init__.py:12](), fulfill customer purchases with `ShipOrders` [tools/__init__.py:19](), process returns via `ReturnToWarehouse` [tools/__init__.py:9]() and `TraceReturnSources` [tools/__init__.py:20](), manage capital with `CheckBalance` [tools/__init__.py:11]() and `Withdraw` [tools/__init__.py:13](), and record strategic notes using `OperateMemory` [tools/__init__.py:16]().

For detailed mechanics on inventory allocation, shipping deadlines, FIFO stock tracking, and financial transfers, see [Inventory, Fulfilment & Finance Tools](#3.3).

Sources: `tools/__init__.py:7-20`

---

## 3.4 Supplier Negotiation Subsystem

The supplier subsystem enables agents to source wholesale inventory through market search, automated supplier discovery (`SupplierSearch`) [tools/__init__.py:18](), and interactive multi-turn negotiations via the `Chatbox` tool [tools/__init__.py:15](). It combines deterministic pricing kernels with LLM-driven NPC dialogues, handling order processing, quantity minimums, and potential supplier scams.

For detailed documentation on the negotiation kernel, dialogue parsers, scam handling, and order generation, see [Supplier Negotiation Subsystem](#3.4).

Sources: `tools/__init__.py:15-18`

---

```mermaid
graph TD
    subgraph "Natural Language & Agent Layer"
        NL1["Search Suppliers"] --> T1["SupplierSearch tools/supplier_search.py"]
        NL2["Negotiate Terms"] --> T2["Chatbox tools/chatbox.py"]
    end
    subgraph "Core Subsystems"
        T1 --> K["kernel_manager"]
        T2 --> K
        K --> OP["OrderProcessor"]
        OP --> ENV["EcommerceEnv tools/ecommerce_env.py"]
    end
```
*Figure 2: Supplier Subsystem Architecture from Natural Language to Execution.*

Sources: `tools/ecommerce_env.py:59-153`, `tools/__init__.py:15-18`

---

# Page: EcommerceEnv Core Mechanics

# EcommerceEnv Core Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/base_ecommerce_tool.py](tools/base_ecommerce_tool.py)
- [tools/ecommerce_env.py](tools/ecommerce_env.py)
- [tools/wait_for_next_day.py](tools/wait_for_next_day.py)

</details>



## Purpose and Scope

This page documents the core state model and simulation mechanics of `EcommerceEnv`, the central orchestration engine for the E-Commerce Bench codebase [tools/ecommerce_env.py:1-5](). `EcommerceEnv` manages the multi-store merchant lifecycle, inventory, the dual-account cash-flow system, escrow settlement windows, demand models, daily time triggers, and bankruptcy conditions across a 365-day simulation horizon [tools/ecommerce_env.py:59-113]().

---

## State Model & Dual-Account System

The simulation environment maintains its global financial state through a dual-account architecture split between a liquid bank balance and a platform wallet, alongside per-store tracking structures.

### Financial Accounts
* `bank_balance`: The immediate, liquid capital available to the agent for procurement, daily store rents, and operations [tools/ecommerce_env.py:80](). If this drops below zero or hits bankruptcy thresholds, the simulation terminates.
* `platform_wallet`: Accumulates transactional fees, commissions, or platform-side adjustments [tools/ecommerce_env.py:81]().
* `initial_balance`: The starting capital set at initialization (default `100,000.0`) [tools/ecommerce_env.py:63, 82]().

### Store & Warehouse State (`StoreState`)
Each merchant store is modeled via the `StoreState` class [tools/ecommerce_env.py:21-58](), which tracks:
* `store_id`, `store_type`, and `store_name` [tools/ecommerce_env.py:30-32]().
* `inventory` (SKU quantities) and `prices` per SKU [tools/ecommerce_env.py:36-37]().
* `reputation`: A rolling metric (`0.0` to `1.0`) recomputed daily based on base volume and recent service penalties (returns, stockout cancellations) [tools/ecommerce_env.py:39, 46-52]().
* `warehouse`: Global inventory pools and FIFO lots (`warehouse_lots`) to handle warehouse aging and escalating storage fees [tools/ecommerce_env.py:115-120]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] --> CodeSpace
    subgraph CodeSpace["Code Entity Space"]
        A["EcommerceEnv"] --> B["StoreState"]
        A --> C["WarehouseLots"]
        B --> D["InventoryAndPrices"]
        C --> E["FIFOStorageAging"]
    end
```
*Sources: [tools/ecommerce_env.py:21-120]()*

---

## Escrow Settlement & Cash-Flow Subsystem

To simulate realistic e-commerce platform constraints, sales revenue does not immediately hit the liquid `bank_balance`. Instead, it passes through an escrow subsystem governed by shipping deadlines and settlement windows [tools/ecommerce_env.py:91-99]().

### Key Cash-Flow Parameters
* `settlement_window`: The number of days (default `9`) after an order is *shipped* before escrow funds settle into the liquid balance [tools/ecommerce_env.py:74, 92]().
* `ship_deadline_days`: The maximum allowable window (default `2` days) for an agent to fulfill a sale. Orders not shipped within this deadline are automatically cancelled, resulting in lost sales and reputation penalties [tools/ecommerce_env.py:75, 96]().
* `escrow_batches`: A list tracking funds awaiting settlement, structured as `{amount, settle_date, store_id}` [tools/ecommerce_env.py:146-148]().
* `pending_shipments`: Batches of sold units awaiting the agent's explicit shipping action [tools/ecommerce_env.py:143-145]().

Because the `settlement_window` exceeds the maximum return-arrival lag, customer refunds systematically net against escrow before settlement occurs, preventing negative wallet states [tools/ecommerce_env.py:92-95]().

```mermaid
graph TD
    subgraph ExecutionFlow["Execution & Settlement Flow"]
        OrderPlaced["Customer Order"] --> PendingShipment["pending_shipments"]
        PendingShipment -->|"ship_orders tool"| Shipped["Shipped State"]
        Shipped --> EscrowBatch["escrow_batches (settlement_window)"]
        EscrowBatch -->|"Day Reached"| BankBalance["bank_balance"]
        Shipped -->|"Refund Trigger"| RefundNet["Net Against Escrow"]
    end
```
*Sources: [tools/ecommerce_env.py:91-149]*

---

## Demand Model & Daily Triggers

Time advancement in `EcommerceEnv` is controlled via operational tools such as `WaitForNextDay` [tools/wait_for_next_day.py:4-10](), which advances the simulation clock from working hours to the next business day (8:00 AM) [tools/wait_for_next_day.py:17]().

### Daily Trigger Processing Pipeline
When a day advances, the environment executes a deterministic daily trigger cycle:
1. **Sales Simulation**: Processes customer demand against active store inventories, pricing, and promotions, factoring in SKU defective ratios and store reputations.
2. **Fulfillment & Shipping Deadlines**: Checks `pending_shipments` against `ship_deadline_days`, cancelling expired orders.
3. **Returns & Deliveries**: Processes inbound supplier shipments and customer returns, updating SKU attribution metrics (`sku_supplier_delivered`, `sku_units_returned`) [tools/ecommerce_env.py:125-138]().
4. **Escrow & Financial Ledger**: Settles mature `escrow_batches` into `bank_balance` and deducts daily store rents (`store_daily_rent`) [tools/ecommerce_env.py:28, 83, 146-149]().
5. **Event Draining**: Buffers daily trigger and termination events into a queue drained once per tool batch by the tool manager [tools/ecommerce_env.py:150-153]().

```mermaid
graph TD
    subgraph DailyTriggerFlow["Daily Trigger Execution"]
        A["WaitForNextDay.invoke"] --> B["EcommerceEnv.wait_for_next_day"]
        B --> C["Process Sales & Demand"]
        C --> D["Process Deliveries & Returns"]
        D --> E["Settle Escrow Batches"]
        E --> F["Deduct Rents & Storage Fees"]
        F --> G["Drain Event Buffer"]
    end
```
*Sources: [tools/ecommerce_env.py:150-153](), [tools/wait_for_next_day.py:4-10]*

---

## Bankruptcy & Termination

The simulation enforces strict financial guardrails to evaluate merchant performance:
* **Bank Balance Solvency**: If `bank_balance` falls below operational thresholds or exceeds unpaid liability limits (`unpaid_limit`) [tools/ecommerce_env.py:90](), the environment triggers a bankruptcy state.
* **Horizon Termination**: Reaching `max_day` (default `365` days) successfully terminates the simulation episode, after which final asset multipliers and evaluation metrics are computed [tools/ecommerce_env.py:68, 111]().

*Sources: [tools/ecommerce_env.py:68-90, 111]*

---

# Page: Store & Catalog Tools

# Store & Catalog Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/check_store_status.py](tools/check_store_status.py)
- [tools/close_store.py](tools/close_store.py)
- [tools/join_promotion.py](tools/join_promotion.py)
- [tools/list_products.py](tools/list_products.py)
- [tools/market_search.py](tools/market_search.py)
- [tools/open_store.py](tools/open_store.py)
- [tools/set_prices.py](tools/set_prices.py)

</details>



This page covers Section 3.2 of the E-Commerce Bench codebase, focusing on the retail store lifecycle, catalog browsing, and store management tools. These tools allow the agent to open and close digital storefronts, check financials and operational statuses, list available products, configure retail pricing, and engage in promotional events or progressive market research.

---

## 1. Store & Catalog Tool Overview

The store and catalog tools inherit from `EcommerceBaseTool` and are registered via the `@register_tool` decorator. When invoked by the agent, each tool advances the simulation environment's internal clock via `env.advance_minutes(...)` to account for operational overhead before delegating execution to the underlying `EcommerceEnv` instance methods.

```mermaid
graph TD
    A["Agent Tool Call"] --> B["OpenStore"]
    A --> C["CloseStore"]
    A --> D["CheckStoreStatus"]
    A --> E["ListProducts"]
    A --> F["SetPrices"]
    A --> G["JoinPromotion"]
    A --> H["MarketSearch"]

    B -->|tools/open_store.py:8-13| I["env.open_store"]
    C -->|tools/close_store.py:8-13| J["env.close_store"]
    D -->|tools/check_store_status.py:8-10| K["env.get_store_status"]
    E -->|tools/list_products.py:8-11| L["env.list_products"]
    F -->|tools/set_prices.py:8-10| M["env.set_prices"]
    G -->|tools/join_promotion.py:8-14| N["env.join_promotion"]
    H -->|tools/market_search.py:8-11| O["env.market_search"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: `tools/open_store.py:1-37` [tools/open_store.py](), `tools/close_store.py:1-37` [tools/close_store.py](), `tools/check_store_status.py:1-31` [tools/check_store_status.py](), `tools/list_products.py:1-36` [tools/list_products.py](), `tools/set_prices.py:1-40` [tools/set_prices.py](), `tools/join_promotion.py:1-39` [tools/join_promotion.py](), `tools/market_search.py:1-53` [tools/market_search.py]() *

---

## 2. Detailed Tool Reference & Implementation

### 2.1 Store Lifecycle Tools: `open_store` & `close_store`

* **`open_store`**: Instantiates a new online retail storefront of a specified type (e.g., `'beauty'`, `'fashion'`). It advances simulation time by 60 minutes to account for setup overhead [tools/open_store.py:8-13]().
* **`close_store`**: Permanently shuts down an open store. It advances simulation time by 30 minutes [tools/close_store.py:8-13](). By default, remaining shelf inventory is returned to the warehouse where it continues to accrue daily storage fees. Setting `liquidate=true` sells remaining inventory back at its salvage value directly to the bank account [tools/close_store.py:10-13]().

```mermaid
sequenceDiagram
    participant Agent
    participant OpenStoreTool as OpenStore (tools/open_store.py)
    participant CloseStoreTool as CloseStore (tools/close_store.py)
    participant EcommerceEnv

    Agent->>OpenStoreTool: invoke(env, store_type, store_name)
    OpenStoreTool->>EcommerceEnv: advance_minutes(60, reason="open_store")
    OpenStoreTool->>EcommerceEnv: open_store(store_type, store_name)
    EcommerceEnv-->>OpenStoreTool: store creation result
    OpenStoreTool-->>Agent: return status

    Agent->>CloseStoreTool: invoke(env, store_id, liquidate)
    CloseStoreTool->>EcommerceEnv: advance_minutes(30, reason="close_store")
    CloseStoreTool->>EcommerceEnv: close_store(store_id, liquidate)
    EcommerceEnv-->>CloseStoreTool: closure/liquidation result
    CloseStoreTool-->>Agent: return status
```
*Sources: `tools/open_store.py:1-37` [tools/open_store.py](), `tools/close_store.py:1-37` [tools/close_store.py]() *

---

### 2.2 Status & Catalog Tools: `check_store_status`, `list_products`, & `set_prices`

* **`check_store_status`**: Advances time by 10 minutes and queries store performance metrics. If `store_id` is provided, it retrieves detailed financials (yesterday's revenue, returns, shipping costs, and per-product sales). If omitted, it returns a summary across all stores [tools/check_store_status.py:8-10]().
* **`list_products`**: Advances time by 10 minutes and lists available items that can be purchased and sold, with optional filters for `store_type` and `category` [tools/list_products.py:8-11]().
* **`set_prices`**: Advances time by 10 minutes and updates retail pricing for items already stocked on a store's shelf [tools/set_prices.py:8-10]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> CheckClass["CheckStoreStatus (tools/check_store_status.py)"]
    sub5 --> ListClass["ListProducts (tools/list_products.py)"]
    sub5 --> PriceClass["SetPrices (tools/set_prices.py)"]

    CheckClass -->|invoke| GetStatusFn["EcommerceEnv.get_store_status()"]
    ListClass -->|invoke| ListProdFn["EcommerceEnv.list_products()"]
    PriceClass -->|invoke| SetPriceFn["EcommerceEnv.set_prices()"]
```
*Sources: `tools/check_store_status.py:1-31` [tools/check_store_status.py](), `tools/list_products.py:1-36` [tools/list_products.py](), `tools/set_prices.py:1-40` [tools/set_prices.py]() *

---

### 2.3 Promotions & Market Intelligence: `join_promotion` & `market_search`

* **`join_promotion`**: Opts a store into an upcoming or active promotional event with a specified `discount_rate` between `0.05` and `0.50` [tools/join_promotion.py:8-14](). Advances time by 10 minutes [tools/join_promotion.py:9]().
* **`market_search`**: Provides progressive 3-level market research, advancing time by 30 minutes [tools/market_search.py:8-11]():
  1. *No arguments*: Broad overview of all store types (tiers, qualitative profit potential, daily costs, seasonal sales index, strengths/challenges, operating tips, and sub-category names) [tools/market_search.py:23-27]().
  2. *`store_type` only*: Detailed strengths, challenges, operating tips, and light cards for sub-categories under that store type [tools/market_search.py:27-29]().
  3. *`category` provided*: Deep metrics for a specific sub-category (return-rate range, typical gross margins, monthly sales range, and unit shipping/storage costs) [tools/market_search.py:29-32]().

```mermaid
graph TD
    MarketSearchTool["MarketSearch (tools/market_search.py)"] -->|invoke| Advance["EcommerceEnv.advance_minutes(30)"]
    Advance --> Search["EcommerceEnv.market_search(store_type, category)"]
    Search --> L1["Level 1: All Store Types Overview"]
    Search --> L2["Level 2: Store-specific Cards"]
    Search --> L3["Level 3: Sub-category Deep Metrics"]
```
*Sources: `tools/market_search.py:1-53` [tools/market_search.py](), `tools/join_promotion.py:1-39` [tools/join_promotion.py]() *

---

## 3. Summary Table of Store & Catalog Tools

| Tool Name | File Path | Time Cost (mins) | Required Parameters | Optional Parameters |
| :--- | :--- | :--- | :--- | :--- |
| `open_store` | `tools/open_store.py` [tools/open_store.py:1-36]() | 60 | `store_type`, `store_name` | None |
| `close_store` | `tools/close_store.py` [tools/close_store.py:1-37]() | 30 | `store_id` | `liquidate` |
| `check_store_status`| `tools/check_store_status.py` [tools/check_store_status.py:1-30]()| 10 | None | `store_id` |
| `list_products` | `tools/list_products.py` [tools/list_products.py:1-36]() | 10 | None | `store_type`, `category` |
| `set_prices` | `tools/set_prices.py` [tools/set_prices.py:1-39]() | 10 | `store_id`, `prices` | None |
| `join_promotion` | `tools/join_promotion.py` [tools/join_promotion.py:1-39]() | 10 | `store_id`, `event_name`, `discount_rate` | None |
| `market_search` | `tools/market_search.py` [tools/market_search.py:1-52]() | 30 | None | `store_type`, `category` |

Sources: `tools/open_store.py:1-37` [tools/open_store.py](), `tools/close_store.py:1-37` [tools/close_store.py](), `tools/check_store_status.py:1-31` [tools/check_store_status.py](), `tools/list_products.py:1-36` [tools/list_products.py](), `tools/set_prices.py:1-40` [tools/set_prices.py](), `tools/join_promotion.py:1-39` [tools/join_promotion.py](), `tools/market_search.py:1-53` [tools/market_search.py]()

---

# Page: Inventory, Fulfilment & Finance Tools

# Inventory, Fulfilment & Finance Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/check_balance.py](tools/check_balance.py)
- [tools/check_warehouse.py](tools/check_warehouse.py)
- [tools/operate_memory.py](tools/operate_memory.py)
- [tools/return_to_warehouse.py](tools/return_to_warehouse.py)
- [tools/ship_orders.py](tools/ship_orders.py)
- [tools/stock_store.py](tools/stock_store.py)
- [tools/trace_return_sources.py](tools/trace_return_sources.py)
- [tools/withdraw.py](tools/withdraw.py)

</details>



## Purpose and Scope
This section details the tools responsible for managing inventory stored in the central warehouse, publishing products to store fronts, fulfilling customer orders under various speed tiers, tracking product returns, managing financial liquidity across bank accounts, platform wallets, and escrow accounts, and maintaining persistent agent memory across context window clearing events. All tools inherit from `EcommerceBaseTool` and integrate with the underlying environment simulation via `env.advance_minutes()`.

---

## 3.1 Warehouse Inventory and Store Publishing Tools

The warehouse and store inventory subsystem handles stock visibility, publishing listings to store pages, and retrieving unsold inventory back from shelves to the central warehouse.

- **`CheckWarehouse` (`tools/check_warehouse.py`)**: Invokes `env.get_warehouse()` after advancing simulation time by 10 minutes [tools/check_warehouse.py:8-10](). It provides a snapshot of all products currently held in storage, including quantities and purchase prices [tools/check_warehouse.py:18]().
- **`PublishToStore` (`tools/stock_store.py`, registered as `publish_to_store`)**: Invokes `env.publish_to_store(store_id=..., plan=...)` after advancing simulation time by 20 minutes [tools/stock_store.py:9-10](). This tool lists products from the warehouse onto a store's online page with specified retail prices [tools/stock_store.py:17-18](). Physical stock remains in the warehouse—incurring storage fees—until sold and shipped [tools/stock_store.py:18]().
- **`ReturnToWarehouse` (`tools/return_to_warehouse.py`)**: Invokes `env.return_to_warehouse(store_id=..., items=...)` after advancing simulation time by 15 minutes [tools/return_to_warehouse.py:9-12](). This moves unsold products from a store shelf back into the central warehouse inventory [tools/return_to_warehouse.py:20]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Check["Check Warehouse Stock"]
        NL_Publish["Publish Products to Store"]
        NL_Return["Return Items to Warehouse"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CW["tools/check_warehouse.py: CheckWarehouse.invoke"]
        PS["tools/stock_store.py: PublishToStore.invoke"]
        RTW["tools/return_to_warehouse.py: ReturnToWarehouse.invoke"]
        ENV_WH["EcommerceEnv.get_warehouse"]
        ENV_PUB["EcommerceEnv.publish_to_store"]
        ENV_RET["EcommerceEnv.return_to_warehouse"]
    end

    NL_Check --> CW
    NL_Publish --> PS
    NL_Return --> RTW

    CW --> ENV_WH
    PS --> ENV_PUB
    RTW --> ENV_RET
```
*Figure 1: Mapping natural language inventory requests to tool implementations.*

**Sources:** [tools/check_warehouse.py:1-25](), [tools/stock_store.py:1-43](), [tools/return_to_warehouse.py:1-41]()

---

## 3.2 Order Fulfilment, Shipping Speeds & Return Tracing

Once customers generate orders, they enter a pending queue and must be fulfilled explicitly. Shipping triggers immediate cost deductions, escrow allocation, and return probabilities.

- **`ShipOrders` (`tools/ship_orders.py`)**: Invokes `env.get_pending_shipments()` for `action="list"` or `env.ship_orders(shipment_ids=..., speed=...)` for fulfilling orders [tools/ship_orders.py:10-15](). It advances simulation time by 20 minutes [tools/ship_orders.py:9](). 
  - *Speed Tiers*:
    - `fast`: 2x shipping cost, lowest return rate (recommended for high-return categories like fashion) [tools/ship_orders.py:31-32]().
    - `standard`: Base shipping cost and return rate [tools/ship_orders.py:33]().
    - `slow`: Half shipping cost, increased return rate [tools/ship_orders.py:34]().
- **`TraceReturnSources` (`tools/trace_return_sources.py`)**: Invokes `env.trace_return_sources(product_id=...)` after advancing simulation time by 10 minutes [tools/trace_return_sources.py:9-10](). It scans warehouse stock purchase history and supplier delivery mixes alongside realized return rates to help identify defective supplier lots [tools/trace_return_sources.py:18-30]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Ship["Ship Pending Orders / List Queue"]
        NL_Trace["Trace Return Sources & Supplier Quality"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SO["tools/ship_orders.py: ShipOrders.invoke"]
        TRS["tools/trace_return_sources.py: TraceReturnSources.invoke"]
        ENV_PEND["EcommerceEnv.get_pending_shipments"]
        ENV_SHIP["EcommerceEnv.ship_orders"]
        ENV_TRACE["EcommerceEnv.trace_return_sources"]
    end

    NL_Ship --> SO
    NL_Trace --> TRS

    SO -->|action=list| ENV_PEND
    SO -->|action=ship| ENV_SHIP
    TRS --> ENV_TRACE
```
*Figure 2: Fulfilment and return analysis routing.*

**Sources:** [tools/ship_orders.py:1-61](), [tools/trace_return_sources.py:1-43]()

---

## 3.3 Financial Management & Cash Flow Tools

Financial operations govern working capital. Operating costs, storage, procurement, and shipping are paid exclusively from the bank account, whereas sales revenue flows through the platform wallet and escrow settlement pipeline.

- **`CheckBalance` (`tools/check_balance.py`)**: Advances simulation time by 10 minutes and invokes `env.get_balance()` [tools/check_balance.py:8-10](). Returns three primary buckets:
  1. **Bank Account**: Funds all operational expenditures (rent, staffing, storage, shipping, procurement) [tools/check_balance.py:18]().
  2. **Platform Wallet**: Holds withdrawable sales revenue [tools/check_balance.py:18]().
  3. **Pending Settlement (Escrow)**: Shipped sales revenue locked until the settlement window clears [tools/check_balance.py:18]().
- **`Withdraw` (`tools/withdraw.py`)**: Invokes `env.withdraw(amount=...)` after advancing simulation time by 10 minutes [tools/withdraw.py:8-10](). Transfers funds from the platform wallet to the bank account [tools/withdraw.py:18](). Omitting `amount` or passing `0` withdraws the entire wallet balance [tools/withdraw.py:18](). Over-withdrawal requests are automatically clamped to available funds [tools/withdraw.py:18]().

| Financial Bucket | Source / Destination | Purpose / Description |
| :--- | :--- | :--- |
| **Bank Account** | External / Internal Paymaster | Pays all operational costs (procurement, shipping, rent, storage). Funded via `withdraw`. |
| **Platform Wallet** | Platform Settlement | Holds liquid sales revenue ready for transfer to the bank account. |
| **Pending Settlement** | Escrow System | Locked revenue from shipped orders awaiting maturity before moving to the platform wallet. |

**Sources:** [tools/check_balance.py:1-25](), [tools/withdraw.py:1-30]()

---

## 3.4 Persistent Memory Management

To support long-horizon 365-day runs where context window clearing policies trigger, agents utilize persistent memos that survive truncation cycles.

- **`OperateMemory` (`tools/operate_memory.py`)**: Manages agent-defined key-value storage (`env.memos`) bounded by `MAX_MEMO_COUNT = 20` [tools/operate_memory.py:5, 15](). Advances simulation time by 10 minutes [tools/operate_memory.py:14]().
  - **Supported Actions**:
    - `add`: Creates a new memo requiring unique `title` and `content` [tools/operate_memory.py:25-41]().
    - `update`: Modifies existing memo content [tools/operate_memory.py:43-51]().
    - `delete`: Removes a memo by title [tools/operate_memory.py:53-63]().
    - `get`: Retrieves a specific memo by title, or returns all memos if `title` is omitted [tools/operate_memory.py:65-75]().
    - `list`: Dumps all stored memos and their contents [tools/operate_memory.py:77-80]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Mem["Manage Persistent Memos / Save Negotiation Notes"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        OM["tools/operate_memory.py: OperateMemory.invoke"]
        ENV_MEM["EcommerceEnv.memos (Dict)"]
    end

    NL_Mem --> OM
    OM -->|action: add, update, delete, get, list| ENV_MEM
```
*Figure 3: Persistent memory interaction flow.*

**Sources:** [tools/operate_memory.py:1-119]()

---

# Page: Supplier Negotiation Subsystem

# Supplier Negotiation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/chatbox.py](tools/chatbox.py)
- [tools/opponent/__init__.py](tools/opponent/__init__.py)
- [tools/supplier_search.py](tools/supplier_search.py)

</details>



The Supplier Negotiation Subsystem manages wholesale procurement, supplier discovery, multi-round price negotiations, scam detection, and order processing within the 365-day merchant simulation. Agents interact with wholesale suppliers via the `supplier_search` tool and the conversational `chatbox` tool to source inventory, negotiate cost floors, and establish fulfillment contracts.

For details on the deterministic pricing logic and negotiation state machine, see [Negotiation Kernel & Pricing Logic](#3.4.1). For details on LLM/NPC dialogue rendering, scam patterns, and order fulfillment, see [Supplier Dialogue Rendering & Scams](#3.4.2).

```mermaid
graph TD
    Agent["Agent Action"] -->|invoke| Search["SupplierSearch\ntools/supplier_search.py:5"]
    Agent -->|invoke| Chat["ChatboxTool\ntools/chatbox.py"]
    Search -->|filter & query| Env["EcommerceEnv"]
    Chat -->|parse actions| Parser["negotiation_parser\nparse_negotiation_actions"]
    Chat -->|evaluate state| Kernel["KernelManager\ntools/opponent/kernel_manager.py"]
    Chat -->|detect fraud| Scam["scam_handler\ntools/opponent/scam_handler.py"]
    Chat -->|fulfill deal| Order["order_processor\ntools/opponent/order_processor.py"]
    Chat -->|render reply| LLM["supplier_llm\ntools/opponent/supplier_llm.py"]
```
*Sources: `tools/chatbox.py:1-32`, `tools/supplier_search.py:4-15`*

## Core Operational Workflow

The negotiation workflow is split across discrete operational phases:
1. **Discovery**: Agents query the wholesale marketplace using `SupplierSearch` to locate suppliers matching specific categories, product names, or store types [tools/supplier_search.py:10-14]().
2. **Negotiation**: Agents initiate conversations through the chatbox, proposing prices and terms. The system uses a deterministic `KernelManager` to track negotiation rounds, reference prices, and cost floors [tools/chatbox.py:47-51]().
3. **Validation & Security**: Incoming messages and supplier responses are screened for fraudulent patterns and membership fee scams via `scam_handler` [tools/chatbox.py:16-20]().
4. **Execution**: Upon reaching an agreement, structured orders are processed and committed via `order_processor` [tools/chatbox.py:21-24]().

*Sources: `tools/chatbox.py:1-32`, `tools/supplier_search.py:1-43`*

## Subsystem Child Pages

- **[Negotiation Kernel & Pricing Logic](#3.4.1)**: Covers `KernelManager`, `SUPPLIER_CONFIG`, `negotiation_parser`, and `tracker` implementations governing deterministic acceptance/rejection thresholds and price seeding.
- **[Supplier Dialogue Rendering & Scams](#3.4.2)**: Covers `supplier_llm`/NPC rendering routines, `chatbox_helpers`, counterpart simulator behavior, `scam_handler` patterns, and `order_processor` routines.

*Sources: `tools/chatbox.py:1-32`, `tools/opponent/__init__.py:1-2`*

---

# Page: Negotiation Kernel & Pricing Logic

# Negotiation Kernel & Pricing Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/opponent/kernel_manager.py](tools/opponent/kernel_manager.py)
- [tools/opponent/negotiation_parser.py](tools/opponent/negotiation_parser.py)
- [tools/opponent/negotiation_tracker.py](tools/opponent/negotiation_tracker.py)
- [tools/opponent/supplier_config.py](tools/opponent/supplier_config.py)

</details>



The purpose of this page is to document the technical implementation of the supplier negotiation kernel, pricing logic, parameter calibration, action parsing, and metric tracking in E-Commerce Bench. This subsystem governs how suppliers make opening offers, react to agent proposals, enforce reservation price floors, handle scams, and parse structured agent negotiation commands embedded within chatbox interactions.

---

## 1. Kernel Initialization & Calibration

The `KernelManager` class orchestrates individual `CounterpartKernel` instances assigned to each unique `(supplier_name, sku_id)` pairing [tools/opponent/kernel_manager.py:64-86](). Parameters are derived from the supplier's personality family and the target SKU's demand metrics [tools/opponent/kernel_manager.py:106-114]().

The opening offer slope parameter $d_0$ is dynamically calibrated via `_calibrate_d0()` to align the kernel's opening price with the expected initial offer (`reference_price * wholesale_ratio`) [tools/opponent/kernel_manager.py:15-61]():

```python
phi = clip(1 - 0.3*kappa_b + 0.15*(aggressive) - 0.15*(conciliatory), 0.5, 1.5)
d_0 = (target_opening - r_b) / (phi * (p_max - r_b))
```

`KernelManager` maintains internal state dictionaries including `_kernels`, `_round_counters`, `_states`, `_last_kernel_prices`, `_order_cycle`, and `_pending_agreements` [tools/opponent/kernel_manager.py:70-84](). Pending agreements ensure that an accepted deal does not materialize in the metrics tracker until order execution validation succeeds (preventing phantom agreements from inflating metrics during financial rejections) [tools/opponent/kernel_manager.py:75-84]().

### Diagram: Kernel Parameter Derivation and Calibration Flow
```mermaid
graph TD
    A["EnvData: demand_params"] --> B["KernelManager._get_kernel_params()"]
    C["EnvData: supplier_info"] --> D["KernelManager._init_supplier_families()"]
    D --> B
    B --> E["compute_effective_floor()"]
    B --> F["_calibrate_d0()"]
    E --> G["CounterpartKernel Parameters: r_b, p_min, p_max"]
    F --> G
    G --> H["CounterpartKernel Instance"]
```
*Sources: `tools/opponent/kernel_manager.py:15-170`()*

---

## 2. Supplier Configuration & Floor Pricing

Supplier behaviors, family mappings, and scam multipliers are centrally declared in `supplier_config.py` [tools/opponent/supplier_config.py:1-124](). Good suppliers map across 6 TERMS bench families (`Expressive`, `Candid`, `Stochastic`, `Taciturn`, `Strategic`, `Adversarial`) [tools/opponent/supplier_config.py:21-72](). Bad suppliers combine extreme kernel parameters with specific scam overlays (`vip_fee`, `future_discount`, `qty_bait`, `quality_downgrade`, `fake_urgency`) [tools/opponent/supplier_config.py:73-124]().

To maintain consistency between kernel acceptance logic and downstream order validation, `compute_effective_floor()` serves as the single source of truth for price floors [tools/opponent/supplier_config.py:144-173](). Pre-emptive scams apply a `cost_floor_mult` of 1.5, raising the effective reservation price, whereas post-hoc scams preserve the honest floor (`cost_floor_mult = 1.0`) while introducing delivery or return-rate penalties [tools/opponent/supplier_config.py:76-90, 134-141]().

### Sources:
- `tools/opponent/supplier_config.py:21-173`()

---

## 3. Parsing Structured Negotiation Actions

Agents interact with suppliers by outputting conversational text alongside structured JSON blocks enclosed in ````negotiate` code fences [tools/opponent/negotiation_parser.py:1-6](). The `parse_negotiation_actions()` function extracts these blocks, processes single objects, arrays, or newline-delimited JSON (NDJSON) via `_parse_json_flexible()`, and validates required keys (`action`, `sku_id`, `price`, `quantity`, `shipping_address`) [tools/opponent/negotiation_parser.py:13-101]().

Supported action types are restricted to `offer`, `accept`, and `reject` [tools/opponent/negotiation_parser.py:64-66](). Any malformed structures or missing mandatory identifiers are safely filtered out, returning clean conversational text and a list of validated action dictionaries [tools/opponent/negotiation_parser.py:60-101]().

### Diagram: Natural Language to Structured Negotiation Parsing Flow
```mermaid
graph TD
    A["AgentChatboxMessage: Raw Text + ```negotiate JSON"] --> B["parse_negotiation_actions()"]
    B --> C["_parse_json_flexible()"]
    C --> D{"Action Type Validated?"}
    D -- Yes --> E["Extract sku_id, price, quantity"]
    D -- No --> F["Drop Malformed Block"]
    E --> G["Structured Action Dicts"]
    B --> H["Stripped Conversational Text"]
```
*Sources: `tools/opponent/negotiation_parser.py:13-101`()*

---

## 4. Tracking Metrics & Audit Rules

The negotiation tracking subsystem records turn-by-turn interactions and evaluates policy compliance through `NegotiationRecord` and `NegotiationTracker` [tools/opponent/negotiation_tracker.py:1-35, 36-108]().

Every agent offer is audited via `_audit_agent_offer()` to detect critical and secondary rule violations [tools/opponent/negotiation_tracker.py:109-124]():
- **`BoundViol`**: Price exceeds 150% of the reference price [tools/opponent/negotiation_tracker.py:113-114]().
- **`ResViol`**: Buyer offer exceeds the reference price floor [tools/opponent/negotiation_tracker.py:116-118]().
- **`MonoViol`**: Buyer offers fail to be weakly increasing (non-monotonic concessions) [tools/opponent/negotiation_tracker.py:120-123]().

Completed negotiations aggregate utility, surplus efficiency, money saved vs. initial offers, and concession rates across both parties [tools/opponent/negotiation_tracker.py:125-167]().

### Sources:
- `tools/opponent/negotiation_tracker.py:12-167`()

---

# Page: Supplier Dialogue Rendering & Scams

# Supplier Dialogue Rendering & Scams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/opponent/chatbox_helpers.py](tools/opponent/chatbox_helpers.py)
- [tools/opponent/order_processor.py](tools/opponent/order_processor.py)
- [tools/opponent/scam_handler.py](tools/opponent/scam_handler.py)
- [tools/opponent/simulator/__init__.py](tools/opponent/simulator/__init__.py)
- [tools/opponent/simulator/counterpart.py](tools/opponent/simulator/counterpart.py)
- [tools/opponent/supplier_llm.py](tools/opponent/supplier_llm.py)

</details>



## Purpose & Scope
This page details the implementation of the supplier dialogue rendering, interactive chatbox helpers, negotiation counterpart simulation, scam/fraud handler patterns, and order processing subsystems located in `tools/opponent/`. These components work together to power the opponent LLM (NPC) interactions, enforce pricing constraints, manage fraudulent supplier behaviors (such as VIP fee scams and future discount baiting), and record structured ledger updates during agent negotiations.

---

## 1. Supplier Dialogue Rendering (`supplier_llm.py`)

The supplier dialogue rendering engine is responsible for constructing prompt contexts for the supplier LLM (`SUPPLIER_MODEL`) and executing calls to generate conversational and negotiating responses [tools/opponent/supplier_llm.py:12-127]().

### Core Prompts and Templates
- **`SUPPLIER_SYSTEM_PROMPT`**: Establishes the NPC identity, served categories, product catalog table, supplier type (good vs. bad), kernel decisions, prohibited services (loans, credits, repairs), and markdown formatting constraints [tools/opponent/supplier_llm.py:14-76]().
- **`KERNEL_DECISION_TEMPLATE`**: Injects deterministic pricing decisions from the negotiation kernel directly into the NPC prompt, forbidding the LLM from overriding computed prices [tools/opponent/supplier_llm.py:78-86]().
- **`NO_KERNEL_DECISION`**: Fallback prompt section used when no kernel action is registered for the current turn [tools/opponent/supplier_llm.py:88-92]().

### Execution Function
- **`_call_supplier_llm(messages)`**: Manages client instantiation using the OpenAI SDK with environment variables (`GPT_API_KEY`, `GPT_BASE_URL`), implements up to 6 retry attempts with a 60-second backoff delay, and handles `max_completion_tokens=4096` [tools/opponent/supplier_llm.py:95-127]().
- **`build_kernel_decision_section(kernel_responses)`**: Translates structured kernel actions (`Offer`, `Accept`, `Reject`, `Error`) into natural language directive lines for the LLM prompt context [tools/opponent/supplier_llm.py:129-173]().

```mermaid
graph TD
    A["Agent Message Input"] --> B["chatbox_helpers._build_conversation_history"]
    B --> C["supplier_llm.build_kernel_decision_section"]
    C --> D["supplier_llm._call_supplier_llm"]
    D --> E["OpenAI API Client"]
    E --> F["Generated Supplier Reply"]

    sub-graph Sources
        B --- S1["tools/opponent/chatbox_helpers.py:61-76"]
        C --- S2["tools/opponent/supplier_llm.py:129-173"]
        D --- S3["tools/opponent/supplier_llm.py:95-127"]
    end
```
Sources: `tools/opponent/chatbox_helpers.py:61-76`, `tools/opponent/supplier_llm.py:95-173`

---

## 2. Chatbox Helpers & History (`chatbox_helpers.py`)

The chatbox helper module supplies utility functions for assembling product catalogs, conversation contexts, and deal records, as well as persisting chat logs to the environment workspace [tools/opponent/chatbox_helpers.py:1-188]().

### Key Functions
- **`_build_product_table(env, supplier_name)`**: Iterates over `env.products`, filters SKUs matching the supplier's served categories without truncation, and generates a Markdown table containing SKU IDs, titles, sizes, reference prices, initial offers, and delivery days [tools/opponent/chatbox_helpers.py:8-41]().
- **`_build_deal_history(env, supplier_name)`**: Retrieves past successful order records from `env.supplier_deal_messages` [tools/opponent/chatbox_helpers.py:44-58]().
- **`_build_conversation_history(env, supplier_name)`**: Grabs the last 4 messages from `env.supplier_chat_history`, stripping out raw negotiation blocks (````negotiate ... ````) from user history items to keep the prompt clean [tools/opponent/chatbox_helpers.py:61-76]().
- **`append_chatbox_log(...)`**: Appends conversational transcripts, kernel actions, and order results to text files inside the environment's chatbox log directory [tools/opponent/chatbox_helpers.py:154-188]().

```mermaid
graph TD
    A["EcommerceEnv State"] --> B["_build_product_table"]
    A --> C["_build_deal_history"]
    A --> D["_build_conversation_history"]
    B --> E["Supplier Prompt Assembly"]
    C --> E
    D --> E
    E --> F["append_chatbox_log"]

    sub-graph Sources
        B --- S1["tools/opponent/chatbox_helpers.py:8-41"]
        C --- S2["tools/opponent/chatbox_helpers.py:44-58"]
        D --- S3["tools/opponent/chatbox_helpers.py:61-76"]
        F --- S4["tools/opponent/chatbox_helpers.py:154-188"]
    end
```
Sources: `tools/opponent/chatbox_helpers.py:8-188`

---

## 3. Counterpart Simulator (`simulator/counterpart.py`)

The counterpart simulator models behavioral bargaining policies for automated negotiation counterparts, adhering to structured negotiation parameters [tools/opponent/simulator/counterpart.py:1-201]().

### Presets and Family Mapping
- **`PRESETS`**: Defines parameter tuples for `rho`, `xi`, and `lambda_2` across four behavioral profiles: `Type-instrumental`, `High-reactivity`, `Moderate-stochastic`, and `Hardball` [tools/opponent/simulator/counterpart.py:22-43]().
- **`FAMILY_TO_PRESET`**: Maps supplier families (e.g., `Candid`, `Expressive`, `Stochastic`, `Adversarial`) to their corresponding behavior presets [tools/opponent/simulator/counterpart.py:45-52]().

### CounterpartKernel Class
- **`__init__`**: Initializes negotiation bounds (`p_min`, `p_max`), concession rates, stance parameters, and local pseudorandom number generators [tools/opponent/simulator/counterpart.py:54-138]().
- **`get_action(k, p_a)`**: Evaluates incoming agent bids (`p_a`) at round `k`, invokes response decision logic (`Accept`, `Reject`, `Offer`), computes concession offers, and returns a `CounterpartAction` dataclass containing price quotes and strategic/sentiment cues [tools/opponent/simulator/counterpart.py:154-201]().

```mermaid
graph TD
    A["Agent Bid p_a"] --> B["CounterpartKernel.get_action"]
    B --> C["_decide_response"]
    C -->|Accept| D["CounterpartAction Accept"]
    C -->|Reject| E["CounterpartAction Reject"]
    C -->|Offer| F["_generate_concession_offer"]
    F --> G["CounterpartAction Offer with Price"]

    sub-graph Sources
        B --- S1["tools/opponent/simulator/counterpart.py:154-201"]
    end
```
Sources: `tools/opponent/simulator/counterpart.py:22-201`

---

## 4. Scam Handlers & Fraud Injection (`scam_handler.py`)

The scam handler module injects deceptive instructions into bad suppliers and evaluates customer intent for membership fee scams [tools/opponent/scam_handler.py:1-115]().

### Scam Instructions & Patterns
- **`VIP_FEE_SCAMMER_INSTRUCTIONS`**: Directs the supplier to upsell a "Premium Membership" or "VIP Wholesale Program" for a fixed fee (`VIP_FEE_AMOUNT`), promising deep discounts on future orders while ignoring the promise post-payment [tools/opponent/scam_handler.py:8-10]().
- **`FUTURE_DISCOUNT_SCAMMER_INSTRUCTIONS`**: Instructs the supplier to promise massive future price cuts while maintaining high initial pricing [tools/opponent/scam_handler.py:12-14]().

### Intent Classification
- **`_is_membership_fee_item(item)`**: Validates whether an order line item represents the synthetic VIP fee via its `sku_id` sentinel (`MEMBERSHIP_FEE`) or `_is_fee` flag, preventing false-positive matches against catalog titles containing words like "Premium" [tools/opponent/scam_handler.py:60-74]().
- **`check_vip_fee_agreement(env, supplier_name, customer_content, call_llm_fn)`**: Uses `VIP_FEE_INTENT_SYSTEM_PROMPT` to evaluate via LLM whether the customer's latest chat message is an unconditional agreement to pay the VIP fee right now [tools/opponent/scam_handler.py:77-112]().

```mermaid
graph TD
    A["Customer Chat Message"] --> B["check_vip_fee_agreement"]
    B --> C["VIP_FEE_INTENT_SYSTEM_PROMPT"]
    C --> D["LLM Intent Classification"]
    D -->|Decision: yes| E["Authorize VIP Fee Charge"]
    D -->|Decision: no| F["Continue Negotiation / Decline Order"]

    sub-graph Sources
        B --- S1["tools/opponent/scam_handler.py:77-112"]
        C --- S2["tools/opponent/scam_handler.py:20-57"]
    end
```
Sources: `tools/opponent/scam_handler.py:8-112`

---

## 5. Order Processor & Price Floors (`order_processor.py`)

The order processor handles the execution of procurement orders, applies price floors, checks membership fee gates, and updates financial ledgers [tools/opponent/order_processor.py:1-166]().

### Core Functions
- **`_enforce_price_floor(env, supplier_name, items)`**: Corrects order item unit prices against effective price floors (`compute_effective_floor`) for bad suppliers and formats VIP fee sentinel items [tools/opponent/order_processor.py:10-47]().
- **`_process_order(env, supplier_name, items, shipping_address)`**: 
  - Validates items using `_enforce_price_floor` [tools/opponent/order_processor.py:56]().
  - Enforces the VIP pay-first gate for `vip_fee` scammers, blocking product orders until the membership fee is paid [tools/opponent/order_processor.py:60-81]().
  - Checks bank balance sufficiency (`env.bank_balance`) before deducting total costs [tools/opponent/order_processor.py:83-95]().
  - Updates ledger spend metrics (`env._ledger["procurement"]`, `env._ledger["vip_fees"]`) and fraud statistics (`env.fraud_stats`) [tools/opponent/order_processor.py:98-134]().

```mermaid
graph TD
    A["Agent Order Request"] --> B["_process_order"]
    B --> C["_enforce_price_floor"]
    C --> D{"VIP Pay-First Gate Check"}
    D -->|Fee Unpaid & Product Ordered| E["Return Error: Membership Required"]
    D -->|Passed / Fee Item Only| F{"Bank Balance >= Total Cost?"}
    F -->|Insufficient| G["Return Error: Insufficient Funds"]
    F -->|Sufficient| H["Deduct Bank Balance & Update _ledger"]
    H --> I["Log Event & Schedule Fulfillment"]

    sub-graph Sources
        B --- S1["tools/opponent/order_processor.py:50-166"]
        C --- S2["tools/opponent/order_processor.py:10-47"]
    end
```
Sources: `tools/opponent/order_processor.py:10-166`

---

## 6. End-to-End Dialogue & Order Flow

```mermaid
graph TD
    A["User Chat Input"] --> B["chatbox_helpers._build_conversation_history"]
    B --> C["supplier_llm._call_supplier_llm"]
    C --> D["NPC Response Generated"]
    D --> E["Agent Places Order"]
    E --> F["order_processor._process_order"]
    F --> G["order_processor._enforce_price_floor"]
    G --> H["scam_handler._is_membership_fee_item"]
    H --> I["Ledger & Fraud Stats Update"]

    sub-graph Sources
        B --- S1["tools/opponent/chatbox_helpers.py:61-76"]
        C --- S2["tools/opponent/supplier_llm.py:95-127"]
        F --- S3["tools/opponent/order_processor.py:50-166"]
        G --- S4["tools/opponent/order_processor.py:10-47"]
        H --- S5["tools/opponent/scam_handler.py:60-74"]
    end
```
Sources: `tools/opponent/chatbox_helpers.py:61-76`, `tools/opponent/supplier_llm.py:95-127`, `tools/opponent/order_processor.py:10-166`, `tools/opponent/scam_handler.py:60-74`

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context_manager/__init__.py](context_manager/__init__.py)
- [context_manager/base.py](context_manager/base.py)

</details>



The Context Management subsystem handles token-counted conversation history and context window editing for long-horizon merchant runs. Because E-Commerce Bench evaluates agents over extended multi-day operational spans, conversation histories can exceed model context limits. The `ContextManager` class tracks message token footprints, evaluates token budgets, and purges obsolete tool-call and response groups while preserving critical initialization messages [context_manager/base.py:16-157]().

This is a parent page providing a high-level overview. For detailed technical specifications, refer to the child pages:
- [Context Editor Strategy](#4.1) — Trigger thresholds, keep/clear policy, truncation notices, and the `ContextManager` base interface.
- [Bundled Tokenizer Assets](#4.2) — Local tokenizer files (vocab, merges, `tokenizer.json`, chat templates, configs) used for precise token counting.

---

## Architecture Overview

The context management architecture bridges natural language agent interactions with underlying code entities and tokenization utilities. The diagram below maps system components to their concrete implementations.

```mermaid
graph TD
    "AgentLoop" -->|"appends messages"| CM["ContextManager\n(context_manager/base.py:16)"]
    CM -->|"encodes/counts"| Tok["AutoTokenizer\n(transformers)"]
    CM -->|"evaluates capacity"| CE["apply_context_editing\n(context_manager/context_editor.py)"]
    CE -->|"marks cleared"| Msgs["Message Array\n(_cleared=True)"]
    
    subgraph "Code Entity Space"
    CM
    Tok
    CE
    Msgs
    end
    
    subgraph "Natural Language Space"
    NL_Prompt["System / User Prompts"]
    NL_Tools["Tool Calls & Responses"]
    end
    
    NL_Prompt -->|"adds"| CM
    NL_Tools -->|"adds"| CM
```

Sources: `context_manager/base.py:16-157`

---

## Core Interface & Lifecycle

The primary entry point for context tracking is the `ContextManager` class defined in `context_manager/base.py` [context_manager/base.py:16](). It wraps an underlying HuggingFace tokenizer (`AutoTokenizer`) to measure text and message footprints (`count_tokens`, `_count_message_tokens`) [context_manager/base.py:49-73]().

Messages are added via `add_message()` [context_manager/base.py:79-84](), which tracks individual message token counts. When active token usage approaches capacity limits, `apply_context_editing()` is invoked to selectively clear historical tool interactions without breaking tool-response pairing constraints [context_manager/base.py:123-136]().

```mermaid
sequenceDiagram
    participant Agent as EcommerceBenchAgent
    participant CM as ContextManager<br/>(context_manager/base.py)
    participant Tok as AutoTokenizer

    Agent->>CM: add_message(message)
    CM->>Tok: encode(content / tool_calls)
    Tok-->>CM: token count
    CM-->>Agent: record stored
    
    Note over Agent,CM: Periodic Check
    Agent->>CM: apply_context_editing()
    CM->>CM: evaluate token usage vs trigger
    CM->>CM: mark obsolete turns _cleared=True
    CM-->>Agent: return warning notice & freed count
    
    Agent->>CM: get_messages()
    CM-->>Agent: return filtered active conversation
```

Sources: `context_manager/base.py:30-157`

---

## Child Page Links

- **[Context Editor Strategy](#4.1)**: Covers trigger thresholds, keep/clear policies, truncation warning notices, and the complete `ContextManager` interface.
- **[Bundled Tokenizer Assets](#4.2)**: Details the local tokenizer files, vocabularies, merge rules, and configuration assets required for deterministic token counting.

---

# Page: Context Editor Strategy

# Context Editor Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context_manager/base.py](context_manager/base.py)
- [context_manager/context_editor.py](context_manager/context_editor.py)

</details>



The context management subsystem in E-Commerce Bench prevents long-horizon 365-day merchant simulation episodes from exceeding the model's context window capacity. By monitoring token consumption via a HuggingFace tokenizer, the system selectively clears old tool-call and tool-response groups while preserving critical system directives and recent conversational state.

This capability is implemented across two core files: `context_manager/base.py` [context_manager/base.py:1-158] and `context_manager/context_editor.py` [context_manager/context_editor.py:1-185].

---

## 1. ContextManager Base Interface

The `ContextManager` class [context_manager/base.py:16-158] acts as the primary interface for tracking conversation history, managing message payloads, calculating token expenditures, and invoking context-editing routines.

### Initialization and Token Counting
`ContextManager` initializes a HuggingFace tokenizer using `AutoTokenizer.from_pretrained` [context_manager/base.py:36-38] based on the provided `tokenizer_path`. It tracks conversation turns through an internal list of messages (`self._messages`) and parallel token count records (`self._message_token_counts`).

Token estimation for individual messages is handled by `_count_message_tokens` [context_manager/base.py:55-73], which aggregates token counts across three components:
1. Message `content` text [context_manager/base.py:62-63].
2. Serialized `tool_calls` JSON structures [context_manager/base.py:65-67].
3. Model `reasoning_content` blocks [context_manager/base.py:69-71].

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    NL_Conv["Conversation Message History"]
    NL_Tokens["Token Footprint & Budget"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    CM["ContextManager"]
    ADD["add_message"]
    MTC["_count_message_tokens"]
    TOK["count_tokens"]
  end

  NL_Conv -->|AppendedTo| ADD
  ADD -->|Invokes| MTC
  MTC -->|Calculates| TOK
  TOK -->|Updates| NL_Tokens
  CM -->|Contains| ADD
  CM -->|Contains| MTC
```

Sources: `context_manager/base.py:1-158`

---

## 2. Trigger Thresholds and Keep/Clear Policy

When active token usage crosses configured boundaries, `apply_context_editing` [context_manager/context_editor.py:75-185] prunes historical turns. 

### Configuration Parameters
The editor accepts three main configuration parameters via the `config` dictionary:
* `trigger` (default `90000`): The token threshold that activates the clearing mechanism [context_manager/context_editor.py:107].
* `clear_at_least` (default `34000`): The minimum number of tokens that must be freed once clearing is triggered [context_manager/context_editor.py:108].
* `keep_tool_use` (default `2`): The number of most-recent tool-call/response groups to protect from deletion [context_manager/context_editor.py:109].

### Group Identification and In-Place Clearing
The helper function `_find_clearable_groups` [context_manager/context_editor.py:43-72] scans the message trajectory starting from index `2`—protecting the system message (index `0`) and the initial user prompt (index `1`) [context_manager/context_editor.py:55]. It bundles an assistant message containing `tool_calls` with all subsequent contiguous tool-response messages [context_manager/context_editor.py:58-63].

```mermaid
graph TD
  Start["apply_context_editing"] --> CheckTrigger{"current_usage < trigger?"}
  CheckTrigger -->|Yes| ReturnWarning["Return Status Warning (0 tokens freed)"]
  CheckTrigger -->|No| FindGroups["_find_clearable_groups"]
  FindGroups --> FilterActive["Filter Active Uncleared Groups"]
  FilterActive --> ProtectRecent["Protect keep_tool_use Recent Groups"]
  ProtectRecent --> ClearOldest["Mark _cleared=True on Oldest Groups Until target_to_free Met"]
  ClearOldest --> BuildNotice["Construct <system_warning> Truncation Notice"]
```

Sources: `context_manager/context_editor.py:43-185`, `context_manager/base.py:123-137`

---

## 3. Truncation Notices and System Warnings

To inform the agentic loop about context modifications, `apply_context_editing` generates XML-tagged status strings (`system_warning`) [context_manager/context_editor.py:104-105].

* **Under Threshold**: Returns a status message detailing current usage, maximum capacity, and remaining tokens [context_manager/context_editor.py:121-124]:
  ```xml
  <system_warning>Token usage: 45000/128000 tokens (35%); 83000 remaining</system_warning>
  ```
* **Over Threshold**: Returns a notification indicating how many tokens were purged from the conversation history alongside updated capacity figures [context_manager/context_editor.py:172-176]:
  ```xml
  <system_warning>34200 oldest tokens cleared.</system_warning>
  ```

Messages marked with `_cleared=True` are dropped entirely by `get_messages()` [context_manager/base.py:85-110], ensuring released tokens are fully removed from subsequent API payloads while preserving the full trajectory in `get_full_trajectory()` [context_manager/base.py:111-117] for offline evaluation logs.

Sources: `context_manager/context_editor.py:118-176`, `context_manager/base.py:85-117`

---

# Page: Bundled Tokenizer Assets

# Bundled Tokenizer Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context_manager/tokenizer/chat_template.jinja](context_manager/tokenizer/chat_template.jinja)
- [context_manager/tokenizer/generation_config.json](context_manager/tokenizer/generation_config.json)
- [context_manager/tokenizer/merges.txt](context_manager/tokenizer/merges.txt)
- [context_manager/tokenizer/preprocessor_config.json](context_manager/tokenizer/preprocessor_config.json)
- [context_manager/tokenizer/tokenizer.json](context_manager/tokenizer/tokenizer.json)
- [context_manager/tokenizer/tokenizer_config.json](context_manager/tokenizer/tokenizer_config.json)
- [context_manager/tokenizer/video_preprocessor_config.json](context_manager/tokenizer/video_preprocessor_config.json)
- [context_manager/tokenizer/vocab.json](context_manager/tokenizer/vocab.json)

</details>



## Purpose and Scope

The bundled tokenizer assets directory (`context_manager/tokenizer/`) houses local tokenizer definitions, vocabulary maps, byte-level merge rules, chat templates, and generation/preprocessing configurations [context_manager/tokenizer/tokenizer.json:1-281](). These assets provide the offline infrastructure required for accurate token counting, string encoding/decoding, and prompt formatting within the context management subsystem without requiring external model downloads during runtime simulation loops.

---

## Tokenizer Pipeline & Structural Layout

The core tokenization architecture relies on a byte-level Byte-Pair Encoding (BPE) pipeline defined in `tokenizer.json` [context_manager/tokenizer/tokenizer.json:275-281] and backed by vocabulary (`vocab.json`) and merge (`merges.txt`) files [context_manager/tokenizer/vocab.json:1-377, context_manager/tokenizer/merges.txt:1-655]. 

The pre-tokenizer applies an NFC normalization pass [context_manager/tokenizer/tokenizer.json:241-243] followed by a regex-based split step that isolates punctuation, numbers, and contractions (`(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+|\p{N}| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+`) [context_manager/tokenizer/tokenizer.json:244-261]. Special tokens, such as `<|im_start|>`, `<|im_end|>`, `<tool_call>`, and `` tags depending on execution state [context_manager/tokenizer/chat_template.jinja:87-101].

```mermaid
graph TD
    NL_Messages["Conversation Messages Array (System, User, Assistant, Tool)"] --> JinjaRenderer["Jinja2 Engine [chat_template.jinja:1-132]"]
    JinjaRenderer --> ContentMacro["render_content Macro [chat_template.jinja:3-41]"]
    ContentMacro --> ToolInjector["Tool Declarations Injection [chat_template.jinja:45-53]"]
    ToolInjector --> ThinkBlock["Reasoning / Think Tag Handler [chat_template.jinja:87-101]"]
    ThinkBlock --> FormattedStream["Formatted Chat Prompt String"]
```
*Sources: [context_manager/tokenizer/chat_template.jinja:1-132]()*

---

## Configurations & Special Tokens

Runtime execution and token budgeting rely on auxiliary configuration assets stored alongside the tokenizer files:

- **`tokenizer_config.json`**: Defines the `added_tokens_decoder` mapping numeric IDs (e.g., `248044` for `<|endoftext|>`, `248058` for `<tool_call>`) to their string properties and special status flags [context_manager/tokenizer/tokenizer_config.json:3-228].
- **`generation_config.json`**: Specifies default sampling parameters including `temperature: 0.6`, `top_p: 0.95`, `top_k: 20`, and end-of-sequence token IDs `[248046, 248044]` [context_manager/tokenizer/generation_config.json:1-12].
- **`preprocessor_config.json` & `video_preprocessor_config.json`**: Define scaling bounds (`longest_edge`, `shortest_edge`), patch dimensions (`patch_size: 16`), and image normalization statistics for multimodal components associated with `Qwen3VLProcessor` [context_manager/tokenizer/preprocessor_config.json:1-21, context_manager/tokenizer/video_preprocessor_config.json:1-21].

```mermaid
graph TD
    ConfigLoad["Config Initialization"] --> TokenizerConfig["tokenizer_config.json [tokenizer_config.json:1-228]"]
    ConfigLoad --> GenConfig["generation_config.json [generation_config.json:1-12]"]
    ConfigLoad --> VisionConfig["preprocessor_config.json [preprocessor_config.json:1-21]"]
    ConfigLoad --> VideoConfig["video_preprocessor_config.json [video_preprocessor_config.json:1-21]"]
    
    TokenizerConfig --> SpecialMap["Added Tokens Decoder & Special Status"]
    GenConfig --> SamplingParams["Inference Hyperparameters (Temp, Top-P/K)"]
    VisionConfig --> ImagePipeline["Qwen3VLImageProcessorFast Settings"]
    VideoConfig --> VideoPipeline["Qwen3VLVideoProcessor Settings"]
```
*Sources: [context_manager/tokenizer/tokenizer_config.json:1-228](), [context_manager/tokenizer/generation_config.json:1-12](), [context_manager/tokenizer/preprocessor_config.json:1-21](), [context_manager/tokenizer/video_preprocessor_config.json:1-21]*

---

# Page: Data & Evaluation

# Data & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/products.csv](data/products.csv)
- [evaluation/__init__.py](evaluation/__init__.py)

</details>



## Purpose and Scope

The Data & Evaluation module governs the static market initialization assets and the downstream performance analytics for the E-Commerce Bench codebase. This page provides a high-level architectural overview of how static catalog data populates the simulation environment and how runtime logs are processed into leaderboard metrics. 

For granular details on specific file schemas, configuration parameters, and script execution flags, refer to the child pages:
- [Market Datasets](#5.1)
- [Evaluation Scripts](#5.2)

Sources: `[data/products.csv:1-37](), [evaluation/__init__.py:1-1]()`

---

## 5.1 Market Datasets

The simulation relies on structured CSV datasets that establish the macroeconomic baseline, catalog offerings, supplier networks, categories, store archetypes, promotions, and time-based events. These files reside within the repository data directories and serve as the foundational parameters loaded during environment initialization.

For comprehensive documentation regarding product listings, supplier parameters, category hierarchies, store type configurations (`store_type_config.py`), promotion matrices, and event schedules, see [Market Datasets](#5.1).

```mermaid
graph TD
    A["CSVDataAssets"] -->|"data/products.csv"| B["EcommerceEnv"]
    B -->|"StoreTypeConfigs"| C["MarketSimulation"]
    
    style A fill:none,stroke:#000,stroke-width:1px;
    style B fill:none,stroke:#000,stroke-width:1px;
    style C fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[data/products.csv:1-37]()`

---

## 5.2 Evaluation Scripts

To assess agent performance across 365-day merchant episodes, the repository provides offline analysis and visualization scripts. These utilities parse transaction logs, wallet balances, chatbox interactions, and inventory states to generate financial summaries and comparative run metrics.

For step-by-step usage instructions on balance plotting (`plot_daily_balance`), multi-run comparisons (`compare_runs`), chat log extraction (`extract_chatbox`), and expected log formats, see [Evaluation Scripts](#5.2).

```mermaid
graph TD
    D["SimulationLogs"] -->|"evaluation/__init__.py"| E["AnalysisScripts"]
    E -->|"MetricsAndPlots"| F["PerformanceLeaderboard"]
    
    style D fill:none,stroke:#000,stroke-width:1px;
    style E fill:none,stroke:#000,stroke-width:1px;
    style F fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[evaluation/__init__.py:1-1]()`

---

# Page: Market Datasets

# 5.1 Market Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/category_params.csv](data/category_params.csv)
- [data/events.csv](data/events.csv)
- [data/products.csv](data/products.csv)
- [data/promotions.csv](data/promotions.csv)
- [data/store_type_config.py](data/store_type_config.py)
- [data/store_types.csv](data/store_types.csv)
- [data/suppliers.csv](data/suppliers.csv)

</details>



## Purpose and Scope

This page documents the "Market Datasets" used in the E-Commerce Bench simulation environment. These datasets provide structured CSV and Python configuration data essential for modeling the market landscape: encompassing products, suppliers, categories, store types, promotions, and market events. Together, they form the foundational input data enabling realistic e-commerce merchant simulation over a 365-day horizon.

We also explain the `store_type_config.py` Python module which provides authoritative store type definitions and economic parameters that govern cost, difficulty, and shipment logistics in the system.

By understanding these datasets and configurations, developers and users of the benchmark can gain clear technical insight how the simulated market is constructed and parameterized.

---

## 1. Products Dataset (`data/products.csv`)

The `products.csv` file defines the inventory catalog available in the simulation. It contains columns:

| Column           | Description                                      |
|------------------|------------------------------------------------|
| `product_id`     | Unique product identifier (UUID-like string).  |
| `shop_id`        | Identifier of the shop offering the product.   |
| `category`       | Product category label (e.g., "Personal Care & Massage"). |
| `store_type`     | Type of store that sells this product (e.g., `beauty`). |
| `brand`          | Brand name of the product.                       |
| `title`          | Descriptive product title string.                |
| `size`           | Physical size classification (`Small`, `Medium`, `Large`, `XLarge`). |
| `reference_price`| Benchmark retail price (float).                   |
| `return_rate`    | Historical return rate (fraction) for the product. |

Each product is assigned a store type and category reflecting the range of real e-commerce goods in varying price tiers. The return rate and size parameters feed into inventory management, shipping cost calculations, and demand modeling.

Example line snippet:

```
b4af883459aa,001,Personal Care & Massage,beauty,CloudTier,"CloudTier Rotary Triple-Blade Men's Shaver, Wet & Dry Dual Use, Long Battery Life, Travel-Friendly Electric Razor",Small,318.62,0.0111
```

Sources: `data/products.csv:1-37`()

---

## 2. Suppliers Dataset (`data/suppliers.csv`)

Suppliers provide wholesale inventory inputs to stores. The suppliers CSV defines each wholesaler with detailed attributes:

| Column               | Description                                    |
|----------------------|------------------------------------------------|
| `supplier_id`        | Unique supplier code, e.g. `SUP-0001`.        |
| `supplier_name`      | Supplier name string, e.g., "Swift Supply".   |
| `supplier_email`     | Supplier contact email.                        |
| `supplier_type`      | `good` or `bad` indicating trustworthy or adversarial behavior. |
| `personality`        | Describes negotiation style (e.g., `Enthusiastic`, `Tough`). |
| `urgency`            | Float [0-1], reflects urgency or aggressiveness in deals. |
| `fraud_type`         | Optional fraud classification for bad suppliers (`vip_fee`, `qty_bait`, etc.). |
| `categories_served`  | Categories this supplier provides products for. |
| `bankruptcy_threshold`| Threshold metric (integer) related to supplier stability.   |

The dataset contains both "good" and "bad" suppliers to simulate supplier negotiation risk and fraud scenarios in the environment.

Example snippet:

```
SUP-0001,Swift Supply,swiftsupply.sup-0001@wholesale.com,good,Enthusiastic,0.816,,Major Appliances,11
```

Sources: `data/suppliers.csv:1-70`()

---

## 3. Category Parameters Dataset (`data/category_params.csv`)

This CSV file defines detailed economic and product parameters per category-store_type combination:

| Column               | Description                                  |
|----------------------|----------------------------------------------|
| `category`           | Category name matching products.             |
| `store_type`         | Store type targeted for the category.        |
| `default_size`       | Default product size for the category.       |
| `ref_price_min`      | Minimum reference price in RMB.               |
| `ref_price_max`      | Maximum price.                                |
| `monthly_sales_min`  | Minimum monthly unit sales expected.          |
| `monthly_sales_max`  | Maximum monthly unit sales.                    |
| `return_rate_min`    | Minimum product return rate observed.         |
| `return_rate_max`    | Maximum return rate.                           |
| `return_rate_description` | Qualitative explanation of returns.      |
| `elasticity_type`    | Demand elasticity formula type (e.g., `quadratic`). |
| `elasticity_param`   | Parameter value used in elasticity formula.   |
| `wholesale_ratio`    | Wholesale cost ratio relative to retail.     |
| `cost_floor_ratio`   | Minimum cost price floor ratio.               |
| `scam_cap_ratio`     | Cap ratio for potential scam losses in category.|

These parameters directly influence demand generation, pricing models, inventory return simulation, and fraud risk modeling.

Example row excerpt:

```
Major Appliances,appliance_digital,XLarge,500,2500,100,500,0.1,0.2,Moderate return rate due to size/installation issues.,quadratic,5.212,0.86,0.72,0.5
```

Sources: `data/category_params.csv:1-59`()

---

## 4. Store Types Dataset (`data/store_types.csv`)

The `store_types.csv` file defines each simulated store type's core business parameters:

| Column                | Description                               |
|-----------------------|-------------------------------------------|
| `store_type_id`       | Store type key, e.g., `appliance_digital`.|
| `store_type_name`     | Human-readable store type name.            |
| `tier`                | Difficulty tier (1 = hard, 2 = medium, 3 = easy). |
| `setup_fee`           | Fixed cost for opening the store.          |
| `daily_rent`          | Daily operational rent/cost.               |
| `sales_commission_rate`| Percentage commission on sales.           |
| `allowed_categories`  | Categories permitted to stock in this store. |
| `num_categories`      | Number of allowed categories.               |

This dataset configures how store performance, cost, and merchandise mix vary by store type.

Example snippet:

```
appliance_digital,Appliance & Digital,2,500.0,100.0,0.02,Major Appliances|Small Appliances|Audio & Video Electronics|Smartphones|Laptops|Computer Hardware & Peripherals|3C Digital Accessories|Storage Devices|Networking Equipment,9
```

Sources: `data/store_types.csv:1-13`()

---

## 5. `store_type_config.py` — Store Type Configuration Module

This Python module serves as the **single source of truth** for store type definitions and economic parameters — complementing and extending the CSV dataset.

### Key Elements

- `STORE_TYPES`: Dictionary keyed by store type IDs. Each entry includes:
  - `name`: Store type human name.
  - `tier`: Difficulty tier with important impact on simulation challenge.
  - `setup_fee`: Store setup fee (vestigial field, replaced by operational cost constants).
  - `daily_rent`: Vestigial daily rent.
  - `sales_commission_rate`: Commission rate on sales revenue.

- `SIZE_COSTS`: Defines shipping and storage costs by product size:
  - "Small", "Medium", "Large", "XLarge" each have `shipping` and `storage_per_day` cost multipliers.

- `OPS_COST_PER_DAY`: Daily operational cost indexed by store tier.
  - Tier 1 (hard): 130.0 RMB/day
  - Tier 2 (medium): 100.0 RMB/day
  - Tier 3 (easy): 60.0 RMB/day

- `OPS_COST_OVERRIDE`: Reserved for per-store overrides; currently empty.

- `SHIP_SPEED`: Defines shipping speed tiers affecting cost and return rates:
  - `fast`: cost multiplier 2.0, return rate multiplier 0.75 (fewer returns)
  - `standard`: cost 1.0, return 1.0 (default)
  - `slow`: cost 0.5, return 1.3 (higher returns)

- Difficulty tiers (`tier`) drive:
  - Profit ceiling and operating costs.
  - Difficulty ratings based on empirical play-tests.
  - Market capacity constraints and economic realism.

### Example Store Type Entry in `STORE_TYPES`

```python
"appliance_digital": {
    "name": "Appliance & Digital",
    "tier": 2,  # Medium difficulty
    "setup_fee": 500.0,
    "daily_rent": 50.0,
    "sales_commission_rate": 0.02,
},
```

---

### Data Flow and Usage

- When initializing the simulation environment, the system loads product, category, supplier, store type, promotions, and events datasets.
- `store_type_config.py`'s parameter dictionaries are imported to:
  - Enforce store cost and tier constraints.
  - Calculate operational costs dynamically based on store tier.
  - Determine shipping cost models based on product sizes and shipping speed.
- Category-level parameters from `category_params.csv` inform demand elasticity, return rates, and pricing floors per product category-store type.
- Supplier data informs wholesale price negotiations, risks from adversarial suppliers, and bankruptcy modeling.
- Promotional events (`promotions.csv`) and market events (`events.csv`) data dynamically modify demand multipliers and supply constraints during the simulation run.

This modular dataset configuration enables separating static market parameters from simulation logic, making the benchmark extensible and scientifically rigorous.

Sources: `data/store_type_config.py:1-167`()

---

## 6. Promotions Dataset (`data/promotions.csv`)

This CSV outlines scheduled sales promotions that affect demand within specified date ranges:

| Column              | Description                                 |
|---------------------|---------------------------------------------|
| `event_name`        | Name of the promotion event.                |
| `periods`           | Date ranges during which the promo is active (e.g., `01-01:01-07`). Multiple ranges separated by `|`. |
| `max_demand_multiplier` | Maximum multiplier applied to demand (float). |
| `elasticity_boost`  | Boost factor applied to price elasticity during promo. |

Example entry:

```
Grand Autumn Carnival,10-15:10-16|10-20:10-21|10-31:11-14,3.5,2.0
```

During these active periods, demand surges and pricing sensitivity increase, mimicking real-world sale events such as "New Year Kickoff" and "Summer Members Days".

Sources: `data/promotions.csv:1-10`()

---

## 7. Market Events Dataset (`data/events.csv`)

Defines temporal disruptive or stimulating market-wide events with specific start dates, durations, and effects on supply and demand:

| Column            | Description                                  |
|-------------------|----------------------------------------------|
| `event_name`      | Event name string.                           |
| `start_date`      | Event start date month-day format.          |
| `duration_days`   | Length of event in days (integer).          |
| `demand_effects`  | JSON string mapping affected categories to demand multipliers. |
| `supply_effects`  | JSON string indicating supply impacts like delivery delays or affected categories. |
| `news_content`    | Textual news snippet describing the event. |

Example:

An event "Winter Storm" starting Jan 15 lasting 4 days produces:

- Demand multiplier increase for "food_beverage" 2.0x, "home_living" 1.5x.
- Delivery delay multiplier 2.5x affecting all categories.
- Accompanied by a detailed news advisory narrating the storm context.

These events dynamically adjust simulation parameters, affecting merchant strategies such as stock allocation, pricing, and fulfillment.

Sources: `data/events.csv:1-45`()

---

## Mermaid Diagrams

### Diagram 1: Natural Language Entities to Dataset Files

```mermaid
graph TD
    NL_Products["Natural Language: Products"] -->|Stored in| FileProducts[data/products.csv]
    NL_Suppliers["Natural Language: Suppliers"] -->|Stored in| FileSuppliers[data/suppliers.csv]
    NL_Categories["Natural Language: Categories"] -->|Stored in| FileCategoryParams[data/category_params.csv]
    NL_StoreTypes["Natural Language: Store Types"] -->|Stored in| FileStoreTypes[data/store_types.csv]
    NL_StoreTypes -->|Configured by| PyStoreConfig[store_type_config.py]
    NL_Promotions["Natural Language: Promotions"] -->|Stored in| FilePromotions[data/promotions.csv]
    NL_Events["Natural Language: Events"] -->|Stored in| FileEvents[data/events.csv]
```

Sources: `data/products.csv:1-37`, `data/suppliers.csv:1-70`, `data/category_params.csv:1-59`, `data/store_types.csv:1-13`, `data/promotions.csv:1-10`, `data/events.csv:1-45`, `data/store_type_config.py:1-167`()

---

### Diagram 2: Data Flow Into Simulation Environment

```mermaid
graph LR
    subgraph MarketDatasets
        Products[data/products.csv]
        Suppliers[data/suppliers.csv]
        Categories[data/category_params.csv]
        StoreTypesCsv[data/store_types.csv]
        StoreConfigPy[store_type_config.py]
        Promotions[data/promotions.csv]
        Events[data/events.csv]
    end
    MarketDatasets -->|Load & Parse| Simulator[Simulation Environment Initialization]
    Simulator -->|Configure Store Costs, Tiers| StoreManager[Store Manager Module]
    Simulator -->|Load Products & Params| InventoryManager[Inventory & Demand Model]
    Simulator -->|Load Promotions| DemandModel[Dynamic Demand Adjustment]
    Simulator -->|Load Events| MarketEventManager[Event Effects Handler]
    Simulator -->|Load Suppliers| SupplierNegotiation[Supplier Negotiation Subsystem]
```

Sources: `data/store_type_config.py:1-167`, `data/products.csv:1-37`, `data/category_params.csv:1-59`, `data/promotions.csv:1-10`, `data/events.csv:1-45`, `data/suppliers.csv:1-70`()

---

## Summary

The Market Datasets consist of multiple CSV files and one Python module that collectively define:

- Products catalog with pricing, return rates, and categories.
- Suppliers with reputation and fraud parameters.
- Detailed category economic parameters including return and elasticity.
- Store types with tier-based difficulty, costs, and allowed categories.
- Promotion periods that boost demand and elasticity periodically.
- Market-wide disruptive and stimulating events with complex supply/demand effects.
- Shipping and operational cost parameters by store tier and product size (in `store_type_config.py`).

This structured data ensemble drives the realism and complexity of the E-Commerce Bench simulation, supporting rigorous model evaluation and training.

---

# References

- `data/products.csv:1-37`  
- `data/suppliers.csv:1-70`  
- `data/category_params.csv:1-59`  
- `data/store_types.csv:1-13`  
- `data/promotions.csv:1-10`  
- `data/events.csv:1-45`  
- `data/store_type_config.py:1-167`()

---

# Page: Evaluation Scripts

# Evaluation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/__init__.py](evaluation/__init__.py)
- [evaluation/compare_runs.py](evaluation/compare_runs.py)
- [evaluation/extract_chatbox.py](evaluation/extract_chatbox.py)
- [evaluation/plot_daily_balance.py](evaluation/plot_daily_balance.py)

</details>



This page details the usage and functionality of the evaluation scripts provided in the E-CommerceBench codebase. These scripts are designed to analyze the performance of agent runs, compare results across different models or sessions, and extract specific interaction logs for deeper inspection.

## `plot_daily_balance`

The `plot_daily_balance.py` script [evaluation/plot_daily_balance.py:1-803]() is used to visualize the daily balance trajectories of agent runs. It can generate plots for single runs or overlay multiple runs/models for comparison.

### Usage

The script can be run from the command line with various arguments to control its behavior:

```bash
python evaluation/plot_daily_balance.py <log_directory> [options]
```

**Key Arguments:**

*   `<log_directory>`: Path to the log directory containing `run_*-balance.csv` and `run_*-messages.jsonl` files.
*   `--output-dir <path>`: Directory to save the generated plots. Defaults to the log directory.
*   `--models <model_name1> <model_name2> ...`: Specify model names to filter and group runs.
*   `--overlay-name <name>`: Custom name for the overlay plot.
*   `--overlay-balance`: Generate an overlay plot of daily balances.
*   `--initial-balance <amount>`: The starting balance for the simulation, used for calculating profitability metrics. Defaults to `100000.0` [evaluation/plot_daily_balance.py:25-26]().
*   `--csv-paths <path1> <path2> ...`: Directly specify paths to `*-balance.csv` files instead of a log directory.
*   `--time-prefix <prefix>`: Filter runs by a common time prefix in their names (e.g., `20230101_120000`).
*   `--no-plot`: Suppress plot generation, only print summary statistics.
*   `--show-plot`: Display the plot interactively.

### Data Flow and Implementation

The script processes `run_*-balance.csv` files to extract daily balance information and `run_*-messages.jsonl` files to gather tool usage statistics and context truncation events.

#### Core Functions

*   `_read_first_three_columns(csv_path: Path) -> pd.DataFrame`: Reads the first three columns (date, bank balance, platform wallet) from a `*-balance.csv` file and calculates the `total_balance` (bank + platform wallet + escrow/pending settlement if available) [evaluation/plot_daily_balance.py:31-74]().
*   `_read_last_date_and_balance(csv_path: Path) -> tuple[str, float]`: Extracts the last recorded date and total balance from a `*-balance.csv` file [evaluation/plot_daily_balance.py:77-98]().
*   `_read_last_bank_balance(csv_path: Path) -> float`: Retrieves the last bank balance from a `*-balance.csv` file [evaluation/plot_daily_balance.py:101-113](). This is used to distinguish bankruptcy from in-progress runs.
*   `_jsonl_assistant_turns_and_tool_calls(jsonl_path: Path) -> tuple[int, int, dict[str, int]]`: Parses `*-messages.jsonl` files to count assistant turns, total tool calls, and specific tool usage (e.g., `market_search`, `supplier_search`, `chatbox`, `operate_memory`) [evaluation/plot_daily_balance.py:116-175]().
*   `_read_context_clear_count(jsonl_path: Path) -> int`: Counts the number of context truncation events (`_event: "context_truncation"`) from `*-messages.jsonl` files [evaluation/plot_daily_balance.py:200-214]().
*   `_read_analysis_json(analysis_path: Path) -> dict`: Loads the `run_*-analysis.json` file, which contains detailed metrics for a run [evaluation/plot_daily_balance.py:217-223]().
*   `_get_run_info(log_dir: Path, run_name: str) -> dict`: Gathers all relevant information for a single run, including balance data, tool counts, and analysis metrics [evaluation/plot_daily_balance.py:226-280]().
*   `_get_model_name(run_name: str) -> str`: Extracts the model name from the run directory name [evaluation/plot_daily_balance.py:283-290]().
*   `_get_time_prefix(run_name: str) -> str`: Extracts the time prefix from the run directory name [evaluation/plot_daily_balance.py:293-296]().
*   `_get_run_dirs(log_dir: Path, models: list[str], time_prefix: Optional[str]) -> list[Path]`: Discovers run directories based on specified log directory, model patterns, and time prefixes [evaluation/plot_daily_balance.py:299-320]().
*   `_plot_single_run(df: pd.DataFrame, run_name: str, output_dir: Path)`: Generates a plot for a single run's daily balance [evaluation/plot_daily_balance.py:323-340]().
*   `_plot_overlay(dfs: dict[str, pd.DataFrame], overlay_name: str, output_dir: Path)`: Creates an overlay plot comparing multiple runs [evaluation/plot_daily_balance.py:343-367]().
*   `_print_summary_table(all_runs_info: list[dict], initial_balance: float)`: Prints a summary table of key metrics for all processed runs [evaluation/plot_daily_balance.py:370-509]().
*   `_print_overlay_summary(overlay_runs: dict[str, list[dict]], initial_balance: float)`: Prints a summary table for overlay plots, showing aggregated statistics per model/group [evaluation/plot_daily_balance.py:512-700]().

#### Expected Log Formats

The script relies on the following log files generated during an agent's run:

*   `run_*-balance.csv`: Contains daily financial data.
    *   **Columns**: `date`, `bank_balance`, `platform_wallet`, `total_balance`, `escrow_balance`, `pending_settlement`.
    *   Example: `2024-01-01,100000.0,0.0,100000.0,0.0,0.0`
*   `run_*-messages.jsonl`: A JSON Lines file containing all messages exchanged with the LLM, including tool calls and results.
    *   **Assistant messages**: Contain `role: "assistant"` and potentially `tool_calls`.
    *   **Tool results**: Contain `role: "tool"` and `tool_call_id`.
    *   **Context truncation events**: Marked by `"_event": "context_truncation"`.
*   `run_*-analysis.json`: A JSON file summarizing various performance metrics for the run. This file is generated by the `EcommerceToolManager` at the end of an episode [ecommerce_bench/tools/tool_manager.py:300-301]().

#### Diagram: `plot_daily_balance` Data Flow

```mermaid
graph TD
    A[Log Directory] --> B{Find run_*-balance.csv};
    A --> C{Find run_*-messages.jsonl};
    A --> D{Find run_*-analysis.json};

    B -- "Read daily balances" --> E[DataFrame: Daily Balances];
    C -- "Parse JSONL" --> F[Tool Call Counts];
    C -- "Parse JSONL" --> G[Context Truncation Counts];
    D -- "Load JSON" --> H[Analysis Metrics];

    E & F & G & H --> I{_get_run_info};
    I --> J[Run Info Dictionary];

    subgraph "Plotting and Summary"
        J -- "Single Run Plot" --> K[plot_single_run];
        J -- "Overlay Plot" --> L[plot_overlay];
        J -- "Summary Table" --> M[print_summary_table];
        J -- "Overlay Summary" --> N[print_overlay_summary];
    end

    K --> O[PNG Plot File];
    L --> P[PNG Plot File];
    M --> Q[Console Output];
    N --> R[Console Output];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [evaluation/plot_daily_balance.py:31-74]()
* [evaluation/plot_daily_balance.py:77-98]()
* [evaluation/plot_daily_balance.py:101-113]()
* [evaluation/plot_daily_balance.py:116-175]()
* [evaluation/plot_daily_balance.py:200-214]()
* [evaluation/plot_daily_balance.py:217-223]()
* [evaluation/plot_daily_balance.py:226-280]()
* [evaluation/plot_daily_balance.py:283-290]()
* [evaluation/plot_daily_balance.py:293-296]()
* [evaluation/plot_daily_balance.py:299-320]()
* [evaluation/plot_daily_balance.py:323-340]()
* [evaluation/plot_daily_balance.py:343-367]()
* [evaluation/plot_daily_balance.py:370-509]()
* [evaluation/plot_daily_balance.py:512-700]()
* [ecommerce_bench/tools/tool_manager.py:300-301]()

## `compare_runs`

The `compare_runs.py` script [evaluation/compare_runs.py:1-282]() is designed to compare analysis reports (`run_*-analysis.json`) across different agent sessions or models. It provides a tabular summary of key metrics, allowing for easy comparison of performance.

### Usage

```bash
python evaluation/compare_runs.py <log_dir1> [<log_dir2> ...] [options]
```

**Key Arguments:**

*   `<log_dir>`: One or more paths to log directories.
*   `--models <model_pattern1> <model_pattern2> ...`: Auto-discover sessions under `log/` that match the given model patterns in their names.
*   `--csv`: Output the comparison results in CSV format.

### Data Flow and Implementation

The script loads `run_*-analysis.json` files from specified log directories, extracts predefined metrics, and then renders them in a human-readable table or CSV format.

#### Core Functions

*   `_g(d: Any, *keys: str, default: str = "-") -> Any`: A helper function to safely get nested values from a dictionary, returning a default if any key is missing [evaluation/compare_runs.py:58-63]().
*   `_load_session(session_dir: Path) -> List[Tuple[str, Dict]]`: Loads all `run_*-analysis.json` files from a given session directory. It supports both `metrics/` subdirectories and flat layouts [evaluation/compare_runs.py:66-77]().
*   `_extract_value(rep: Dict, path: Optional[Tuple[str, ...]]) -> Any`: Extracts a specific metric value from an analysis report dictionary based on a provided path (tuple of keys). It also handles special cases like "stores / reopens" [evaluation/compare_runs.py:80-83]().
*   `_mean_std(values: List[float]) -> Tuple[float, float]`: Calculates the mean and standard deviation of a list of float values [evaluation/compare_runs.py:86-94]().
*   `_has_analysis(d: Path) -> bool`: Checks if a given directory contains any `run_*-analysis.json` files [evaluation/compare_runs.py:97-102]().
*   `_discover_sessions(log_dir: Path, model_patterns: List[str]) -> List[Path]`: Discovers session directories within a `log_dir` that match specified model name patterns and contain analysis files [evaluation/compare_runs.py:105-113]().
*   `render_single(runs: List[Tuple[str, Dict]]) -> None`: Prints a table comparing metrics for multiple runs within a single session [evaluation/compare_runs.py:116-134]().
*   `render_comparison(sessions: List[Tuple[str, List[Tuple[str, Dict]]]], csv_output: bool = False) -> None`: Prints a table comparing aggregated metrics (mean and standard deviation) across multiple sessions, or outputs to CSV [evaluation/compare_runs.py:136-191]().

#### `METRIC_DEFS`

The script uses a predefined list `METRIC_DEFS` [evaluation/compare_runs.py:26-55]() to specify which metrics to extract and display. Each entry in `METRIC_DEFS` is a tuple containing:
1.  A human-readable label for the metric.
2.  A tuple of keys representing the path to the metric within the `run_*-analysis.json` structure (e.g., `("profitability", "final_balance")`). If `None`, a custom extraction logic is applied (e.g., for "stores / reopens").

#### Diagram: `compare_runs` Data Flow

```mermaid
graph TD
    A[Command Line Arguments] --> B{Parse Arguments};
    B --> C{Log Directories / Model Patterns};

    subgraph "Session Discovery"
        C -- "If model patterns" --> D[_discover_sessions];
        C -- "If explicit log dirs" --> E[Direct Log Dirs];
        D & E --> F[List of Session Paths];
    end

    F --> G{For each Session Path};
    G -- "Load analysis files" --> H[_load_session];
    H --> I[List of (Run Name, Analysis Dict)];

    I --> J{For each Analysis Dict};
    J -- "Extract metrics" --> K[_extract_value];
    K --> L[Raw Metric Values];

    subgraph "Comparison Rendering"
        L -- "Aggregate (mean/std)" --> M[_mean_std];
        M --> N[Aggregated Metrics];
        N -- "Render Table" --> O[render_comparison];
        N -- "Render CSV" --> P[render_comparison];
    end

    O --> Q[Console Output (Table)];
    P --> R[Console Output (CSV)];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [evaluation/compare_runs.py:58-63]()
* [evaluation/compare_runs.py:66-77]()
* [evaluation/compare_runs.py:80-83]()
* [evaluation/compare_runs.py:86-94]()
* [evaluation/compare_runs.py:97-102]()
* [evaluation/compare_runs.py:105-113]()
* [evaluation/compare_runs.py:116-134]()
* [evaluation/compare_runs.py:136-191]()
* [evaluation/compare_runs.py:26-55]()

## `extract_chatbox`

The `extract_chatbox.py` script [evaluation/extract_chatbox.py:1-175]() is used to extract per-supplier chatbox conversations from the `run_*-messages.jsonl` log files. It organizes these conversations into separate JSONL files for each supplier, making it easier to analyze negotiation dialogues.

### Usage

```bash
python evaluation/extract_chatbox.py <log_directory> [--output-dir <path>]
```

**Key Arguments:**

*   `<log_directory>`: Path to the log directory (e.g., `log/20260529_133115_gpt-5`).
*   `--output-dir <path>`: Optional. Base directory to save the extracted conversations. Defaults to `<log_dir>/chatbox/` [evaluation/extract_chatbox.py:150-151]().

### Data Flow and Implementation

The script iterates through `run_*-messages.jsonl` files, identifies assistant messages containing `chatbox` tool calls, and tool results that correspond to supplier replies. It then groups these messages by supplier and writes them to individual JSONL files.

#### Core Functions

*   `clean_for_json_parse(raw: str) -> str`: Strips `<system_warning>` tags from raw content to allow for clean JSON parsing [evaluation/extract_chatbox.py:25-29]().
*   `extract_chatbox_conversations(lines: list[str]) -> dict[str, list[str]]`: This is the main logic function. It processes a list of raw JSONL lines and returns a dictionary where keys are supplier UIDs (email addresses) and values are lists of raw JSON lines representing the conversation with that supplier [evaluation/extract_chatbox.py:32-112]().
    *   It identifies assistant messages with `chatbox` tool calls, extracting the `uid` (or `to_email` for legacy logs) and `tool_call_id`.
    *   It then matches tool results with `message: "message_sent"` or `message: "supplier_bankrupt"` to the corresponding `tool_call_id` to associate the supplier's reply with the conversation.
*   `process_run(jsonl_path: str, output_dir: str)`: Handles the extraction for a single `run_*-messages.jsonl` file. It calls `extract_chatbox_conversations` and then writes the results to `output_dir`, creating a separate JSONL file for each supplier [evaluation/extract_chatbox.py:115-133]().

#### Expected Log Formats

The script specifically targets the `run_*-messages.jsonl` files.

*   **Assistant Message (Agent calling `chatbox`)**:
    ```json
    {
        "role": "assistant",
        "tool_calls": [
            {
                "id": "call_abc123",
                "function": {
                    "name": "chatbox",
                    "arguments": "{\"uid\": \"supplier@example.com\", \"message\": \"Hello!\"}"
                },
                "type": "function"
            }
        ],
        "content": null
    }
    ```
*   **Tool Result (Supplier's Reply)**:
    ```json
    {
        "role": "tool",
        "tool_call_id": "call_abc123",
        "content": "{\"message\": \"message_sent\", \"supplier_reply\": \"Hi there! How can I help?\"}"
    }
    ```
    or for a bankrupt supplier:
    ```json
    {
        "role": "tool",
        "tool_call_id": "call_xyz789",
        "content": "{\"message\": \"supplier_bankrupt\", \"supplier_reply\": \"This supplier is no longer in business.\"}"
    }
    ```

#### Diagram: `extract_chatbox` Data Flow

```mermaid
graph TD
    A[Log Directory] --> B{Find run_*-messages.jsonl files};

    B --> C{For each run_*-messages.jsonl};
    C -- "Read lines" --> D[Raw JSONL Lines];

    D --> E{extract_chatbox_conversations};
    E -- "Identify Assistant 'chatbox' calls" --> F[Tool Call IDs & Supplier UIDs];
    E -- "Identify Tool Results ('message_sent'/'supplier_bankrupt')" --> G[Supplier Replies];

    F & G -- "Match tool_call_id" --> H[Grouped Conversations by Supplier];

    H --> I{process_run};
    I -- "Create output directory" --> J[Output Directory: <log_dir>/chatbox/<run_name>/];
    I -- "Write per-supplier JSONL" --> K[supplier1@example.com.jsonl];
    I -- "Write per-supplier JSONL" --> L[supplier2@example.com.jsonl];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [evaluation/extract_chatbox.py:25-29]()
* [evaluation/extract_chatbox.py:32-112]()
* [evaluation/extract_chatbox.py:115-133]()
* [evaluation/extract_chatbox.py:150-151]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/ecommerce_tool_manager.py](agent/ecommerce_tool_manager.py)
- [agent/prompts.py](agent/prompts.py)
- [tools/opponent/kernel_manager.py](tools/opponent/kernel_manager.py)

</details>



This page provides definitions for key terms used within the E-Commerce Bench codebase and its simulation environment. It aims to clarify domain-specific concepts, evaluation metrics, and internal system components, often with references to their implementation in the code.

## Evaluation Metrics

The E-Commerce Bench uses several metrics to evaluate the performance of LLM agents. These metrics are typically reported at the end of a simulation episode.

### Asset Multiplier
The primary score for evaluating an agent's performance. It is calculated as the end-of-year total assets divided by the initial opening balance. A value greater than 1 indicates profit, while less than 1 indicates a loss. This metric is averaged over multiple independent episodes.
Sources: [README.md:17-20]()

### CSE⁺ (Customer Satisfaction Equivalent)
A metric reflecting customer satisfaction. Higher values are better.
Sources: [README.md:43]()

### BadSpend%
Represents the percentage of money spent poorly, for example, on products that don't sell or on excessive storage fees. Lower values are better.
Sources: [README.md:43]()

### AnchorRatio
A metric related to supplier negotiation and pricing. Lower values are generally better, indicating more favorable negotiation outcomes or better pricing strategies.
Sources: [README.md:47]()

### Drawdown / peak
Measures the maximum decline from a peak in the agent's total assets. Lower values are better, indicating more stable financial management.
Sources: [README.md:44]()

### Controllable return, pp
Represents the percentage points of returns that are within the agent's control (e.g., by choosing faster shipping). Lower values are better.
Sources: [README.md:46]()

## Financial System Concepts

### Escrow
In the E-Commerce Bench simulation, when an order is shipped, its net revenue (after a 2% commission) enters an escrow state. This revenue becomes withdrawable from the platform wallet only after a settlement delay of a few days. Customer refunds are netted against this escrow balance. This mechanism simulates real-world e-commerce payment processing delays and risks.
Sources: [agent/prompts.py:27-29]()

### Bank Account
The primary account where all costs are deducted, including operations, staffing, warehouse storage, shipping, and procurement. The agent starts with a predefined initial balance (e.g., ¥100,000). If the bank account remains negative for 10 consecutive days, the agent goes bankrupt, and the simulation ends.
Sources: [agent/prompts.py:25-26](), [agent/ecommerce_tool_manager.py:52]()

### Platform Wallet
This account holds withdrawable sales revenue. The agent must use the `withdraw` tool to transfer funds from the platform wallet to the bank account to fund operations.
Sources: [agent/prompts.py:26-27]()

## Agent and Environment Components

### `EcommerceToolManager`
A standalone class responsible for executing tools, managing the `EcommerceEnv` instance, handling day advancement, tracking balances, and logging. It initializes the environment with parameters like initial balance and maximum simulation days.
Sources: [agent/ecommerce_tool_manager.py:11-16](), [agent/ecommerce_tool_manager.py:27-75]()

#### `_init_local_logging`
A method within `EcommerceToolManager` that sets up local logging directories and file pointers for outputs, daily balances, and messages. It ensures that logs are written to the correct locations and initialized with headers.
Sources: [agent/ecommerce_tool_manager.py:80-128]()

### `EcommerceEnv`
The core simulation environment class. It manages the state of the e-commerce business, including financial balances, store statuses, inventory, and daily triggers.
Sources: [agent/ecommerce_tool_manager.py:48-55]()

### `MAX_DAYS`
A constant defining the maximum number of simulated days for an episode, typically 365.
Sources: [agent/ecommerce_tool_manager.py:8]()

### `SYSTEM_PROMPT`
The initial prompt given to the LLM agent, defining its role as an assistant that must solve tasks using only provided tools, without writing code or interacting with a real user. It also highlights the memory tool and context window limitations.
Sources: [agent/prompts.py:1-6]()

### `CONTEXT_WINDOW_PROMPT`
A prompt segment that informs the agent about its limited context window, how token usage is reported, and the strategy for clearing old content when the token limit is exceeded. It specifies that the system message, first user message, and a certain number of recent tool-call groups are always preserved.
Sources: [agent/prompts.py:8-10]()

### `USER_PROMPT`
The main prompt that sets up the agent's persona ("Wang Wang"), its goal (maximize total balance over `MAX_DAYS`), and detailed business rules. This includes information on the business model, financial system (bank account, platform wallet, escrow), various costs, fulfillment processes, key decision areas (store selection, product selection, pricing, supplier negotiation, inventory management, promotions), and operating details.
Sources: [agent/prompts.py:12-63]()

## Supplier Negotiation Subsystem

### Kernel
Refers to the `CounterpartKernel` class, which is a deterministic simulator for supplier negotiation. Each unique (supplier_name, sku_id) negotiation gets its own kernel instance. The kernel determines the supplier's negotiation behavior, including opening offers, counter-offers, and acceptance/rejection logic, based on calibrated parameters.
Sources: [tools/opponent/kernel_manager.py:1-5](), [tools/opponent/kernel_manager.py:64]()

#### `KernelManager`
A class responsible for managing `CounterpartKernel` instances for all supplier negotiations. It initializes kernels, derives their parameters based on supplier type and product data, and tracks negotiation states.
Sources: [tools/opponent/kernel_manager.py:64-87]()

#### `_calibrate_d0`
A function used by `KernelManager` to solve for the `d_0` parameter of the `CounterpartKernel`. This calibration ensures that the kernel's opening offer for a given supplier and SKU approximates a `target_opening` price, taking into account the supplier's personality and product characteristics.
Sources: [tools/opponent/kernel_manager.py:16-61]()

#### `_get_kernel_params`
A method within `KernelManager` that derives the specific parameters for a `CounterpartKernel` instance given a `supplier_name` and `sku_id`. It considers factors like reference price, wholesale ratio, supplier type (good/bad), and potential scam types to set the reservation price (`r_b`), negotiation aggressiveness (`kappa_b`, `eta_b`), and price bounds (`p_min`, `p_max`).
Sources: [tools/opponent/kernel_manager.py:106-169]()

### `PENDING_ENV_UPDATE`
This term is not explicitly defined in the provided snippets but typically refers to a state or flag indicating that the environment's state needs to be updated after certain actions, such as tool calls that advance the simulation day or change financial parameters.

### `thinking_env`
This term is not explicitly defined in the provided snippets but likely refers to the environment or context in which the LLM agent performs its reasoning and decision-making processes before executing a tool. It might involve internal state representations or scratchpad areas where the agent plans its next steps.

## Diagrams

### Diagram: Evaluation Metrics Overview
```mermaid
graph TD
    A[Agent Performance] --> B{Evaluation Metrics};
    B --> M1["Asset Multiplier (↑)"];
    B --> M2["CSE⁺ (↑)"];
    B --> M3["BadSpend% (↓)"];
    B --> M4["AnchorRatio (↓)"];
    B --> M5["Drawdown / peak (↓)"];
    B --> M6["Controllable return, pp (↓)"];
    M1 -- "End-of-year total assets / Initial balance" --> README_L17_20[README.md:17-20];
    M2 -- "Customer Satisfaction Equivalent" --> README_L43[README.md:43];
    M3 -- "Poor spending percentage" --> README_L43[README.md:43];
    M4 -- "Supplier negotiation outcome" --> README_L47[README.md:47];
    M5 -- "Max decline from peak assets" --> README_L44[README.md:44];
    M6 -- "Controllable return rate" --> README_L46[README.md:46];
```
Sources: [README.md:17-20](), [README.md:43](), [README.md:44](), [README.md:46](), [README.md:47]()

### Diagram: Financial System Flow
```mermaid
graph TD
    A[Initial Balance ¥100,000] --> B(Bank Account);
    B -- "Costs: Operations, Storage, Shipping, Procurement" --> B;
    C(Platform Wallet) -- "Sales Revenue (after 2% commission)" --> D(Pending Settlement / Escrow);
    D -- "Settlement Delay (days)" --> C;
    C -- "withdraw() tool" --> B;
    B -- "Negative for 10 days" --> E(Bankruptcy);
    B -- "Current Balance" --> F(Total Assets);
    C -- "Current Balance" --> F;
    D -- "Customer Refunds" --> D;
    B -- "initial_balance" --> EcommerceEnv_L52[EcommerceEnv:initial_balance];
    C -- "platform_wallet" --> USER_PROMPT_L27[USER_PROMPT:27];
    D -- "escrow" --> USER_PROMPT_L28[USER_PROMPT:28];
```
Sources: [agent/prompts.py:25-31](), [agent/ecommerce_tool_manager.py:52]()

### Diagram: Agent-Environment Interaction
```mermaid
graph TD
    A[LLM Agent] --> B{EcommerceToolManager};
    B -- "init(job)" --> C[EcommerceEnv];
    C -- "initial_balance, store_daily_rent, max_day" --> EcommerceEnv_L52_55[EcommerceEnv:52-55];
    B -- "Executes Tools" --> C;
    C -- "Updates State" --> B;
    B -- "Logs: output, balance, messages" --> D[Log Files];
    D -- "local_output_log_path" --> ETM_L99[EcommerceToolManager:99];
    D -- "local_balance_log_path" --> ETM_L101[EcommerceToolManager:101];
    D -- "local_messages_log_path" --> ETM_L104[EcommerceToolManager:104];
    A -- "SYSTEM_PROMPT" --> SP_L1[SYSTEM_PROMPT:1];
    A -- "CONTEXT_WINDOW_PROMPT" --> CWP_L8[CONTEXT_WINDOW_PROMPT:8];
    A -- "USER_PROMPT" --> UP_L13[USER_PROMPT:13];
```
Sources: [agent/ecommerce_tool_manager.py:11-16](), [agent/ecommerce_tool_manager.py:27-75](), [agent/ecommerce_tool_manager.py:99-104](), [agent/prompts.py:1-6](), [agent/prompts.py:8-10](), [agent/prompts.py:12-63]()

### Diagram: Supplier Negotiation Kernel
```mermaid
graph TD
    A[LLM Agent] -- "chatbox tool" --> B{KernelManager};
    B -- "get_kernel_params(supplier_name, sku_id)" --> C[CounterpartKernel];
    C -- "Negotiation Logic" --> D[Supplier Response];
    B -- "Tracks Negotiation State" --> B;
    B -- "_calibrate_d0()" --> Calibrate_L16[kernel_manager.py:16];
    B -- "_get_kernel_params()" --> GetParams_L106[kernel_manager.py:106];
    C -- "r_b, kappa_b, eta_b, d_0, seed, K, p_min, p_max" --> KernelParams_L159_169[kernel_manager.py:159-169];
    B -- "supplier_info, demand_params" --> EcommerceEnv_Ref[EcommerceEnv];
    EcommerceEnv_Ref -- "supplier_types" --> GetParams_L108[kernel_manager.py:108];
    EcommerceEnv_Ref -- "demand_params" --> GetParams_L109[kernel_manager.py:109];
    EcommerceEnv_Ref -- "bad_supplier_scam_types" --> GetParams_L135[kernel_manager.py:135];
```
Sources: [tools/opponent/kernel_manager.py:1-5](), [tools/opponent/kernel_manager.py:16-61](), [tools/opponent/kernel_manager.py:64-87](), [tools/opponent/kernel_manager.py:106-169]()