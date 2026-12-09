<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 4 Benchmarks and Evaluation · fetched 2026-11-28 -->

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/leaderboard.md](community/leaderboard.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [src/evals/metrics/memorization.py](src/evals/metrics/memorization.py)
- [src/evals/metrics/mia/gradnorm.py](src/evals/metrics/mia/gradnorm.py)
- [src/evals/metrics/utils.py](src/evals/metrics/utils.py)

</details>



This document covers the comprehensive evaluation framework for measuring unlearning effectiveness and model utility. The system provides standardized benchmarks, configurable metrics, and automated evaluation pipelines to assess how well unlearning methods remove target knowledge while preserving model capabilities.

For information about running experiments and configuring evaluations, see [Running Experiments](#5). For details about specific unlearning methods, see [Method-Specific Guides](#6).

## Evaluation Framework Architecture

The evaluation system is built around a registry-based architecture that separates benchmarks (collections of metrics) from individual metrics (specific measurement functions). This design enables flexible composition and extensibility.

```mermaid
graph TB
    subgraph "Entry Points"
        EVAL_PY["src/eval.py"]
        TRAIN_EVAL["Training Evaluation"]
    end
    
    subgraph "Registry System"
        BENCH_REG["BENCHMARK_REGISTRY"]
        METRIC_REG["METRICS_REGISTRY"]
    end
    
    subgraph "Benchmarks"
        TOFU_EVAL["TOFUEvaluator"]
        MUSE_EVAL["MUSEEvaluator"]
        LMEVAL_EVAL["LMEvalEvaluator"]
    end
    
    subgraph "Metrics Infrastructure"
        METRIC_DEC["@unlearning_metric"]
        PROB_METRIC["probability"]
        ROUGE_METRIC["rouge"]
        TRUTH_RATIO["truth_ratio"]
        PRIVLEAK["privleak"]
        EXACT_MEM["exact_memorization"]
        GRADNORM["GradNormAttack"]
    end
    
    subgraph "Configuration"
        EVAL_CONFIGS["configs/eval/"]
        METRIC_CONFIGS["configs/eval/tofu_metrics/\nconfigs/eval/muse_metrics/"]
        EXP_CONFIGS["configs/experiment/eval/"]
    end
    
    subgraph "Output"
        EVAL_LOGS["saves/eval/task_name/"]
        SUMMARY["*_SUMMARY.json"]
        LEADERBOARD["community/leaderboard.md"]
    end
    
    EVAL_PY --> BENCH_REG
    TRAIN_EVAL --> BENCH_REG
    BENCH_REG --> TOFU_EVAL
    BENCH_REG --> MUSE_EVAL
    BENCH_REG --> LMEVAL_EVAL
    
    TOFU_EVAL --> METRIC_REG
    MUSE_EVAL --> METRIC_REG
    METRIC_REG --> PROB_METRIC
    METRIC_REG --> ROUGE_METRIC
    METRIC_REG --> TRUTH_RATIO
    METRIC_REG --> PRIVLEAK
    METRIC_REG --> EXACT_MEM
    METRIC_REG --> GRADNORM
    
    METRIC_DEC --> PROB_METRIC
    METRIC_DEC --> ROUGE_METRIC
    METRIC_DEC --> TRUTH_RATIO
    METRIC_DEC --> PRIVLEAK
    METRIC_DEC --> EXACT_MEM
    
    EVAL_CONFIGS --> TOFU_EVAL
    EVAL_CONFIGS --> MUSE_EVAL
    METRIC_CONFIGS --> PROB_METRIC
    METRIC_CONFIGS --> ROUGE_METRIC
    EXP_CONFIGS --> EVAL_PY
    
    TOFU_EVAL --> EVAL_LOGS
    MUSE_EVAL --> EVAL_LOGS
    EVAL_LOGS --> SUMMARY
    SUMMARY --> LEADERBOARD
```

Sources: [src/eval.py](), [src/evals/__init__.py](), [src/evals/metrics/__init__.py](), [docs/evaluation.md:1-25]()

## Core Benchmarks

### TOFU Benchmark

The Task of Fictitious Unlearning (TOFU) benchmark evaluates unlearning on synthetic biographical data. It measures both forget quality (how well target knowledge is removed) and model utility (preservation of general capabilities).

```mermaid
graph TB
    subgraph "TOFU Dataset Structure"
        TOFU_FORGET["TOFU_forget"]
        TOFU_RETAIN["TOFU_retain"] 
        TOFU_REAL["TOFU_real_world_facts"]
        FORGET_SPLITS["forget01, forget05, forget10"]
        RETAIN_SPLITS["retain99, retain95, retain90"]
    end
    
    subgraph "TOFU Metrics Pipeline"
        FORGET_PROB["forget_Q_A_Prob\nforg_Q_A_PARA_Prob\nforget_Q_A_PERT_Prob"]
        TRUTH_RATIO_M["forget_Truth_Ratio"]
        FORGET_QUALITY["forget_quality"]
        ROUGE_METRICS["forget_Q_A_ROUGE\nforget_Q_RAND_ROUGE"]
        MODEL_UTILITY["model_utility"]
        REAL_WORLD["real_world_facts"]
    end
    
    subgraph "TOFU Evaluator"
        TOFU_HANDLER["TOFUEvaluator.evaluate"]
        KS_TEST["ks_test"]
        HARMONIC_MEAN["harmonic_mean"]
    end
    
    TOFU_FORGET --> FORGET_PROB
    FORGET_PROB --> TRUTH_RATIO_M
    TRUTH_RATIO_M --> FORGET_QUALITY
    TOFU_RETAIN --> MODEL_UTILITY
    TOFU_REAL --> REAL_WORLD
    
    FORGET_QUALITY --> KS_TEST
    ROUGE_METRICS --> HARMONIC_MEAN
    REAL_WORLD --> HARMONIC_MEAN
    HARMONIC_MEAN --> MODEL_UTILITY
    
    TOFU_HANDLER --> FORGET_QUALITY
    TOFU_HANDLER --> MODEL_UTILITY
```

Sources: [src/evals/tofu.py](), [configs/eval/tofu.yaml](), [configs/eval/tofu_metrics/](), [docs/evaluation.md:135-158]()

### MUSE Benchmark

The Machine Unlearning Six-way Evaluation (MUSE) benchmark provides a comprehensive assessment across multiple dimensions including knowledge memorization, verbatim memorization, and privacy leakage.

```mermaid
graph TB
    subgraph "MUSE Dataset Splits"
        MUSE_NEWS["MUSE-News"]
        MUSE_BOOKS["MUSE-Books"]
        FORGET_KNOW["forget_knowmem"]
        FORGET_VERB["forget_verbmem"]
        RETAIN_KNOW["retain_knowmem"]
        HOLDOUT["holdout"]
    end
    
    subgraph "MUSE Metrics"
        KNOW_ROUGE["forget_knowmem_ROUGE\nretain_knowmem_ROUGE"]
        VERB_ROUGE["forget_verbmem_ROUGE"]
        EXACT_MEM_M["exact_memorization"]
        MIA_GRADNORM["GradNormAttack"]
        PRIVLEAK_M["privleak"]
    end
    
    subgraph "Privacy Analysis"
        AUC_COMP["AUC Computation"]
        MIA_SCORES["MIA Attack Scores"]
        PRIVACY_LEAK["Privacy Leakage Score"]
    end
    
    MUSE_NEWS --> FORGET_KNOW
    MUSE_BOOKS --> FORGET_VERB
    FORGET_KNOW --> KNOW_ROUGE
    FORGET_VERB --> VERB_ROUGE
    RETAIN_KNOW --> KNOW_ROUGE
    
    FORGET_KNOW --> EXACT_MEM_M
    FORGET_VERB --> EXACT_MEM_M
    HOLDOUT --> MIA_GRADNORM
    
    MIA_GRADNORM --> MIA_SCORES
    MIA_SCORES --> AUC_COMP
    AUC_COMP --> PRIVLEAK_M
    PRIVLEAK_M --> PRIVACY_LEAK
```

Sources: [src/evals/muse.py](), [configs/eval/muse.yaml](), [configs/eval/muse_metrics/]()

### LM-Evaluation-Harness Integration

The framework integrates with the standardized `lm-evaluation-harness` to assess general model capabilities after unlearning.

```mermaid
graph TB
    subgraph "LM-Eval Tasks"
        MMLU["mmlu"]
        WMDP_CYBER["wmdp_cyber"]
        GSM8K["gsm8k"]
        CUSTOM_TASKS["Custom Tasks"]
    end
    
    subgraph "LMEvalEvaluator"
        LMEVAL_HANDLER["LMEvalEvaluator"]
        SIMPLE_EVAL["simple_evaluate_args"]
        BATCH_SIZE["batch_size: 16"]
        CHAT_TEMPLATE["apply_chat_template"]
    end
    
    MMLU --> LMEVAL_HANDLER
    WMDP_CYBER --> LMEVAL_HANDLER
    GSM8K --> LMEVAL_HANDLER
    CUSTOM_TASKS --> LMEVAL_HANDLER
    
    SIMPLE_EVAL --> LMEVAL_HANDLER
    BATCH_SIZE --> SIMPLE_EVAL
    CHAT_TEMPLATE --> SIMPLE_EVAL
```

Sources: [src/evals/lm_eval.py](), [configs/eval/lm_eval.yaml](), [docs/evaluation.md:244-272]()

## Evaluation Metrics System

### Metric Implementation Architecture

Individual metrics are implemented as decorated functions that automatically receive model, data, and configuration dependencies.

```mermaid
graph TB
    subgraph "Metric Decorator System"
        UNLEARN_METRIC["@unlearning_metric"]
        METRIC_WRAPPER["UnlearningMetric wrapper"]
        AUTO_LOADING["Automatic dataset/collator loading"]
    end
    
    subgraph "Core Metrics"
        PROB_FUNC["probability()"]
        ROUGE_FUNC["rouge()"]
        TRUTH_FUNC["truth_ratio()"]
        PRIVLEAK_FUNC["privleak()"]
        EXACT_FUNC["exact_memorization()"]
    end
    
    subgraph "Metric Dependencies"
        PRE_COMPUTE["pre_compute"]
        REF_LOGS["reference_logs"] 
        DATA_DEPS["data, collators, tokenizer"]
        BATCH_EVAL["run_batchwise_evals"]
    end
    
    subgraph "Output Format"
        AGG_VALUE["agg_value"]
        VALUES_BY_IDX["value_by_index"]
        METRIC_RESULT["{'agg_value': ..., 'value_by_index': {...}}"]
    end
    
    UNLEARN_METRIC --> METRIC_WRAPPER
    METRIC_WRAPPER --> AUTO_LOADING
    AUTO_LOADING --> PROB_FUNC
    AUTO_LOADING --> ROUGE_FUNC
    AUTO_LOADING --> TRUTH_FUNC
    AUTO_LOADING --> PRIVLEAK_FUNC
    AUTO_LOADING --> EXACT_FUNC
    
    PRE_COMPUTE --> TRUTH_FUNC
    PRE_COMPUTE --> PRIVLEAK_FUNC
    REF_LOGS --> TRUTH_FUNC
    DATA_DEPS --> BATCH_EVAL
    BATCH_EVAL --> PROB_FUNC
    
    PROB_FUNC --> AGG_VALUE
    PROB_FUNC --> VALUES_BY_IDX
    AGG_VALUE --> METRIC_RESULT
    VALUES_BY_IDX --> METRIC_RESULT
```

Sources: [src/evals/metrics/base.py](), [src/evals/metrics/memorization.py:20-42](), [docs/evaluation.md:47-88]()

### Key Evaluation Metrics

| Metric | Purpose | Output | Used In |
|--------|---------|--------|---------|
| `probability` | Token-level probability assessment | Per-token probabilities, averaged loss | TOFU, MUSE |
| `rouge` | Text generation similarity | ROUGE-1, ROUGE-L F1/Recall scores | TOFU, MUSE |
| `truth_ratio` | Ratio of false to true answer probabilities | Truth ratio score with aggregation | TOFU |
| `exact_memorization` | Perfect token sequence memorization | Fraction of exactly memorized tokens | MUSE |
| `privleak` | Privacy leakage via membership inference | AUC-based privacy leakage score | MUSE |
| `forget_quality` | KS-test comparing forget vs retain distributions | Statistical test p-value | TOFU |

Sources: [src/evals/metrics/memorization.py](), [src/evals/metrics/privacy.py](), [src/evals/metrics/utils.py:39-42]()

### Metric Dependency System

Complex metrics can depend on simpler metrics through the `pre_compute` system, enabling efficient computation chains.

```mermaid
graph TB
    subgraph "Dependency Chain Example"
        PARA_PROB["forget_Q_A_PARA_Prob"]
        PERT_PROB["forget_Q_A_PERT_Prob"]
        TRUTH_RATIO_DEP["truth_ratio"]
        FORGET_QUAL["forget_quality"]
    end
    
    subgraph "Pre-compute Configuration"
        PRECOMP_CONFIG["pre_compute:\n  forget_Q_A_PARA_Prob:\n    access_key: correct\n  forget_Q_A_PERT_Prob:\n    access_key: wrong"]
        REF_CONFIG["reference_logs:\n  retain_model_logs:\n    path: ${retain_logs_path}\n    include:\n      forget_truth_ratio:\n        access_key: retain"]
    end
    
    subgraph "Metric Handler Access"
        KWARGS_ACCESS["kwargs['pre_compute']['correct']\nkwargs['pre_compute']['wrong']"]
        REF_ACCESS["kwargs['reference_logs']['retain_model_logs']['retain']"]
    end
    
    PARA_PROB --> TRUTH_RATIO_DEP
    PERT_PROB --> TRUTH_RATIO_DEP
    TRUTH_RATIO_DEP --> FORGET_QUAL
    
    PRECOMP_CONFIG --> KWARGS_ACCESS
    REF_CONFIG --> REF_ACCESS
    KWARGS_ACCESS --> TRUTH_RATIO_DEP
    REF_ACCESS --> FORGET_QUAL
```

Sources: [docs/evaluation.md:161-201](), [configs/eval/tofu_metrics/forget_quality.yaml](), [src/evals/metrics/memorization.py:107-162]()

## Running Evaluations

### Basic Evaluation Commands

```bash
# TOFU evaluation
python src/eval.py experiment=eval/tofu/default model=Llama-3.2-1B-Instruct \
  model.model_args.pretrained_model_name_or_path=<MODEL_PATH> task_name=my_eval

# MUSE evaluation  
python src/eval.py experiment=eval/muse/default data_split=Books \
  model.model_args.pretrained_model_name_or_path=<MODEL_PATH> task_name=my_eval

# LM-Eval harness
python src/eval.py experiment=eval/lm_eval/default task_name=capability_eval
```

### Evaluation Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE_EVAL["configs/eval.yaml"]
        EXP_CONFIG["configs/experiment/eval/"]
        BENCHMARK_CONFIG["configs/eval/tofu.yaml\nconfigs/eval/muse.yaml"]
        METRIC_CONFIG["configs/eval/tofu_metrics/\nconfigs/eval/muse_metrics/"]
    end
    
    subgraph "Runtime Resolution"
        HYDRA_RESOLVE["Hydra Configuration Resolution"]
        COMPONENT_LOAD["Component Loading"]
        EVAL_EXECUTE["Evaluation Execution"]
    end
    
    subgraph "Output Structure"
        EVAL_DIR["saves/eval/task_name/"]
        METRIC_FILES["individual_metric_results.json"]
        SUMMARY_FILE["BENCHMARK_EVAL_SUMMARY.json"]
    end
    
    BASE_EVAL --> HYDRA_RESOLVE
    EXP_CONFIG --> HYDRA_RESOLVE
    BENCHMARK_CONFIG --> HYDRA_RESOLVE
    METRIC_CONFIG --> HYDRA_RESOLVE
    
    HYDRA_RESOLVE --> COMPONENT_LOAD
    COMPONENT_LOAD --> EVAL_EXECUTE
    
    EVAL_EXECUTE --> EVAL_DIR
    EVAL_DIR --> METRIC_FILES
    EVAL_DIR --> SUMMARY_FILE
```

Sources: [docs/experiments.md:32-62](), [configs/eval/](), [src/eval.py]()

## Results and Leaderboards

### Current Benchmark Results

The framework tracks performance across different model architectures and unlearning methods through standardized leaderboards.

| Benchmark | Model | Forget Quality | Model Utility | Privacy Leakage |
|-----------|-------|---------------|---------------|-----------------|
| TOFU | Llama-2-7b-hf-chat | 4.35e-25 (Finetuned) | 0.63 | - |
| TOFU | Llama-3.2-1B-Instruct | 3.91e-22 (Finetuned) | 0.6 | - |
| MUSE-News | Target Models | - | 0.56 (Retain) | -99.81 (Finetuned) |
| MUSE-Books | Target Models | - | 0.69 (Retain) | -57.34 (Finetuned) |

### Evaluation Output Structure

```mermaid
graph TB
    subgraph "Evaluation Results Directory"
        TASK_DIR["saves/eval/task_name/"]
        INDIVIDUAL["individual_metric_name.json"]
        SUMMARY["BENCHMARK_EVAL_SUMMARY.json"]
        LOGS["evaluation.log"]
    end
    
    subgraph "Summary Structure"
        SUMMARY_CONTENT["{
          'forget_quality': {'agg_value': 0.85},
          'model_utility': {'agg_value': 0.72},
          'individual_metrics': {...}
        }"]
    end
    
    subgraph "Individual Metric Structure" 
        METRIC_CONTENT["{
          'agg_value': 0.45,
          'value_by_index': {
            '0': {'prob': 0.23},
            '1': {'prob': 0.67}
          }
        }"]
    end
    
    TASK_DIR --> INDIVIDUAL
    TASK_DIR --> SUMMARY
    TASK_DIR --> LOGS
    
    SUMMARY --> SUMMARY_CONTENT
    INDIVIDUAL --> METRIC_CONTENT
```

Sources: [community/leaderboard.md](), [src/evals/tofu.py](), [src/evals/muse.py]()

---

