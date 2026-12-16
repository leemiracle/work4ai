<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 5 Experiments and Evaluation · fetched 2026-11-16 -->

# Experiments and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/experiment.py](experiments/experiment.py)
- [run_experiment.py](run_experiment.py)

</details>



The experiments and evaluation module provides a benchmarking harness designed to assess the effectiveness of `mbased` optimization passes against synthetically generated boolean expressions and mixed boolean-arithmetic (MBA) obfuscations. This harness measures operation and variable counts across different stages of the pipeline: original expressions, obfuscated expressions, and simplified expressions [experiments/experiment.py:27-97](). 

For full technical details on random expression synthesis and substitution rules, see [Expression Generation and MBA Obfuscation](#5.1). For details on pipeline execution metrics and command-line visualization, see [Running Experiments and Plotting](#5.2).

## 5.1. Expression Generation and MBA Obfuscation

The experimentation harness relies on automated synthesis of boolean expressions and subsequent transformation using mixed boolean-arithmetic (MBA) obfuscation rules inspired by Obfuscator-LLVM. Random expressions are generated with a scaling number of variables $n$, parsed into abstract syntax trees (ASTs), and then subjected to instruction substitution before being passed into the `mbased` solver pipeline [experiments/experiment.py:47-75]().

```mermaid
graph TD
    sub51[""BooleanGenerator Synth [experiments/experiment.py:47]()""] --> ast51[""Parser AST [experiments/experiment.py:60]()""]
    ast51 --> obf51[""MBAObfuscator [experiments/experiment.py:68]()""]
    obf51 --> solver51[""Solver Pipeline [experiments/experiment.py:75]()""]
```
*Figure 5.1: Expression Generation and Obfuscation Pipeline.*

For details, see [Expression Generation and MBA Obfuscation](#5.1).

Sources: `experiments/experiment.py:47-75`

## 5.2. Running Experiments and Plotting

The benchmarking framework is orchestrated via `run_experiment()` in `experiments/experiment.py`, which iterates variable counts from $2$ to $n$, collects metrics using `OpCounter` and `VarCounter` visitors, and aggregates tuples containing performance data [experiments/experiment.py:15-95](). The command-line interface in `run_experiment.py` consumes these results to render comparative bar charts and line plots using `matplotlib` [run_experiment.py:8-129]().

```mermaid
graph TD
    cli52[""CLI Arguments [run_experiment.py:102]()""] --> exp52[""run_experiment [experiments/experiment.py:27]()""]
    exp52 --> metrics52[""OpCounter & VarCounter [experiments/experiment.py:15]()""]
    metrics52 --> plot52[""generate_plot [run_experiment.py:8]()""]
    plot52 --> matplotlib52[""matplotlib.pyplot [run_experiment.py:46]()""]
```
*Figure 5.2: Experiment Execution and Plotting Architecture.*

For details, see [Running Experiments and Plotting](#5.2).

Sources: `experiments/experiment.py:15-95`, `run_experiment.py:8-130`

---

