<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 3 Agent Subsystem · fetched 2026-11-19 -->

# Agent Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/executors.mdx](docs/executors.mdx)
- [docs/reference/agent.mdx](docs/reference/agent.mdx)
- [packages/e2e/src/agent/action-names.ts](packages/e2e/src/agent/action-names.ts)
- [packages/e2e/src/agent/primitives.ts](packages/e2e/src/agent/primitives.ts)
- [packages/e2e/tests/integration/agent-policy.test.ts](packages/e2e/tests/integration/agent-policy.test.ts)
- [packages/e2e/tests/unit/agent-grammar-tools.test.ts](packages/e2e/tests/unit/agent-grammar-tools.test.ts)
- [plugins/e2e/skills/e2e/references/agent.md](plugins/e2e/skills/e2e/references/agent.md)
- [skills/e2e/references/agent.md](skills/e2e/references/agent.md)

</details>



This page provides a high-level overview of the model-driven agent subsystem in `e2e`, which powers natural language interaction workflows via `agent.act`, `agent.assert`, `agent.waitFor`, and `agent.extract` [docs/reference/agent.mdx:8-12](). The subsystem translates human goals into deterministic engine operations using structured tool grammars, a model observation feed, a tool-loop execution chassis, and a replay cache.

```mermaid
graph TD
  NLP["Natural Language Space: 'add a todo named Buy milk'"] -->|agent.act| FX["agent fixture api"]
  FX --> TL["createToolLoopExecutor (docs/executors.mdx:14)"]
  TL --> GT["createGrammarTools (packages/e2e/src/agent/primitives.ts:4)"]
  GT --> TN["GRAMMAR_TOOL_NAMES (packages/e2e/src/agent/action-names.ts:77)"]
  TN --> EN["Engine Dispatch & Semantic Nodes"]
```
*Sources: [docs/reference/agent.mdx:8-12](), [docs/executors.mdx:14](), [packages/e2e/src/agent/primitives.ts:4](), [packages/e2e/src/agent/action-names.ts:77]()*

---

## 3.1 Agent Primitives & Grammar Tools

The foundational building blocks of the agent loop consist of AI SDK tool definitions mapped directly to engine action grammars, a verdict evaluation tool (`complete_step`), and action dispatchers [packages/e2e/src/agent/primitives.ts:1-10](). These tools enforce strict closed schemas [packages/e2e/tests/unit/agent-grammar-tools.test.ts:77-84]() where any undeclared field (such as unauthorized custom selectors) fails validation.

For details, see [Agent Primitives & Grammar Tools](#3.1).

*Sources: [packages/e2e/src/agent/primitives.ts:1-10](), [packages/e2e/tests/unit/agent-grammar-tools.test.ts:77-84]() *

---

## 3.2 Observation Pipeline

Before a model evaluates any step, the observation pipeline captures a fresh, redacted state of the application screen. This includes semantic node text trees, bounding metadata, and optional masked visual screenshots depending on vision mode settings and target capabilities [skills/e2e/references/agent.md:4-5]().

For details, see [Observation Pipeline](#3.2).

*Sources: [skills/e2e/references/agent.md:4-5]()*

---

## 3.3 Tool Loop, Models and Executors

The agent execution relies on `createToolLoopExecutor` or custom `StepExecutor` implementations [docs/executors.mdx:14-16](). The tool-loop chassis manages multi-turn conversation histories, prompt rendering, provider error recovery (such as `CONTEXT_OVERFLOW`), tool call guards, and model usage budgeting.

```mermaid
graph TD
  Step["runStep(ctx)"] --> Loop["ToolLoopExecutor (docs/executors.mdx:14)"]
  Loop --> Turns["Model Turns & Tool Call Batch"]
  Turns --> Guard["guard() check"]
  Guard --> Actions["ctx.actions dispatcher"]
```
*Sources: [docs/executors.mdx:14-16]()*

For details, see [Tool Loop, Models and Executors](#3.3).

*Sources: [docs/executors.mdx:14-16]()*

---

## 3.4 Replay Cache & Traces

To optimize performance and ensure test determinism, agent steps record interactions into a replay cache. Subsequent runs match steps against recorded traces using semantic anchors and spatial relocation heuristics, bypassing model inference when views remain stable.

For details, see [Replay Cache & Traces](#3.4).

*Sources: [skills/e2e/references/agent.md:15]() *

---

## 3.5 Explore Mode

The `e2e explore` command implements goal-driven autonomous exploration, combining planning loops, custom finding reporting tools (`report_finding`), and state inspection to systematically discover user journeys and verify application invariants [packages/e2e/src/agent/action-names.ts:69]() .

For details, see [Explore Mode](#3.5).

*Sources: [packages/e2e/src/agent/action-names.ts:69]() *

---

