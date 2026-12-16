<!-- source: DeepWiki mcp.deepwiki.com · repo Arize-ai/phoenix · page 7 Examples, Tutorials & Benchmarks · fetched 2026-11-19 -->

# Examples, Tutorials & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx](docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx)
- [docs/phoenix/cookbook/evaluation/trace-level-evaluation.mdx](docs/phoenix/cookbook/evaluation/trace-level-evaluation.mdx)
- [docs/phoenix/evaluation/concepts-evals/decision-models-as-a-judge.mdx](docs/phoenix/evaluation/concepts-evals/decision-models-as-a-judge.mdx)
- [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx](docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx)
- [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts](js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts)
- [packages/phoenix-evals/src/phoenix/evals/metrics/retrieval_relevance.py](packages/phoenix-evals/src/phoenix/evals/metrics/retrieval_relevance.py)
- [tutorials/evals/_run_evals_quickstart.py](tutorials/evals/_run_evals_quickstart.py)
- [tutorials/evals/evals_quickstart.ipynb](tutorials/evals/evals_quickstart.ipynb)
- [tutorials/evals/evaluate_agent.ipynb](tutorials/evals/evaluate_agent.ipynb)
- [tutorials/evals/optimizing_llm_as_a_judge_prompts.ipynb](tutorials/evals/optimizing_llm_as_a_judge_prompts.ipynb)
- [tutorials/evals/session_level_evals.ipynb](tutorials/evals/session_level_evals.ipynb)
- [tutorials/evals/trace_level_evals.ipynb](tutorials/evals/trace_level_evals.ipynb)
- [tutorials/llm_ops_overview.ipynb](tutorials/llm_ops_overview.ipynb)

</details>



This page provides an overview of the educational material, interactive walkthroughs, runnable demo applications, and evaluation benchmark suites shipped with the Phoenix repository. These resources are designed to help developers quickly understand how to integrate OpenTelemetry tracing, run LLM-as-a-Judge evaluations, construct multi-turn agent workflows, and execute experiments across both Python and TypeScript ecosystems.

For deep technical details, implementation specifics, and step-by-step guides, refer to the child pages:
- Python notebooks and agent applications: [Python Notebooks & Example Agents](#7.1)
- TypeScript examples and benchmarking tools: [TypeScript Example Apps & Benchmarks](#7.2)
- Documentation architecture and Mintlify site guides: [Documentation Site & Guides](#7.3)

---

## 7.1 Python Notebooks & Example Agents

The Phoenix repository includes an extensive collection of Jupyter notebooks (`tutorials/`) and full-stack runnable agent applications (`examples/`). These materials cover fundamental LLMOps workflows, including automatic OpenTelemetry instrumentation via `phoenix.otel` (`tutorials/llm_ops_overview.ipynb:100-103`), trace-level and session-level evaluations using `arize-phoenix-evals` (`tutorials/evals/trace_level_evals.ipynb:67-68`, `tutorials/evals/session_level_evals.ipynb:84-85`), synthetic dataset generation, and multi-agent orchestration frameworks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive LLMOps Walkthroughs"] --> B["Trace & Session Evaluations"]
        A --> C["Runnable Code Generation Agent"]
        A --> D["Computer Use & RAG Agents"]
    end
    subgraph "Code Entity Space"
        B --> E["tutorials/llm_ops_overview.ipynb"]
        B --> F["tutorials/evals/trace_level_evals.ipynb"]
        B --> G["tutorials/evals/session_level_evals.ipynb"]
        C --> H["examples/code_gen_agent/app.py"]
        D --> I["examples/rag_agent/agent.py"]
    end
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```

For complete details on configuring notebooks, setting up OpenInference instrumentors, and running reference agent architectures such as `code_gen_agent`, `rag_agent`, and `computer_use_agent`, see [Python Notebooks & Example Agents](#7.1).

Sources:
- `tutorials/llm_ops_overview.ipynb:1-50` [tutorials/llm_ops_overview.ipynb:1-50]()
- `tutorials/evals/trace_level_evals.ipynb:1-45` [tutorials/evals/trace_level_evals.ipynb:1-45]()
- `tutorials/evals/session_level_evals.ipynb:1-68` [tutorials/evals/session_level_evals.ipynb:1-68]()

---

## 7.2 TypeScript Example Apps & Benchmarks

In addition to Python tooling, Phoenix provides TypeScript and JavaScript demonstration applications, client integrations, and evaluation benchmark suites (`js/examples/` and `js/benchmarks/`). These resources demonstrate how to capture traces from Vercel AI SDK and Mastra applications, interact with the Phoenix GraphQL/REST APIs using strongly-typed TypeScript clients, and measure agent performance against standardized evaluation benchmarks such as `createRetrievalRelevanceEvaluator` [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts:64-84] and benchmark packages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        U["TypeScript Agent Demos"] --> V["Vercel AI SDK Integration"]
        U --> W["Evaluation Benchmarks & Runner"]
    end
    subgraph "Code Entity Space"
        V --> X["js/examples/vercel-ai-sdk/"]
        W --> Y["js/benchmarks/evals-benchmarks/"]
    end
    style U fill:none,stroke:none
    style V fill:none,stroke:none
    style W fill:none,stroke:none
    style X fill:none,stroke:none
    style Y fill:none,stroke:none
```

For comprehensive documentation on TypeScript example apps, Vercel AI SDK converters, experiment runners, and evaluation benchmark suites, see [TypeScript Example Apps & Benchmarks](#7.2).

Sources:
- `js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts:64-84` [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts:64-84]()

---

## 7.3 Documentation Site & Guides

The `docs/` directory houses the Mintlify-based documentation site organization, covering getting started guides, integration cookbooks, release notes, self-hosting configurations, and SDK API references [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx:1-25] and session-level evaluation cookbooks [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx:1-30]. Contributions to documentation are structured around Markdown (`.mdx`) files and configuration mappings in `docs.json`.

For details on site architecture, guide organization, and contribution guidelines, see [Documentation Site & Guides](#7.3).

Sources:
- `docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx:1-25` [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx:1-25]()
- `docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx:1-30` [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx:1-30]()

---

