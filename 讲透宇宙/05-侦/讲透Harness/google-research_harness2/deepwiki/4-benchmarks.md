<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 4 Benchmarks · fetched 2026-11-13 -->

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BENCHMARKS.md](docs/BENCHMARKS.md)
- [harness2/benchmarks/jobbench.py](harness2/benchmarks/jobbench.py)

</details>



The `harness2/benchmarks/` package provides the adapter seam, task discovery, execution, and grading mechanics for evaluating recursive agent harnesses across diverse professional and technical domains [harness2/benchmarks/__init__.py:1-15](). Harness² integrates three core benchmark suites: JobBench (`jb`), LAB (`lab`), and WorkBuddy-Bench (`wb`) [docs/BENCHMARKS.md:11-124](). 

Each benchmark is supported by dedicated setup scripts, environment verification checks, execution runtimes, and grading pipelines accessed through the command-line interface [docs/BENCHMARKS.md:18-24]().

### Benchmark Discovery and Selection Flow
```mermaid
graph TD
    "CLI Entrypoint" --> "discover(bench, subset)"
    "discover(bench, subset)" -->|"jb"| JB["config.jb_repo()"]
    "discover(bench, subset)" -->|"lab"| LAB["config.lab_repo()"]
    "discover(bench, subset)" -->|"wb"| WB["config.wb_repo()"]
    JB --> S["select(tasks, split, path, benchmark)"]
    LAB --> S
    WB --> S
    S --> "Filtered Task List"
```
Sources: `harness2/benchmarks/__init__.py:1-16()`, `harness2/benchmarks/tasks.py:26-89()`

---

## 4.1. JobBench (jb)

JobBench evaluates professional reasoning tasks sourced from public Hugging Face datasets and structured by occupation directories [docs/BENCHMARKS.md:41-47](). Setup configures dataset checkouts, document extraction tools, and reasoning-aware judge patches [docs/BENCHMARKS.md:58-62](). 

For complete details on JobBench adapters, opencode runner integration, and domain partitions, see [JobBench (jb)](#4.1).

Sources: `docs/BENCHMARKS.md:41-73()`, `harness2/benchmarks/jobbench.py:1-156()`

---

## 4.2. LAB (lab)

LAB provides legal-work tasks featuring source documents and rubric-based grading grouped by practice areas [docs/BENCHMARKS.md:11-15](). The adapter isolates criteria from the improver's material and requires external document utilities like Pandoc and Poppler [docs/BENCHMARKS.md:14-16]().

For deep technical details on the LAB adapter, runner configuration, and Vertex judge integration, see [LAB (lab)](#4.2).

Sources: `docs/BENCHMARKS.md:11-40()`

---

## 4.3. WorkBuddy-Bench (wb)

WorkBuddy-Bench spans office, web, and code subsets, requiring a Docker-based Harbor runtime environment [docs/BENCHMARKS.md:74-78](). Tasks are discovered via `task.toml` and `instruction.md` files, with rollouts executing inside isolated benchmark containers [docs/BENCHMARKS.md:117-120]().

For information on subset configurations, container mounts, proxy setups, and rendering, see [WorkBuddy-Bench (wb)](#4.3).

Sources: `docs/BENCHMARKS.md:74-125()`

---

## 4.4. Task Selection & Splitting

Task discovery and partition selection are handled centrally via `harness2/benchmarks/tasks.py` [harness2/benchmarks/tasks.py:15-88](). The `discover()` function scans benchmark repositories to map sorted task IDs to their respective domains (such as occupation, practice area, or role/category) [harness2/benchmarks/tasks.py:26-59](). The `select()` function handles dataset splitting (`train`, `test`, or `all`) using external split files [harness2/benchmarks/tasks.py:62-88]().

### Benchmark Execution and Evaluation Lifecycle
```mermaid
graph TD
    "harness2-setup" -->|"Prepare Environment"| "harness2-check"
    "harness2-check" -->|"Verify Health"| "harness2"
    "harness2" -->|"Execute Rollouts"| "harness2-judge"
    "harness2-judge" -->|"Score Outputs"| "harness2-report"
```
Sources: `docs/BENCHMARKS.md:18-24()`, `harness2/benchmarks/tasks.py:26-89()`

For details on task registry patterns, domain filters, maximum task bounds, and split-file generation tooling, see [Task Selection & Splitting](#4.4).

Sources: `harness2/benchmarks/tasks.py:1-89()`

---

