<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 4 Agents, LLM Providers and Orchestration · fetched 2026-11-16 -->

# Agents, LLM Providers and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/__init__.py](src/re_agent/__init__.py)
- [src/re_agent/agents/checker.py](src/re_agent/agents/checker.py)
- [src/re_agent/agents/prompts/checker_task.md](src/re_agent/agents/prompts/checker_task.md)
- [src/re_agent/orchestrator/__init__.py](src/re_agent/orchestrator/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how ReAgent coordinates autonomous reverse engineering tasks. The system relies on an iterative feedback loop between reverser and checker agents, an abstraction layer over various LLM backends, and orchestrator runners that manage single functions, classes, or full target manifests [src/re_agent/__init__.py:1-2](). 

For comprehensive technical details, consult the child pages:
- [Reverser / Checker Loop](#4.1)
- [LLM Provider Layer](#4.2)
- [Orchestrator Runners](#4.3)

---

## 4.1 Reverser and Checker Agents Loop

The core reasoning loop in ReAgent pairs a `ReverserAgent` (which generates candidate C/C++ code from binary evidence) with a `CheckerAgent` (`src/re_agent/agents/checker.py:21-139`). The `CheckerAgent` evaluates generated code against Ghidra decompilation data [src/re_agent/agents/checker.py:31-45] and independent binary investigation evidence [src/re_agent/agents/checker.py:46-50], parsing structured verdicts (`PASS` or `FAIL`) along with remediation instructions [src/re_agent/agents/checker.py:75-138].

```mermaid
graph TD
    A[FunctionTarget] --> B[ReverserAgent]
    B --> C["CandidateCode"]
    C --> D[CheckerAgent]
    D --> E{CheckerVerdict}
    E -->|FAIL| B
    E -->|PASS| F[VerificationPipeline]
```
*Figure 1: Reverser-Checker Iterative Loop in Code Space.*

**Sources:**
- `src/re_agent/agents/checker.py:21-139`

For details, see [Reverser / Checker Loop](#4.1).

---

## 4.2 LLM Provider Layer

To remain agnostic to specific large language model vendors, ReAgent implements a standardized `LLMProvider` protocol alongside a registry for dynamic selection. This layer handles interactions with Claude APIs and CLIs, OpenAI-compatible endpoints, and Codex CLI subprocess management while tracking observed usage and token costs.

```mermaid
graph TD
    subgraph LLMAbstraction ["LLM Provider Layer"]
        P[LLMProviderProtocol] --> C[ClaudeProvider]
        P --> O[OpenAICompatibleProvider]
        P --> X[CodexCLIProvider]
    end
    subgraph Consumers ["Agent Consumers"]
        CA[CheckerAgent] --> P
        RA[ReverserAgent] --> P
    end
```
*Figure 2: LLM Provider Protocol and Agent Consumers.*

**Sources:**
- `src/re_agent/agents/checker.py:24-26`

For details, see [LLM Provider Layer](#4.2).

---

## 4.3 Orchestrator Runners

Orchestrator runners drive the high-level execution flow, coordinating target selection, LLM call budgets, and cumulative validation across single targets or entire classes. Entry points such as `reverse_single` and `reverse_class` orchestrate the backend queries, agent interactions, and candidate verification steps [src/re_agent/orchestrator/__init__.py:1-4].

```mermaid
graph TD
    CLI[CLICommandSurface] --> R[OrchestratorRunner]
    R --> RS["reverse_single"]
    R --> RC["reverse_class"]
    RS --> CA[CheckerAgent]
    RC --> CA
```
*Division of Runners and Orchestration Control Flow.*

**Sources:**
- `src/re_agent/orchestrator/__init__.py:1-4`

For details, see [Orchestrator Runners](#4.3).

---

