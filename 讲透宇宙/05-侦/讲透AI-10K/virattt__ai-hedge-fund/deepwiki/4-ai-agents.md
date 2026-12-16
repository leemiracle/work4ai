<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 4 AI Agents · fetched 2026-11-19 -->

# AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [src/agents/ben_graham.py](src/agents/ben_graham.py)
- [src/agents/bill_ackman.py](src/agents/bill_ackman.py)
- [src/agents/cathie_wood.py](src/agents/cathie_wood.py)
- [src/agents/charlie_munger.py](src/agents/charlie_munger.py)
- [src/agents/fundamentals.py](src/agents/fundamentals.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/risk_manager.py](src/agents/risk_manager.py)
- [src/agents/sentiment.py](src/agents/sentiment.py)
- [src/agents/technicals.py](src/agents/technicals.py)
- [src/agents/valuation.py](src/agents/valuation.py)
- [src/agents/warren_buffett.py](src/agents/warren_buffett.py)
- [src/utils/analysts.py](src/utils/analysts.py)

</details>



This page provides an overview of the AI agent system that powers the hedge fund's investment analysis and decision-making. The system employs multiple specialized agents that analyze stocks from different perspectives and generate trading signals. These agents fall into three categories: **Investment Philosophy Agents** (emulating famous investors), **Analytical Agents** (quantitative analysis), and **Decision Agents** (risk management and portfolio management).

All analyst agents share a common contract (`AgentState`) and output format (`analyst_signals`), enabling them to work together in a coordinated pipeline. The agents execute in parallel, with their outputs consumed by the Risk Management Agent and Portfolio Management Agent to produce final trading decisions.

Related pages:
- [Agent Configuration System](#4.1) — How agents are registered and loaded via `ANALYST_CONFIG`.
- [Analytical Agents](#4.2) — Quantitative analysis agents including technicals, fundamentals, and growth.
- [Investment Philosophy Agents](#4.3) — Famous investor persona agents (Buffett, Munger, Wood, etc.).
- [Risk Management Agent](#4.4) — Volatility-adjusted position sizing and correlation analysis.
- [Portfolio Management Agent](#4.5) — Final trading decision synthesis and signal aggregation.

---

## Agent System Architecture

The AI hedge fund employs a multi-agent architecture where specialized agents analyze stocks independently and in parallel. Each agent produces a trading signal (bullish/bearish/neutral) with confidence scores and detailed reasoning. The system currently has 18 agents registered in `ANALYST_CONFIG`.

**Diagram: Multi-Agent System Architecture**

```mermaid
graph TB
    subgraph "Input_Layer"
        TICKERS["Tickers + Date Range"]
        API_KEYS["API Keys"]
        PORTFOLIO["Portfolio State"]
    end
    
    subgraph "Agent_Execution_Layer"
        subgraph "Investment_Philosophy_Agents_(LLM-Driven)"
            WB["warren_buffett_agent"]
            BG["ben_graham_agent"]
            CW["cathie_wood_agent"]
            CM["charlie_munger_agent"]
            BA["bill_ackman_agent"]
            MB["michael_burry_agent"]
            MP["mohnish_pabrai_agent"]
            PL["peter_lynch_agent"]
            PF["phil_fisher_agent"]
            RJ["rakesh_jhunjhunwala_agent"]
            SD["stanley_druckenmiller_agent"]
            AD["aswath_damodaran_agent"]
            NT["nassim_taleb_agent"]
        end
        
        subgraph "Analytical_Agents_(Rule-Based)"
            VA["valuation_analyst_agent"]
            FA["fundamentals_analyst_agent"]
            TA["technical_analyst_agent"]
            SA["sentiment_analyst_agent"]
            NS["news_sentiment_agent"]
            GA["growth_analyst_agent"]
        end
    end
    
    subgraph "Decision_Layer"
        RM["risk_management_agent"]
        PM["portfolio_management_agent"]
    end
    
    subgraph "Output_Layer"
        SIGNALS["analyst_signals dict"]
        DECISIONS["Trading Decisions"]
    end
    
    TICKERS --> WB
    TICKERS --> VA
    API_KEYS --> WB
    API_KEYS --> VA
    PORTFOLIO --> RM
    
    WB --> SIGNALS
    BG --> SIGNALS
    VA --> SIGNALS
    FA --> SIGNALS
    TA --> SIGNALS
    NT --> SIGNALS
    GA --> SIGNALS
    
    SIGNALS --> RM
    RM --> PM
    PM --> DECISIONS
```

Sources: [src/utils/analysts.py:25-168](), [README.md:7-27]()

---

## Agent Categories

### Investment Philosophy Agents (13 agents)

These agents emulate the investment strategies of famous investors using LLMs to synthesize analysis into investment decisions. Each agent has a unique system prompt that encodes the investor's philosophy and methodology.

| Agent | Key | Investing Style | Specialization |
|---|---|---|---|
| Aswath Damodaran | `aswath_damodaran` | Intrinsic value & valuation | Rigorous valuation analysis [src/utils/analysts.py:26-33]() |
| Ben Graham | `ben_graham` | Value investing | Margin of safety, undervalued companies [src/utils/analysts.py:34-41]() |
| Bill Ackman | `bill_ackman` | Activist investing | Strategic activism, value unlocking [src/utils/analysts.py:42-49]() |
| Cathie Wood | `cathie_wood` | Growth investing | Disruptive innovation, technological advancement [src/utils/analysts.py:50-57]() |
| Charlie Munger | `charlie_munger` | Quality value | Quality businesses, rational decision-making [src/utils/analysts.py:58-65]() |
| Michael Burry | `michael_burry` | Contrarian value | Deep value, contrarian positions [src/utils/analysts.py:66-73]() |
| Mohnish Pabrai | `mohnish_pabrai` | Dhandho investing | Low-risk, high-return opportunities [src/utils/analysts.py:74-81]() |
| Nassim Taleb | `nassim_taleb` | Risk/Antifragility | Tail risk, asymmetric payoffs, barbell strategy [src/utils/analysts.py:82-89]() |
| Peter Lynch | `peter_lynch` | Growth at reasonable price | "Buy what you know", 10-baggers [src/utils/analysts.py:90-97]() |
| Phil Fisher | `phil_fisher` | Growth investing | Scuttlebutt research, management quality [src/utils/analysts.py:98-105]() |
| Rakesh Jhunjhunwala | `rakesh_jhunjhunwala` | Growth & macro | Emerging markets, domestic opportunities [src/utils/analysts.py:106-113]() |
| Stanley Druckenmiller | `stanley_druckenmiller` | Macro investing | Top-down analysis, currencies, commodities [src/utils/analysts.py:114-121]() |
| Warren Buffett | `warren_buffett` | Value investing | Competitive advantages, quality companies [src/utils/analysts.py:122-129]() |

Sources: [src/utils/analysts.py:24-129](), [README.md:7-21]()

### Analytical Agents (6 agents)

These agents perform quantitative analysis using rule-based algorithms and financial metrics. They compute signals deterministically or use LLMs for structured data classification (e.g., news sentiment).

| Agent | Key | Focus Area | Methodology |
|---|---|---|---|
| Valuation Analyst | `valuation_analyst` | Company valuation | DCF, owner earnings, EV/EBITDA, residual income models [src/agents/valuation.py:84-149]() |
| Fundamentals Analyst | `fundamentals_analyst` | Financial statements | Profitability, growth, financial health, valuation ratios [src/agents/fundamentals.py:44-120]() |
| Technical Analyst | `technical_analyst` | Chart patterns | Trend following, mean reversion, momentum, volatility [src/agents/technicals.py:35-104]() |
| Sentiment Analyst | `sentiment_analyst` | Market sentiment | Insider trades, news sentiment aggregation [src/agents/sentiment.py:12-116]() |
| News Sentiment Analyst | `news_sentiment_analyst` | News analysis | LLM-classified news sentiment [src/utils/analysts.py:155-162]() |
| Growth Analyst | `growth_analyst` | Growth metrics | Revenue/earnings growth trends and insider trade analysis [src/utils/analysts.py:146-154]() |

Sources: [src/utils/analysts.py:130-162](), [README.md:22-25]()

### Decision Agents (2 agents)

These agents consume the signals from all analyst agents and produce final trading decisions.

| Agent | Key | Role |
|---|---|---|
| Risk Manager | `risk_management_agent` | Volatility-adjusted position sizing, correlation analysis, and risk limits [src/agents/risk_manager.py:11-13]() |
| Portfolio Manager | `portfolio_management_agent` | Aggregates analyst signals and generates final orders [src/utils/analysts.py:163-168]() |

Sources: [README.md:26-27](), [src/agents/risk_manager.py:11-13]()

---

## Shared Contract: `AgentState`

Every analyst agent is a plain Python function with the signature:

```python
def <agent_name>_agent(state: AgentState, agent_id: str = "<agent_name>_agent") -> dict
```

`AgentState` is a `TypedDict` (defined in `src/graph/state.py`) whose `data` key carries all inputs and outputs.

**Inputs read from `state["data"]`:**
- `tickers` — list of ticker symbols to analyze [src/agents/valuation.py:26]()
- `start_date`, `end_date` — analysis window [src/agents/valuation.py:25]()
- `portfolio` — current portfolio state (cash and positions) [src/agents/risk_manager.py:13]()
- API keys via `get_api_key_from_state(state, "FINANCIAL_DATASETS_API_KEY")` [src/agents/valuation.py:27]()

**Output written to `state["data"]`:**
- `analyst_signals[agent_id]` — a dict keyed by ticker, each value being an `AnalystSignal` [src/agents/valuation.py:216]()

**Return value:**
```python
return {"messages": [HumanMessage(content=json.dumps(analysis), name=agent_id)], "data": data}
```

The `HumanMessage` carries the same signal data in JSON form for LangGraph's message history.

Sources: [src/agents/sentiment.py:121-138](), [src/agents/fundamentals.py:146-163](), [src/agents/valuation.py:21-220]()

---

## `AnalystSignal` Output Format

Every agent writes per-ticker signal objects with a consistent structure:

```json
{
  "AAPL": {
    "signal": "bullish",
    "confidence": 72,
    "reasoning": { ... }
  }
}
```

| Field | Type | Values |
|---|---|---|
| `signal` | string | `"bullish"`, `"bearish"`, `"neutral"` |
| `confidence` | float/int | 0–100 (percentage) |
| `reasoning` | dict | Agent-specific breakdown of sub-signals and metrics |

Sources: [src/agents/sentiment.py:77-116](), [src/agents/fundamentals.py:137-141](), [src/agents/valuation.py:167-214]()

---

## Agent Execution Flow

Agents execute within a LangGraph `StateGraph` using a fanout-fanin pattern. Analyst agents run in parallel, followed by the Risk Manager and Portfolio Manager.

**Diagram: Agent Execution Flow in LangGraph**

```mermaid
flowchart TD
    START["start_node\n(AgentState initialization)"]
    
    subgraph PARALLEL["Parallel_Execution_Block"]
        direction TB
        
        subgraph PHILOSOPHY["Investment_Philosophy_Agents"]
            WB["warren_buffett_agent"]
            BG["ben_graham_agent"]
            CW["cathie_wood_agent"]
            CM["charlie_munger_agent"]
            BA["bill_ackman_agent"]
            MB["michael_burry_agent"]
            MP["mohnish_pabrai_agent"]
            PL["peter_lynch_agent"]
            PF["phil_fisher_agent"]
            RJ["rakesh_jhunjhunwala_agent"]
            SD["stanley_druckenmiller_agent"]
            AD["aswath_damodaran_agent"]
            NT["nassim_taleb_agent"]
        end
        
        subgraph ANALYTICAL["Analytical_Agents"]
            VA["valuation_analyst_agent"]
            FA["fundamentals_analyst_agent"]
            TA["technical_analyst_agent"]
            SA["sentiment_analyst_agent"]
            NS["news_sentiment_agent"]
            GA["growth_analyst_agent"]
        end
    end
    
    RM["risk_management_agent\n(position sizing)"]
    PM["portfolio_management_agent\n(final decisions)"]
    END["END\n(PortfolioDecision output)"]
    
    START --> PARALLEL
    PARALLEL --> RM
    RM --> PM
    PM --> END
```

**Execution Characteristics:**
- All analyst agents execute concurrently.
- Risk manager waits for all analyst signals to compute adjusted limits [src/agents/risk_manager.py:106]().
- Portfolio manager aggregates signals into final decisions.

Sources: [src/utils/analysts.py:25-168](), [src/agents/risk_manager.py:11-219]()

---

## Agent Implementation Patterns

### Pattern 1: Rule-Based Analytical Agents

These agents compute signals through deterministic formulas.

**`valuation_analyst_agent`** - Implements four weighted models:
- Enhanced DCF (35% weight) [src/agents/valuation.py:111-145]()
- Owner Earnings (35% weight) [src/agents/valuation.py:84-146]()
- EV/EBITDA multiple (20% weight) [src/agents/valuation.py:126-147]()
- Residual Income Model (10% weight) [src/agents/valuation.py:129-148]()

**`technical_analyst_agent`** - Runs five weighted strategies:
- Trend Following (25%), Mean Reversion (20%), Momentum (25%), Volatility (15%), Stat Arb (15%) [src/agents/technicals.py:86-104]().

### Pattern 2: LLM-Driven Philosophy Agents

These agents use an LLM to synthesize quantitative analysis into a persona-specific signal.

**Agent Structure:**
1. **Pydantic signal model** - e.g., `WarrenBuffettSignal` [src/agents/warren_buffett.py:13-17]().
2. **Analysis helper functions** - Scored metrics like `analyze_moat()` [src/agents/warren_buffett.py:69]().
3. **LLM invocation** - `generate_<name>_output()` calls `call_llm()` with the synthesized analysis [src/agents/warren_buffett.py:125-130]().

Sources: [src/agents/warren_buffett.py:19-153](), [src/agents/charlie_munger.py:18-158](), [src/agents/cathie_wood.py:19-108](), [src/agents/bill_ackman.py:19-134]()

---

## Agent Execution Lifecycle

**Diagram: Agent Execution Sequence**

```mermaid
sequenceDiagram
    participant Graph as "LangGraph StateGraph"
    participant Agent as "agent_function(state, agent_id)"
    participant Progress as "progress.update_status()"
    participant API as "Financial Data APIs"
    participant LLM as "call_llm()\n(LLM agents only)"
    participant State as "state[data][analyst_signals]"

    Graph->>Agent: "Invoke with AgentState"
    
    loop For each ticker
        Agent->>Progress: "update_status(agent_id, ticker, 'Fetching data')"
        Agent->>API: "get_financial_metrics()\nget_prices()\nsearch_line_items()"
        API-->>Agent: "Financial data objects"
        
        Agent->>Progress: "update_status(agent_id, ticker, 'Analyzing')"
        Agent->>Agent: "Compute sub-signals\nScore dimensions"
        
        alt LLM Philosophy Agent
            Agent->>LLM: "call_llm(prompt, XxxSignal, state)"
            LLM-->>Agent: "XxxSignal(signal, confidence, reasoning)"
        else Rule-Based Agent
            Agent->>Agent: "Aggregate scores\nDetermine signal"
        end
        
        Agent->>State: "analyst_signals[agent_id][ticker] = result"
        Agent->>Progress: "update_status(agent_id, ticker, 'Done', analysis=json)"
    end
    
    Agent->>Progress: "update_status(agent_id, None, 'Done')"
    Agent-->>Graph: "{'messages': [HumanMessage], 'data': data}"
```

Sources: [src/agents/sentiment.py:12-138](), [src/agents/valuation.py:21-220](), [src/agents/warren_buffett.py:19-153]()

---

