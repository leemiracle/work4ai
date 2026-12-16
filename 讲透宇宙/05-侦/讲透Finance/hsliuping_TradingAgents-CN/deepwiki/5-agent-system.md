<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 5 Agent System · fetched 2026-11-12 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/workflow/builder.py](core/workflow/builder.py)

</details>



The Agent System serves as the multi-agent execution and plugin platform for TradingAgents-CN. It coordinates specialized LLM agents across analysis, research, trading, risk management, and post-processing stages. This page provides a high-level overview of the agent plugin platform, metadata registry, base classes, v2 adapters, and legacy agents.

For deep technical details, refer to the child pages:
- [Analyst Agents](#5.1) — Market, fundamentals, news, social, sector and index analysts (v2 adapters plus legacy functional analysts) and their tool usage
- [Research Team and Investment Debate](#5.2) — Bull/Bear researchers, debate state, ResearchManagerV2 schema validation and synthesis
- [Trading and Risk Teams](#5.3) — Trader agent, risky/neutral/safe risk analysts, risk manager and final decision
- [Conditional Logic and Flow Control](#5.4) — should_continue logic, tool-call loop prevention, forced report generation, node mapping
- [Agent Base Classes and Registry](#5.5) — AgentMetadata/AgentConfig, BUILTIN_AGENTS, AnalystAgent/ResearcherAgent/ManagerAgent bases, analyst_registry and frontend agent labels
- [Post Processors and Report Generators](#5.6) — DataPreparerV2, ReportGeneratorV2, report_saver and stage aggregation

## Agent Platform Architecture

The diagram below illustrates how agent metadata, foundational base classes, and v2 plugin adapters interrelate within the core system.

Title: Agent Platform Architecture
```mermaid
graph TB
    subgraph Registry["Agent Registry and Metadata"]
        AM["AgentMetadata<br/>core/agents/config.py"]
        AC["AgentConfig<br/>core/agents/config.py"]
    end
    
    subgraph Bases["Base Classes"]
        BA["BaseAgent<br/>core/agents/base.py"]
        AA["AnalystAgent<br/>core/agents/analyst.py"]
        RA["ResearcherAgent<br/>core/agents/researcher.py"]
        MA["ManagerAgent<br/>core/agents/manager.py"]
    end
    
    subgraph V2Adapters["v2 Plugin Adapters"]
        FA["FundamentalsAnalystAgentV2<br/>fundamentals_analyst_v2.py"]
        BR["BearResearcherV2<br/>bear_researcher_v2.py"]
        RM["ReviewManagerV2<br/>review_manager_v2.py"]
        RG["ReportGeneratorV2<br/>report_generator_v2.py"]
    end
    
    AM -.-> BA
    AC -.-> BA
    BA --> AA
    BA --> RA
    BA --> MA
    AA --> FA
    RA --> BR
    MA --> RM
    AA --> RG
```

Sources: [core/agents/config.py:1-206](), [core/agents/base.py]()

---

## 5.1. Analyst Agents

Analyst agents (such as market, fundamentals, news, social, sector, and index analysts) form the initial parallel execution stage. They leverage specialized tool wrappers to fetch online financial, fundamental, and sentiment data, and use LangChain LLMs to compile structured text reports. Both v2 adapters (e.g., `FundamentalsAnalystAgentV2`) and legacy functional analysts are supported.

For full implementation details, tool usage patterns, and prompt structures, see [Analyst Agents](#5.1).

Sources: [core/agents/adapters/fundamentals_analyst_v2.py:1-80](), [core/agents/analyst.py:1-70]()

---

## 5.2. Research Team and Investment Debate

The research team comprises optimistic (bull) and pessimistic (bear) researchers, coordinated by a research manager (`ResearchManagerV2`). They engage in structured adversarial debates over multiple rounds to weigh conflicting evidence, validate schemas, and synthesize a cohesive investment plan.

For detailed discussion on debate states, schema validation, and synthesis rules, see [Research Team and Investment Debate](#5.2).

Sources: [core/agents/researcher.py:1-60](), [core/agents/adapters/bear_researcher_v2.py:1-70]()

---

## 5.3. Trading and Risk Teams

The trading and risk teams handle execution strategy and risk profiling. They include the trader agent, risk analysts with varying risk appetites (risky, neutral, safe), and the risk manager, which combine to produce final risk-adjusted decisions and trading boundaries.

For specifics on trader strategy formulation and risk debate mechanics, see [Trading and Risk Teams](#5.3).

Sources: [core/agents/trader.py:1-55](), [core/agents/manager.py:1-60]()

---

## 5.4. Conditional Logic and Flow Control

Workflow execution relies on conditional edge logic (`should_continue`) to manage tool-call loop prevention, enforce maximum iteration thresholds, trigger forced report generation when LLMs fail to invoke nodes, and map execution graphs correctly within LangGraph workflows.

For complete logic flows and node mapping architectures, see [Conditional Logic and Flow Control](#5.4).

Sources: [core/workflow/builder.py:1-50]()

---

## 5.5. Agent Base Classes and Registry

The agent framework is built on robust base classes (`BaseAgent`, `AnalystAgent`, `ResearcherAgent`, `ManagerAgent`, `TraderAgent`) and a centralized registry (`BUILTIN_AGENTS`, `analyst_registry`). `AgentMetadata` and `AgentConfig` define plugin capabilities, licensing tiers, input/output schemas, and frontend display labels.

For registry mechanisms, base class contracts, and metadata specifications, see [Agent Base Classes and Registry](#5.5).

Sources: [core/agents/config.py:10-188](), [core/agents/base.py]()

---

## 5.6. Post Processors and Report Generators

Post-processors handle data preparation (`DataPreparerV2`), final report generation (`ReportGeneratorV2`), report saving (`report_saver`), and multi-stage aggregation. They synthesize outputs from all preceding stages into standardized markdown or structured formats.

For details on report formatting, aggregation, and savers, see [Post Processors and Report Generators](#5.6).

Sources: [core/agents/post_processors/report_generator_v2.py:1-75]()

---

