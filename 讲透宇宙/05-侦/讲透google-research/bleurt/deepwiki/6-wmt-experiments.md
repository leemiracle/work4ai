<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bleurt · page 6 WMT Experiments · fetched 2026-11-24 -->

# WMT Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/lib/bert_tokenization.py](bleurt/lib/bert_tokenization.py)
- [bleurt/wmt/benchmark.py](bleurt/wmt/benchmark.py)
- [wmt_experiments.md](wmt_experiments.md)

</details>



This page covers the WMT Metrics Shared Task benchmark suite included in the `bleurt/wmt/` package. Its purpose is to reproduce results from the BLEURT ACL 2020 and EMNLP 2021 papers by downloading human judgment ratings from the WMT datasets, fine-tuning BLEURT on them, and computing correlation scores against human ratings.

This page gives a structural overview. For detailed sub-topics, see:
- Data download and JSONL construction: [WMT Data Pipeline](#6.1)
- CLI flags and step-by-step execution: [Running the Benchmark](#6.2)
- Correlation metrics and evaluation logic: [Evaluation Metrics](#6.3)

For general fine-tuning documentation (which the benchmark internally invokes), see [Fine-tuning](#4) and [Fine-tuning Pipeline](#4.1).

---

## Purpose

The `bleurt/wmt/` package serves two goals:

1. **Data aggregation.** WMT human judgment data is spread across multiple archives and formats across years (2015–2019). `db_builder.py` fetches, normalises, and merges them into a single JSONL file that is directly consumable by BLEURT's fine-tuning pipeline.

2. **End-to-end benchmarking.** `benchmark.py` chains data download → fine-tuning → evaluation into a single command, allowing reproducible comparison with published paper results.

---

## Three-Stage Pipeline

**Pipeline overview — `run_benchmark()` in `bleurt/wmt/benchmark.py`**

```mermaid
flowchart TD
    A["Stage 1: Data preparation\ndb_builder.create_wmt_dataset()"] --> B["db_builder.postprocess()"]
    B --> C["db_builder.shuffle_split()\n(train / dev split)"]
    C --> D["Stage 2: Fine-tuning\nfinetune.run_finetuning_pipeline()"]
    D --> E["Stage 3: Evaluation\nevaluator.eval_checkpoint()"]
    E --> F["results.json"]
```

Sources: [bleurt/wmt/benchmark.py:48-98]()

The three stages map to three modules:

| Stage | Module | Key entry point |
|-------|--------|----------------|
| Data preparation | `bleurt/wmt/db_builder.py` | `create_wmt_dataset()`, `postprocess()`, `shuffle_split()` |
| Fine-tuning | `bleurt/finetune.py` | `run_finetuning_pipeline()` |
| Evaluation | `bleurt/wmt/evaluator.py` | `eval_checkpoint()` |

Sources: [bleurt/wmt/benchmark.py:19-22](), [bleurt/wmt/benchmark.py:67-96]()

---

## Module Relationships

**Code-level module dependency graph**

```mermaid
graph TD
    bench["bleurt/wmt/benchmark.py\nrun_benchmark()"] --> db["bleurt/wmt/db_builder.py\ncreate_wmt_dataset()\npostprocess()\nshuffle_split()"]
    bench --> ft["bleurt/finetune.py\nrun_finetuning_pipeline()"]
    bench --> ev["bleurt/wmt/evaluator.py\neval_checkpoint()\neval_prediction_file()"]
    db --> dl["bleurt/wmt/downloaders.py\nWMTImporter\nImporter1516 / Importer17\nImporter18 / Importer19"]
    dl --> arch["WMT archive URLs\n(fetched at runtime)"]
    ft --> ckpt["BLEURT checkpoint\n(SavedModel export)"]
    ckpt --> ev
```

Sources: [bleurt/wmt/benchmark.py:19-22](), [bleurt/wmt/benchmark.py:67-96]()

---

## Data Flow

The intermediate files produced during a benchmark run are placed under the directory specified by `--data_dir` (default: `/tmp/wmt_data`).

```mermaid
flowchart LR
    wmt_archives["WMT archives\n(remote)"] -->|"download"| raw["raw ratings"]
    raw -->|"create_wmt_dataset()"| train_jsonl["train_ratings.json\n(JSONL)"]
    raw -->|"create_wmt_dataset()"| test_jsonl["test_ratings.json\n(JSONL)"]
    train_jsonl -->|"postprocess()"| ptrain["postprocessed train"]
    ptrain -->|"shuffle_split()"| train_split["train_ratings.json\n(train portion)"]
    ptrain -->|"shuffle_split()"| dev_split["dev_ratings.json"]
    test_jsonl -->|"postprocess()"| ptest["postprocessed test"]
    train_split --> finetuning["run_finetuning_pipeline()"]
    dev_split --> finetuning
    finetuning --> export["export_dir\n(BLEURT checkpoint)"]
    ptest --> eval["eval_checkpoint()"]
    export --> eval
    eval --> results["results.json"]
```

Sources: [bleurt/wmt/benchmark.py:57-96]()

---

## Supported Year Range

Data from years 2015 through 2019 is supported. The `train_years` and `test_years` flags accept space-separated lists of years.

| Flag | Default | Description |
|------|---------|-------------|
| `train_years` | `"2015 2016"` | Years used to build train and dev sets |
| `test_years` | `"2017"` | Years used to build the test set |
| `dev_ratio` | *(from finetune flags)* | Fraction of training data held out as dev |
| `average_duplicates_on_test` | `True` | Average multiple ratings per candidate; set to `False` for WMT18/WMT19 paper comparisons |
| `data_dir` | `/tmp/wmt_data` | Output directory for intermediate and final files |

> **Note on `average_duplicates_on_test`:** For years 2018 and 2019, the WMT shared task organisers began averaging duplicate ratings. To replicate paper results exactly for those years, set `--average_duplicates_on_test=False`. [wmt_experiments.md:60-67]()

Sources: [bleurt/wmt/benchmark.py:30-46](), [wmt_experiments.md:60-67]()

---

## Pre-trained Distilled Models (EMNLP 2021)

The EMNLP 2021 paper ([arxiv 2110.06341](wmt_experiments.md)) released a set of distilled models trained on WMT and Wikipedia data. These can be used directly with `BleurtScorer` (see [Python API](#2.2)) without running the benchmark from scratch.

| Model | Architecture | Language scope |
|-------|-------------|---------------|
| Teacher | RemBERT-32 | All |
| RemBERT-3 | 3-layer distilled | All |
| RemBERT-6 | 6-layer distilled | All |
| RemBERT-12 | 12-layer distilled | All |
| RemBERT-12 (cluster 1) | 12-layer distilled | Germanic |
| RemBERT-12 (cluster 2) | 12-layer distilled | Romance |
| RemBERT-12 (cluster 3) | 12-layer distilled | Indo-Iranian-Tamil |
| RemBERT-12 (cluster 4) | 12-layer distilled | Slavic-Finno-Ugric-Kazakh-Turkish |
| RemBERT-12 (cluster 5) | 12-layer distilled | Sino-Tibetan-Japanese |

For a full comparison of available checkpoints including BLEURT-20 and historical BERT-based ones, see [Available Checkpoints](#3.1).

Sources: [wmt_experiments.md:21-33]()

---

## ACL 2020 Paper Reproduction

The ACL 2020 results (English only, Table 2) can be reproduced using `benchmark.py`. The script downloads the data, trains from a raw BERT checkpoint, and reports correlations. The required BERT checkpoint files (`bert_config.json`, `vocab.txt`, initial variables) must be provided via flags.

Key flags needed:

| Flag | Example value | Purpose |
|------|--------------|---------|
| `init_checkpoint` | `bleurt/test_checkpoint/variables/variables` | Initial BERT weights |
| `bert_config_file` | `bleurt/test_checkpoint/bert_config.json` | BERT architecture config |
| `vocab_file` | `bleurt/test_checkpoint/vocab.txt` | WordPiece vocabulary |
| `num_train_steps` | `20000` | Training duration |

> Exact correlations will differ slightly from published values due to initialisation randomness; expect differences of 0.001–0.1. [wmt_experiments.md:65-67]()

Sources: [wmt_experiments.md:43-67]()

---

## Child Pages

| Page | Content |
|------|---------|
| [WMT Data Pipeline](#6.1) | `WMTImporter` class hierarchy, archive fetching, JSONL format, `postprocess()`, train/dev split logic |
| [Running the Benchmark](#6.2) | All CLI flags, step-by-step instructions, output file descriptions |
| [Evaluation Metrics](#6.3) | `eval_checkpoint()`, `eval_prediction_file()`, Kendall/Pearson/Spearman/WMT-DA-RR metrics, segment vs. system level |

---

