<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/pg19 · page 1 Overview · fetched 2026-11-24 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [metadata.csv](metadata.csv)

</details>



The PG-19 repository provides a standardized benchmark for evaluating long-range language models on historical text [README.md:1-5]. The repository hosts dataset metadata, structural statistics, and instructions for accessing a large corpus of books extracted from Project Gutenberg that were published prior to 1919 [README.md:1-5]. 

The repository consists primarily of documentation, configuration metadata, and reference citations [README.md:1-16]. The primary components tracked directly in the codebase include the project documentation (`README.md`), book catalog records (`metadata.csv`), licensing details, and contribution guidelines.

```mermaid
graph TD
    Root["pg19_RepositoryRoot"] --> Readme["README.md"]
    Root --> Meta["metadata.csv"]
    Readme --> GCS["GCSBucket_deepmind-gutenberg"]
    Meta --> Record["BookRecord_book_id_title_date_url"]
```
Sources: `README.md:1-16`, `metadata.csv:1-3`

---

## 1.1 Getting the Dataset

The primary book texts for the PG-19 benchmark are hosted externally in a Google Cloud Storage (GCS) bucket rather than directly inside the git repository due to their scale [README.md:7]. The dataset is partitioned into three distinct operational splits: `train`, `validation`, and `test` [README.md:13]. Book metadata—such as identifiers, short titles, and publication dates—is stored locally in `metadata.csv` [README.md:13-15]. 

For details on downloading the raw text from the `deepmind-gutenberg` bucket, understanding the directory layout for train/validation/test splits, and parsing `metadata.csv` to pair files with their corresponding publication metadata, see [Getting the Dataset](#1.1).

```mermaid
graph TD
    NL_ProjectGutenbergText["NaturalLanguage_Pre1919Books"] --> Code_GCS["GCSBucket_deepmind-gutenberg"]
    Code_GCS --> Code_TrainSplit["train_Partition_28602Books"]
    Code_GCS --> Code_ValSplit["validation_Partition_50Books"]
    Code_GCS --> Code_TestSplit["test_Partition_100Books"]
    NL_BookMetadataRecords["NaturalLanguage_BookTitlesAndDates"] --> Code_CSV["metadata.csv"]
    Code_CSV --> Code_Columns["Columns_book_id_short_book_title_publication_date_url"]
```
Sources: `README.md:7-16`, `metadata.csv:1-79`

---

## 1.2 Motivation and Related Benchmarks

PG-19 was designed to address the need for long-range language modeling benchmarks where models must reason across document contexts significantly longer than those found in traditional corpora like WikiText or the Billion Word benchmark [README.md:9-12]. It supports downstream natural language processing tasks requiring extended discourse awareness, such as LAMBADA and NarrativeQA [README.md:30-32]. However, users must account for historical linguistic styles and potential biases inherent in texts written before 1919 [README.md:33-36].

For details on the motivation behind the benchmark, quantitative comparisons to other corpora, downstream evaluation applications, and caveats regarding historical data biases, see [Motivation and Related Benchmarks](#1.2).

```mermaid
graph TD
    NL_LongRangeReasoning["NaturalLanguage_LongRangeContext"] --> Code_Benchmark["PG19_Benchmark_Architecture"]
    Code_Benchmark --> Code_BillionWord["Comparison_BillionWord_Benchmark"]
    Code_Benchmark --> Code_WikiText["Comparison_WikiText_Benchmark"]
    Code_Benchmark --> Code_Downstream["DownstreamTasks_LAMBADA_NarrativeQA"]
    Code_Benchmark --> Code_Bias["Historical_Bias_Warning"]
```
Sources: `README.md:9-36`

---

