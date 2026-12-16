<!-- source: DeepWiki mcp.deepwiki.com · repo brent-stone/CAN_Reverse_Engineering · page 3 Multi-File Pipeline (Pipeline_multi-file/) · fetched 2026-11-16 -->

# Multi-File Pipeline (Pipeline_multi-file/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline_multi-file/Main.py](Pipeline_multi-file/Main.py)
- [Pipeline_multi-file/Sample.py](Pipeline_multi-file/Sample.py)

</details>



The multi-file pipeline (`Pipeline_multi-file/`) extends the single-file architecture to support automated, batch-oriented processing across multiple vehicle makes, models, years, and recording sessions. Instead of manually configuring a single log file, the pipeline uses automated directory discovery via `FileBoi` and sample-level lifecycle management via `Sample` to systematically ingest, pre-process, lexically analyze, semantically cluster, and validate CAN bus logs at scale.

For details on the child components of this pipeline, refer to the following child pages:
- [Sample Orchestration and FileBoi Discovery](#3.1)
- [Multi-File Pre-Processing and J1979 Decoding](#3.2)
- [Analysis Modules (Lexical, Semantic, Plotting)](#3.3)
- [Validation and Threshold Search](#3.4)

---

## High-Level Pipeline Architecture

The execution flow of the multi-file pipeline coordinates file discovery, vehicle directory structuring, pre-processing, lexical tokenization, semantic correlation, and signal clustering.

```mermaid
graph TD
    sub5["Pipeline_multi-file/Main.py"]
    sub_boi["FileBoi.go_fetch"] --> sub_sample["Sample.__init__"]
    sub_sample --> sub_prep["Sample.pre_process"]
    sub_prep --> sub_proc["PreProcessor"]
    sub_prep --> sub_pid["PreProcessor.import_pid_dict"]
    sub_sample --> sub_tok["Sample.tokenize_dictionary"]
    sub_tok --> sub_sig["Sample.generate_signals"]
    sub_sig --> sub_corr["Sample.generate_correlation_matrix"]
    sub_corr --> sub_clust["Sample.cluster_signals"]
```
Sources: `[Pipeline_multi-file/Main.py:1-38]()`, `[Pipeline_multi-file/Sample.py:75-129]()`

---

## 3.1. Sample Orchestration and FileBoi Discovery

The multi-file pipeline automates sample loading by scanning directory structures arranged by vehicle make, model, and year. The `FileBoi` class handles file discovery, returning structured collections of samples `[Pipeline_multi-file/Main.py:9-10]()`. Each sample is wrapped in a `Sample` instance `[Pipeline_multi-file/Sample.py:75-97]()`, which manages its own output directory hierarchy (`output/make_model_year/sample_index/`) `[Pipeline_multi-file/Sample.py:82-83, 98-108]()` and orchestrates execution hooks for pre-processing, analysis, and validation.

For details, see [Sample Orchestration and FileBoi Discovery](#3.1).

Sources: `[Pipeline_multi-file/Sample.py:75-114]`, `[Pipeline_multi-file/Main.py:9-12]()`

---

## 3.2. Multi-File Pre-Processing and J1979 Decoding

Pre-processing in the multi-file context involves ingesting raw log data or converted tab-delimited files, parsing arbitration IDs, evaluating transmission frequencies, and integrating OBD-II PID dictionaries (`OBD2_pids.csv`) `[Pipeline_multi-file/Sample.py:115-125]()`. The `PreProcessor` class decodes J1979 parameter IDs using standardized class formulas to map CAN signals to known diagnostic standards.

For details, see [Multi-File Pre-Processing and J1979 Decoding](#3.2).

Sources: `[Pipeline_multi-file/Sample.py:115-129]()`

---

## 3.3. Analysis Modules (Lexical, Semantic, Plotting)

Once pre-processing completes, the pipeline executes multi-file variants of lexical tokenization (`tokenize_dictionary`, `generate_signals`) `[Pipeline_multi-file/Main.py:26-27]()`, semantic analysis (correlation matrices and agglomerative clustering) `[Pipeline_multi-file/Main.py:32-35]()`, and plotting routines. Execution times and profiling metrics are tracked throughout via `PipelineTimer` `[Pipeline_multi-file/Sample.py:8, 72]()`.

For details, see [Analysis Modules (Lexical, Semantic, Plotting)](#3.3).

Sources: `[Pipeline_multi-file/Main.py:24-38]`, `[Pipeline_multi-file/Sample.py:3-8]()`

---

## 3.4. Validation and Threshold Search

To ensure robustness across diverse vehicle datasets, the multi-file pipeline incorporates validation mechanisms via the `Validator` class `[Pipeline_multi-file/Sample.py:96]`. This includes k-fold cross-validation routines designed to search for optimal tokenization inversion thresholds and evaluate consistency metrics using entropy optimization techniques like `maximize_sum_shannon`.

For details, see [Validation and Threshold Search](#3.4).

Sources: `[Pipeline_multi-file/Sample.py:95-96]()`

---

