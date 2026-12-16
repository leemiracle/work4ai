<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 7 Agentic Systems · fetched 2026-11-17 -->

# Agentic Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/README.md](08_agentic_system/README.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg)
- [08_agentic_system/agent_course_hub/README.md](08_agentic_system/agent_course_hub/README.md)
- [08_agentic_system/agent_course_hub/agent-course-hub.md](08_agentic_system/agent_course_hub/agent-course-hub.md)
- [08_agentic_system/agent_course_hub/glossary.md](08_agentic_system/agent_course_hub/glossary.md)
- [08_agentic_system/agent_course_hub/learning-roadmap.md](08_agentic_system/agent_course_hub/learning-roadmap.md)
- [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md](08_agentic_system/agent_design/docs/open-code-review-deep-dive.md)
- [08_agentic_system/concepts/12-factor-agents-intro.md](08_agentic_system/concepts/12-factor-agents-intro.md)
- [08_agentic_system/memory/README.md](08_agentic_system/memory/README.md)
- [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md](08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md)
- [08_agentic_system/papers/README.md](08_agentic_system/papers/README.md)

</details>



## Purpose and Scope
This page serves as the high-level parent overview for Section 7: Agentic Systems within the `AI-fundamentals` knowledge base (`08_agentic_system/README.md:1-5`). It covers the architectural blueprint required to transition large language models from passive token generators into autonomous, production-ready software systems. Topics span single-agent design patterns, cognitive loops, long-term memory architectures, enterprise multi-agent frameworks, infrastructure harnesses, and standardized tool protocols (MCP/Skills). 

As a parent routing page, this document provides concise summaries of each core sub-topic and links directly to detailed child pages. For a structured, self-paced learning path, see the [Agent 学习课程 Hub](08_agentic_system/agent_course_hub/README.md) and roadmap (`08_agentic_system/agent_course_hub/learning-roadmap.md:1-10`).

---

## 7.1 Agent Concepts and Design Patterns
Single-agent systems rely on cognitive loops that interweave reasoning, action, and evaluation. Frameworks such as 12-Factor Agents provide cloud-native guidelines treating LLM applications as deterministic software components combined with language steps (`08_agentic_system/concepts/12-factor-agents-intro.md:15-25`). Core design patterns include ReAct (Reason-Act), Plan-and-Solve, Belief-Desire-Intention (BDI) models, and deterministic review pipelines like OpenCodeReview, which bounds non-deterministic agent behavior using structured rule resolution (`08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:55-70`).

For details and deep dives into cognitive architectures, design primitives, and data agent PRDs, see [Agent Concepts and Design Patterns](#7.1).

Title: Natural Language to Code Entity Space: ReAct and Rule-Guided Dispatch
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User Request / PR Diff"] --> B["ReAct Cognitive Loop"]
        B --> C["Deterministic Rule Resolution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C --> D["internal/agent/agent.go:229 Run()"]
        D --> E["internal/config/rules/system_rules.go:254 composedResolver"]
        E --> F["agent.go:490 dispatchSubtasks()"]
    end

    style NaturalLanguageSpace fill:#none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#none,stroke:#333,stroke-width:2px
```
Sources: `08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:60-90`, `08_agentic_system/README.md:20-35`

---

## 7.2 Agent Infrastructure and Harnesses
Agent infrastructure (Harness Engineering) provides the runtime boundaries, execution environments, and plugin architectures that allow LLMs to operate safely in real-world environments like terminals, IDEs, and containers (`08_agentic_system/agent_course_hub/learning-roadmap.md:139-159`). Projects like DeepSeek Harness (`dsh`) implement an "everything is a plugin" design built upon the Cordis runtime, whereas minimal harnesses like Pi provide lightweight, swappable control loops (`08_agentic_system/agent_infra/docs/pi-agent-deep-dive.md:90-95`).

For detailed implementation analyses of OpenHarness, Claude Code sandboxes, and DeepSeek TUI, see [Agent Infrastructure and Harnesses](#7.2).

Sources: `08_agentic_system/README.md:85-93`, `08_agentic_system/agent_course_hub/learning-roadmap.md:140-159`

---

## 7.3 Agent Memory Systems
As conversational scope and task duration expand, static context windows hit physical and financial bottlenecks. Agent memory systems introduce multi-layered storage hierarchies separating short-term session caches, medium-term vector search indices, and long-term knowledge graphs or file-based markdown persistence (`08_agentic_system/memory/README.md:1-40`). Frameworks like MemoryOS, Mem0, and Hermes offer specialized state synchronization and entity extraction engines to manage historical user preferences across sessions (`08_agentic_system/memory/README.md:46-60`).

For comprehensive code examples, benchmark evaluations, and case studies on Claude-Mem, see [Agent Memory Systems](#7.3).

Sources: `08_agentic_system/memory/README.md:1-60`, `08_agentic_system/README.md:64-76`

---

## 7.4 Multi-Agent System Implementation
Enterprise multi-agent systems coordinate specialized agents to tackle complex, domain-specific workloads such as customer support workflows or automated trading agents. These architectures rely on a BDI foundation (`BeliefBase`, `GoalManager`, `PlanExecutor`) integrated with communication buses supporting peer-to-peer, pub/sub, and broadcast messaging (`08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:82-100`). State graphs managed by engines like LangGraph handle state persistence, interruption handling, and execution tracing via LangSmith (`08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:120-140`).

For runnable enterprise codebases, message queue wiring, and pytest suites, see [Multi-Agent System Implementation](#7.4).

Title: Multi-Agent BDI & Message Bus Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UA["User Intent"] --> AM["Agent Manager"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AM -->|Instantiates| BA["multi_agent_system/src/agents/base_agent.py BaseAgent"]
        BA --> BB["BeliefBase"]
        BA --> GM["GoalManager"]
        BA --> PE["PlanExecutor"]
        BA --> MB["MessageBus / MessageRouter"]
        MB --> LG["langgraph StateGraph Workflow Engine"]
    end

    style NaturalLanguageSpace fill:#none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#none,stroke:#333,stroke-width:2px
```
Sources: `08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:82-140`

---

## 7.5 MCP and Agent Skills
Standardized interoperability protocols eliminate fragmented tool integrations. The Model Context Protocol (MCP) provides a uniform client-server specification for exposing external tools and data sources to LLM agents (`08_agentic_system/README.md:77-84`). Complementing MCP, Agent Skills (packaged via `SKILL.md` specifications) bundle domain instructions, executable scripts, and resources into portable, human-readable capability units (`08_agentic_system/agent_course_hub/glossary.md:40-45`).

For demo server implementations, parallel search clients, and skill packaging guides, see [MCP and Agent Skills](#7.5).

Sources: `08_agentic_system/README.md:77-84`, `08_agentic_system/agent_course_hub/glossary.md:40-45`

---

