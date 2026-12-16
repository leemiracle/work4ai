<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 7 Hooks and Intelligence · fetched 2026-11-19 -->

# Hooks and Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory/conditional-append.md](docs/memory/conditional-append.md)
- [v3/@claude-flow/cli/__tests__/issue-2735-memory-wal-sidecar-guard.test.ts](v3/@claude-flow/cli/__tests__/issue-2735-memory-wal-sidecar-guard.test.ts)
- [v3/@claude-flow/cli/__tests__/issue-3161-doctor-leak-recovery.test.ts](v3/@claude-flow/cli/__tests__/issue-3161-doctor-leak-recovery.test.ts)
- [v3/@claude-flow/cli/__tests__/issue-3161-wal-liveness-probe.test.ts](v3/@claude-flow/cli/__tests__/issue-3161-wal-liveness-probe.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-cli-mirror-removal.test.ts](v3/@claude-flow/cli/__tests__/memory-cli-mirror-removal.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-store-import-namespace-3570.test.ts](v3/@claude-flow/cli/__tests__/memory-store-import-namespace-3570.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-structured-append.test.ts](v3/@claude-flow/cli/__tests__/memory-structured-append.test.ts)
- [v3/@claude-flow/cli/src/commands/hooks.ts](v3/@claude-flow/cli/src/commands/hooks.ts)
- [v3/@claude-flow/cli/src/commands/memory.ts](v3/@claude-flow/cli/src/commands/memory.ts)
- [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts](v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts)
- [v3/@claude-flow/cli/src/mcp-tools/memory-tools.ts](v3/@claude-flow/cli/src/mcp-tools/memory-tools.ts)
- [v3/@claude-flow/cli/src/memory/append-conditions.ts](v3/@claude-flow/cli/src/memory/append-conditions.ts)
- [v3/@claude-flow/cli/src/memory/memory-bridge.ts](v3/@claude-flow/cli/src/memory/memory-bridge.ts)
- [v3/@claude-flow/cli/src/memory/memory-initializer.ts](v3/@claude-flow/cli/src/memory/memory-initializer.ts)

</details>



The purpose of this page is to provide a high-level overview of the Ruflo hooks system, lifecycle event dispatchers, and intelligence layer integrations that drive self-learning and task orchestration. For deep technical implementation details, refer to the child pages: [Hook Lifecycle](#7.1), [Intelligence and Learning](#7.2), [RuVector Integration](#7.3), and [SONA and Pattern Learning](#7.4).

---

## Hook System Architecture

The hook system captures lifecycle events across sessions, tool execution boundaries, and command invocations. Events are processed via `plugins/ruflo-core/scripts/ruflo-hook.cjs`, a cross-platform Node.js script that replaces traditional bash shims and dispatches payloads to the CLI without blocking the agent runtime [plugins/ruflo-core/scripts/ruflo-hook.cjs:1-10](). The execution flow maps natural language hook triggers to concrete code handlers.

Diagram: Hook Dispatch Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TB
    UserEvent[""UserPromptSubmit / PreToolUse / SessionEnd""] --> Trigger[""Hook Event Triggered in hooks.json""]
    
    subgraph "Code Entity Space"
        Trigger --> NodeShim[""node -e '...' Bootstrap""]
        NodeShim --> RufloHook[""plugins/ruflo-core/scripts/ruflo-hook.cjs""]
        RufloHook --> CLICommand[""v3/@claude-flow/cli/src/commands/hooks.ts""]
        CLICommand --> MCPTool[""v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts""]
    end

    MCPTool --> Intelligence[""Intelligence Layer / ReasoningBank""]
```
Sources: [plugins/ruflo-core/scripts/ruflo-hook.cjs:1-30](), [v3/@claude-flow/cli/src/commands/hooks.ts:1-20](), [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts:1-25]()

For comprehensive details on hook ordering, signature verification, and helper scripts, see [Hook Lifecycle](#7.1).

---

## Intelligence and Learning Pipeline

The intelligence layer consumes hook outputs to update pattern databases, score quality metrics, and execute neural consolidation. The runtime relies on ReasoningBank and local feedback validations to refine agent behaviors over time.

For details on pattern storage, quality scoring, and EWC++ consolidation, see [Intelligence and Learning](#7.2).

Sources: [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts:100-146]()

---

## RuVector Integration

RuVector supplies high-performance vector processing, Q-Learning routers, abstract syntax tree (AST) analyzers, and diff classifiers to the hook execution pipeline. It enables semantic matching and routing decisions at native speeds.

Diagram: RuVector Routing and Analysis (Natural Language to Code Entity Space)
```mermaid
graph LR
    TaskPrompt[""User Task / Query""] --> SemanticRouter[""v3/@claude-flow/cli/src/ruvector/typesafe-router.ts""]
    
    subgraph "RuVector Core Modules"
        SemanticRouter --> QSR[""Semantic Router HNSW / Pure JS""]
        TaskPrompt --> AST[""AST Analyzer""]
        TaskPrompt --> DiffClass[""Diff Classifier""]
    end

    QSR --> AgentSelection[""Optimal Agent Selection""]
    AST --> QualityCheck[""Code Structure Validation""]
    DiffClass --> LearningBridge[""Feedback & Distillation""]
```
Sources: [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts:147-165](), [v3/@claude-flow/cli/src/ruvector/typesafe-router.ts:1-30]()

For complete benchmarking data, agent-WASM configurations, and graph analyzers, see [RuVector Integration](#7.3).

---

## SONA and Pattern Learning

Self-Optimizing Neural Architecture (SONA) governs continuous learning through a four-step cycle: `RETRIEVE`, `JUDGE`, `DISTILL`, and `CONSOLIDATE`. It integrates Mixture-of-Experts (MoE) routing and Flash Attention optimizations to maintain persistent memory without catastrophic forgetting.

For full architecture specifications on the SONA pipeline and EWC++ weight consolidation, see [SONA and Pattern Learning](#7.4).

Sources: [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts:100-146]()

---

## Child Pages

*   [Hook Lifecycle](#7.1) — Document all hooks (SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, PreCompact, SessionEnd, etc.) with execution order, hook-handler.cjs dispatch, helper scripts, signing/refresh, and cross-platform behavior.
*   [Intelligence and Learning](#7.2) — Explain the learning system with pattern storage, quality scoring, consolidation (EWC++), learning bridge, ReasoningBank, and intelligence metrics.
*   [RuVector Integration](#7.3) — Document RuVector's Q-Learning router, AST analyzer, diff classifier, coverage router, graph analyzer, agent-WASM, and performance benchmarks.
*   [SONA and Pattern Learning](#7.4) — Explain SONA (Self-Optimizing Neural Architecture) with 4-step pipeline (RETRIEVE, JUDGE, DISTILL, CONSOLIDATE), MoE routing, EWC++, and Flash Attention.

---

