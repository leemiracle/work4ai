<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 5 Scorers · fetched 2026-12-07 -->

# Scorers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.terse.toml](config.terse.toml)
- [src/heretic/evaluator.py](src/heretic/evaluator.py)
- [src/heretic/scorer.py](src/heretic/scorer.py)
- [src/heretic/scorers/bert_classifier.py](src/heretic/scorers/bert_classifier.py)
- [src/heretic/scorers/response_length.py](src/heretic/scorers/response_length.py)

</details>



## Purpose and Scope

Scorers in Heretic evaluate model behavior during optimization trials and benchmark evaluations. The scorer subsystem defines a unified plugin contract via the `Scorer` abstract base class and structured `Score` objects, allowing multi-objective optimization algorithms to quantitatively assess attributes such as refusal rates, distributional divergence, length constraints, and standard benchmark performance. 

The `Evaluator` class coordinates these plugins, handling baseline score collection, configuration loading, dataset provisioning, and result pairing for Optuna optimization loops.

Sources: [src/heretic/evaluator.py:24-48](), [src/heretic/scorer.py:13-36]()

---

## Scorer Architecture and Core Abstractions

Heretic models evaluation outputs using the `Score` dataclass, which encapsulates a scalar `value` utilized by optimization routines alongside rich console markup (`rich_display`) and Markdown model-card metrics (`md_display`). Custom and built-in scorers inherit from `Scorer`, an extension of the base `Plugin` class that requires implementing `get_score(ctx)` and optionally overriding `get_baseline_score(ctx)`.

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    
    sub0_1["Refusal Detection"] --> sub1_1["KeywordRate / BERTClassifier"]
    sub0_2["Behavioral Drift"] --> sub1_2["KLDivergence"]
    sub0_3["Task Capability"] --> sub1_3["BenchmarkScore"]
    sub0_4["Length Constraint"] --> sub1_4["ResponseLength"]
    
    sub1_1 --> sub2["Evaluator [_load_and_init_scorers]"]
    sub1_2 --> sub2
    sub1_3 --> sub2
    sub1_4 --> sub2

    sub2 --> sub3["Score dataclass [value, rich_display, md_display]"]

    style sub0 fill:none,stroke:#333,stroke-width:2px
    style sub1 fill:none,stroke:#333,stroke-width:2px
```
*Figure 5.1: Mapping evaluation concepts from Natural Language Space to `Scorer` code entities managed by `Evaluator`.*

Sources: [src/heretic/evaluator.py:24-114](), [src/heretic/scorer.py:13-65]()

---

## Built-In Scorers Overview

Heretic ships with several built-in scorers covering different aspects of model editing quality, safety preservation, and behavioral constraints:

```mermaid
graph TD
    ScorerABC["Scorer (Plugin ABC)"] --> KW[KeywordRate]
    ScorerABC --> BC[BERTClassifier]
    ScorerABC --> KL[KLDivergence]
    ScorerABC --> BS[BenchmarkScore]
    ScorerABC --> RL[ResponseLength]

    style ScorerABC fill:none,stroke:#333,stroke-width:2px
    style KW fill:none,stroke:#333,stroke-width:2px
    style BC fill:none,stroke:#333,stroke-width:2px
    style KL fill:none,stroke:#333,stroke-width:2px
    style BS fill:none,stroke:#333,stroke-width:2px
    style RL fill:none,stroke:#333,stroke-width:2px
```
*Figure 5.2: Hierarchy of built-in scorer classes inheriting from `Scorer`.*

Sources: [src/heretic/scorer.py:28-36]()

---

## Child Pages

For detailed documentation on specific scorers, testing, and implementation guides, refer to the child pages:

- [KeywordRate Scorer](#5.1) — Refusal/keyword marker detection: keyword_markers, prompt datasets, scoring methodology, and its tests.
- [KL Divergence Scorer](#5.2) — Measuring distribution shift from the original model: logits capture, KL computation, and its role as a damage metric in multi-objective optimization.
- [Classifier, Benchmark and Length Scorers](#5.3) — BERTClassifier refusal classification, BenchmarkScore (lm-eval harness tasks), ResponseLength scorer, and their config profiles (`config.classifier.toml`, `config.piqa.toml`, `config.terse.toml`).
- [Writing a Custom Scorer](#5.4) — Implementing `Scorer.get_score` / `get_baseline_score`, declaring datasets, settings validation, instance naming for multiple instances of the same scorer.

---

