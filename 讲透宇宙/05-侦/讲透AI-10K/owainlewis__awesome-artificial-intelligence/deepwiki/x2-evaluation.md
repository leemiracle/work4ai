<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · extra page Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Evals** sub-section of AI Engineering in `README.md` [README.md:54-56](). It defines what "evals" means in the context of AI engineering and describes the one listed framework: **OpenAI Evals**.

For context on the broader AI Engineering section, see [2.2](#2.2). For the RAG pipelines whose outputs evals are used to assess, see [2.2.3](#2.2.3). For the agent frameworks that produce the outputs under evaluation, see [2.2.2](#2.2.2).

---

## What Are Evals?

"Evals" (evaluations) are structured, repeatable test suites that measure the quality and correctness of LLM outputs. In AI engineering, evals serve a role analogous to automated tests in traditional software development: they let engineers verify that a model or system behaves as expected, and detect regressions when models, prompts, or pipelines change.

Evals are distinct from training-time metrics (e.g., loss, perplexity). They measure **task-level performance** — whether a model answers a question correctly, follows instructions, avoids prohibited outputs, or meets application-specific criteria.

| Concept | Traditional Software | AI Engineering |
|---|---|---|
| Correctness testing | Unit tests | Evals |
| Regression detection | CI test suite | Eval benchmark suite |
| Quality gate | Test pass / fail | Eval score threshold |
| Tooling | pytest, JUnit | OpenAI Evals, custom harnesses |
| Execution trigger | Commit / PR | Model update, prompt change |

---

## Role in the Production AI Stack

Evaluation is the topmost layer in the AI engineering stack described in the README. It receives outputs from agent orchestration and RAG systems and produces quality signals that feed back into design decisions at lower layers.

**Diagram: Evaluation Layer in the AI Engineering Stack**

```mermaid
flowchart TD
    L1["Layer 1: Foundation Models\n(ChatGPT, Claude, Gemini, Mistral, DeepSeek)"]
    L2["Layer 2: RAG\n(LlamaIndex, Haystack, Docling)"]
    L3["Layer 3: Agent Orchestration\n(PocketFlow, LangGraph, CrewAI, AutoGen, Google ADK)"]
    L4["Layer 4: Evals\n(OpenAI Evals — github.com/openai/evals)"]

    L1 -->|"model calls"| L2
    L1 -->|"model calls"| L3
    L2 -->|"augmented context"| L3
    L3 -->|"outputs submitted for assessment"| L4
    L4 -.->|"quality signals inform prompt and system design"| L3
    L4 -.->|"model selection signals"| L1
```

Sources: [README.md:29-56]()

---

## OpenAI Evals

The single framework listed under this section is **OpenAI Evals** [README.md:56]():

> **OpenAI Evals** — OpenAI's framework for writing evals

OpenAI Evals (`github.com/openai/evals`) is an open-source evaluation harness. It provides:

- A **YAML-based registry** of eval definitions stored under `evals/registry/evals/`
- A set of built-in **eval classes** covering common assessment patterns
- A **CLI runner** (`oaieval`) for executing any registered eval against a model endpoint
- A **`CompletionFn`** interface that abstracts the model under evaluation, making evals model-agnostic

### Built-in Eval Classes

OpenAI Evals ships with eval classes targeting different assessment patterns. These classes are referenced by fully qualified Python paths in eval YAML definitions (e.g., `evals.elsuite.basic.match:Match`).

| Class | Module Path | Assessment Pattern | Typical Use Case |
|---|---|---|---|
| `Match` | `evals.elsuite.basic.match` | Exact string match | Deterministic, factual Q&A |
| `Includes` | `evals.elsuite.basic.includes` | Substring match | Flexible output checking |
| `FuzzyMatch` | `evals.elsuite.basic.fuzzy_match` | Approximate string match | Spelling/phrasing tolerance |
| `ModelBasedClassify` | `evals.elsuite.modelgraded.classify` | LLM-as-judge | Subjective quality, safety checks |
| `Battle` | `evals.elsuite.modelgraded.battle` | Pairwise comparison | Comparing two model outputs head-to-head |

### Framework Component Map

**Diagram: OpenAI Evals — Registry, Eval Classes, and Runner**

```mermaid
flowchart LR
    subgraph "Registry (evals/registry/)"
        EVALSyaml["evals/registry/evals/*.yaml\n(EvalSpec definitions)"]
        MODELSyaml["evals/registry/models/*.yaml\n(CompletionFn registrations)"]
    end

    subgraph "Eval Classes (evals/elsuite/)"
        Match["Match\n(basic.match)"]
        Includes["Includes\n(basic.includes)"]
        FuzzyMatch["FuzzyMatch\n(basic.fuzzy_match)"]
        ModelBasedClassify["ModelBasedClassify\n(modelgraded.classify)"]
        Battle["Battle\n(modelgraded.battle)"]
    end

    subgraph "Runner"
        CLI["oaieval CLI\noaieval <completion_fn> <eval_name>"]
        CompletionFn["CompletionFn\n(abstract model interface)"]
        OpenAIChatCompletionFn["OpenAIChatCompletionFn\n(concrete implementation)"]
        ResultsLog["results.jsonl\n(output log)"]
    end

    EVALSyaml -->|"specifies class and args"| Match
    EVALSyaml -->|"specifies class and args"| Includes
    EVALSyaml -->|"specifies class and args"| FuzzyMatch
    EVALSyaml -->|"specifies class and args"| ModelBasedClassify
    EVALSyaml -->|"specifies class and args"| Battle
    MODELSyaml -->|"registers"| OpenAIChatCompletionFn
    OpenAIChatCompletionFn -->|"implements"| CompletionFn
    CLI -->|"resolves eval from registry"| EVALSyaml
    CLI -->|"resolves model from registry"| MODELSyaml
    CompletionFn -->|"provides model outputs to"| Match
    CompletionFn -->|"provides model outputs to"| ModelBasedClassify
    Match -->|"writes pass/fail to"| ResultsLog
    ModelBasedClassify -->|"writes score to"| ResultsLog
```

Sources: [README.md:54-56]()

---

## Practical Progression for Adopting Evals

The README's editorial note [README.md:31-32]() advises starting simple and working up in complexity:

> _you don't need tons of frameworks — start with simple LLM calls and work up._

This principle applies directly to evaluation. A practical adoption path:

| Stage | Approach | When to Use |
|---|---|---|
| 1 | Manual spot-checking of model outputs | Early prototyping, < 20 test cases |
| 2 | Inline `assert` statements in integration tests | Small, deterministic tasks |
| 3 | Structured eval YAML definitions with `oaieval` | Stable task definition, > 50 test cases |
| 4 | Eval runs in CI/CD pipeline | Production systems, frequent prompt or model changes |

Moving to a framework like OpenAI Evals is warranted when the number of test cases makes manual review impractical, or when regressions need to be caught automatically across model updates.

---

## Summary

| Item | Value |
|---|---|
| README section | `#### Evals` [README.md:54-56]() |
| Listed frameworks | 1 (OpenAI Evals) |
| Framework source | `github.com/openai/evals` |
| Primary interface | `oaieval <completion_fn> <eval_name>` CLI |
| Model abstraction | `CompletionFn` interface |
| Eval definition format | YAML in `evals/registry/evals/` |
| Position in stack | Layer 4 — receives outputs from Layers 2 and 3 |

Sources: [README.md:54-56]()

---

