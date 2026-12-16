<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 5 Benchmark Harness · fetched 2026-12-07 -->

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/measurement.md](.github/ISSUE_TEMPLATE/measurement.md)
- [bench/README.md](bench/README.md)
- [bench/jobs.sh](bench/jobs.sh)
- [bench/test_jobs_failures.py](bench/test_jobs_failures.py)

</details>



## Purpose and Scope

The `bench/` directory contains the complete harness used to generate the comparative performance benchmarks, regression analyses, and task-quality metrics for `openset-llm` [bench/README.md:1-5](). The harness coordinates multi-arm evaluations, server orchestration, prompt injection, long-context evaluation, agent replay sessions, and statistical reporting across heterogenous CPU nodes [bench/README.md:1-12, 46-54](). 

This parent page provides a high-level overview of the benchmark harness components—including measurement runners, grading pipelines, statistical reporting tools, and configuration datasets. For detailed technical specifications, implementation mechanics, and advanced command-line usage, refer to the child pages linked throughout this document.

Sources: [bench/README.md:1-54]()

---

## Benchmark Harness Architecture

The benchmark workflow is orchestrated via shell drivers (`jobs.sh` and `box.sh`) that invoke specialized Python runners and benchmark tools, storing outputs in localized result trees for downstream statistical analysis [bench/jobs.sh:2-22](), [bench/README.md:15-41]().

Title: "Benchmark Execution Pipeline"
```mermaid
graph TD
  box["box.sh setup"] --> jobs["jobs.sh <phase>"]
  jobs -->|lb| lb_bin["llama-bench"]
  jobs -->|short| bench2["bench2.py"]
  jobs -->|ctx| ctxrun["ctxrun.py"]
  jobs -->|replay| rrun["rrun.py"]
  jobs -->|multi| multi["multi.py"]
  jobs -->|quality| eval["evaluate.py"]
  bench2 --> res["~/res/ results tree"]
  ctxrun --> res
  rrun --> res
  multi --> res
  lb_bin --> res
  res --> analyze["analyze.py"]
  analyze --> out["Tables & headline.json"]
```
Sources: [bench/jobs.sh:2-22](), [bench/README.md:15-41]()

---

## 5.1 Runners: bench2, rrun, ctxrun, multi

The measurement runners handle distinct interaction paradigms with the inference server. `bench2.py` manages sequential server benchmarking with prompt block shuffling across multiple arms [bench/README.md:47](). `rrun.py` executes recorded agent replay sessions under multi-turn chat dynamics [bench/README.md:49](). `ctxrun.py` tests long-context prefill and decode behavior against synthetic haystack plans [bench/README.md:48](). Finally, `multi.py` interfaces with server multi-streaming capabilities (`--multi 4`) to measure aggregate throughput and per-stream stability [bench/README.md:50]().

For details on server orchestration, process-group hygiene, sampling threads, Server-Sent Events (SSE) replay, and multi-stream execution, see [Runners: bench2, rrun, ctxrun, multi](#5.1).

Sources: [bench/README.md:47-50]()

---

## 5.2 Grading: evaluate.py

Task-quality gates—such as GSM8K-40 and the 160 HumanEval/MBPP coding problem set—are evaluated using `evaluate.py` [bench/README.md:52]() in conjunction with task configuration datasets [bench/jobs.sh:20](). The grader extracts code fences from model generations, sanitizes Abstract Syntax Trees (AST), strips main guards, and executes generated code within sandboxed environments to calculate `pass` versus `pass_raw` metrics [bench/README.md:52]().

For details on fence extraction, AST sanitization, main-guard stripping, sandboxed execution, and metric computations, see [Grading: evaluate.py](#5.2).

Sources: [bench/jobs.sh:20](), [bench/README.md:52]()

---

## 5.3 Analysis and Reporting

Once measurement phases complete across target boxes, the raw result files are collected and processed by `analyze.py` [bench/README.md:37-41](). This analysis engine computes summary statistics, calculates percentile bootstrap confidence intervals over medians, flags regressions, handles box/arm pooling, and emits structured metrics including `headline.json` [bench/README.md:39-41]().

Title: "Statistical Analysis Flow"
```mermaid
graph TD
  raw_dirs["raw/<box>/ res/ directories"] --> analyze["analyze.py"]
  analyze --> boots["Bootstrap CIs of Medians"]
  analyze --> reg["Regression Detection"]
  boots --> md["Markdown Tables"]
  reg --> md
  analyze --> head["headline.json"]
```
Sources: [bench/README.md:37-41]()

For details on statistical formulas, bootstrap implementation, regression criteria, and reporting outputs, see [Analysis and Reporting](#5.3).

Sources: [bench/README.md:37-41]()

---

## 5.4 Benchmark Configs and Datasets

The harness relies on a robust collection of configuration files and prompt sets to drive evaluations [bench/README.md:46-54](). This includes arm definition files (`arms_*.json`), standardized prompt sets (`prompts24.jsonl`, `prompts_diag.jsonl`), context plans (`plan_*.jsonl`), and environment orchestration scripts (`box.sh`, `jobs.sh`, `quick.sh`) [bench/jobs.sh:1-22](), [bench/README.md:10-12, 46-54]().

For details on arm JSON structures, prompt schemas, plan file syntax, and job provisioning scripts, see [Benchmark Configs and Datasets](#5.4).

Sources: [bench/jobs.sh:1-22](), [bench/README.md:10-12, 46-54]()

---

