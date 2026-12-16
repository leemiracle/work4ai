<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm_perplexity · page 4 Dataset Assets and Subsample Indices (assets/) · fetched 2026-11-18 -->

# Dataset Assets and Subsample Indices (assets/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_subsample_indices/arxiv/group0.json](assets/test_subsample_indices/arxiv/group0.json)
- [assets/test_subsample_indices/arxiv/group1.json](assets/test_subsample_indices/arxiv/group1.json)
- [assets/test_subsample_indices/arxiv/group2.json](assets/test_subsample_indices/arxiv/group2.json)
- [assets/test_subsample_indices/arxiv/group3.json](assets/test_subsample_indices/arxiv/group3.json)
- [assets/test_subsample_indices/arxiv/group4.json](assets/test_subsample_indices/arxiv/group4.json)
- [assets/test_subsample_indices/arxiv/group5.json](assets/test_subsample_indices/arxiv/group5.json)

</details>



The `assets/` directory serves as the central repository for metadata required to ensure reproducible and standardized benchmarking across the Pile dataset. Its primary function is to store pre-computed document indices that define specific subsamples of the Pile's test sets, allowing for consistent evaluation across different model architectures and runs.

### Overview of Subsample Indices

To avoid the variance associated with runtime random sampling, the codebase utilizes static JSON files containing integer arrays. These arrays represent the specific document offsets within the original Pile test sets that should be evaluated.

The indices are organized by dataset subset (e.g., `arxiv`, `wikipedia`) and further partitioned into ten distinct groups (`group0.json` through `group9.json`). This structure enables parallelized evaluation and facilitates statistical analysis across different slices of the data.

### Reproducibility and Index Design

The index files are designed to be immutable references for benchmarking. Each file, such as [assets/test_subsample_indices/arxiv/group0.json:1-240](), contains a sorted list of integers. These integers correspond to the document indices that the inference engine should process when a specific group is requested via the `--doc_indices_path` argument in `save_lm_perplexity_data.py`.

For details on the generation logic and file schema, see **[Index File Format and Reproducibility Design](#4.1)**.

### Supported Pile Subsets

The repository provides indices for 19 specific components of the Pile. These subsets cover a diverse range of domains, from scientific papers and legal documents to code and conversational data.

| Domain | Subsets |
| :--- | :--- |
| **Academic/Technical** | `arxiv`, `pubmed-abstracts`, `pubmed-central`, `dm-mathematics`, `philpapers`* |
| **Prose/Literature** | `gutenberg`, `bibliotik`, `bookcorpus`* |
| **Web/General** | `commoncrawl`, `openwebtext2`, `wikipedia`, `hackernews` |
| **Legal/Official** | `freelaw`, `uspto`, `europarl`, `nih-exporter` |
| **Miscellaneous** | `enron`, `opensubtitles`, `youtubesubtitles`, `stackexchange`, `github`, `ubuntu-irc`* |

*\*Note: Certain datasets like `ubuntu-irc` are handled differently in the export pipeline.*

For a full enumeration of supported subsets and those excluded from standard splitting, see **[Supported Pile Subsets](#4.2)**.

### Group Partitioning Scheme

The indices for each subset are divided into ten groups (`group0`–`group9`). This partitioning allows users to:
1.  **Parallelize Workloads:** Run different groups on separate GPU instances simultaneously.
2.  **Cross-Validation:** Perform evaluations on different subsets of the test data to ensure result stability.
3.  **Filtered Export:** Use the `scripts/export_test_splits.py` utility to generate smaller, specialized `.jsonl.zst` files for specific benchmark runs.

For details on how these groups are utilized by the export scripts and the inference engine, see **[Group Partitioning Scheme (group0–group9)](#4.3)**.

### Data Flow: From Assets to Inference

The following diagrams illustrate how the static assets in `assets/test_subsample_indices/` bridge the gap between the raw dataset files and the execution of the perplexity measurement code.

#### Mapping Assets to Code Entities
"This diagram shows how the directory structure in `assets/` maps to specific configuration parameters and script logic."

```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["assets/test_subsample_indices/"]
        B["arxiv/group0.json"]
        C["wikipedia/group5.json"]
    end

    subgraph "Code Entity Space"
        D["--doc_indices_path (CLI Argument)"]
        E["compute_perplexity_data() function"]
        F["export_test_splits.py script"]
    end

    B --> D
    C --> D
    D --> E
    A --> F
```
**Sources:** [assets/test_subsample_indices/arxiv/group0.json:1-240](), [assets/test_subsample_indices/arxiv/group5.json:1-225]()

#### Logic Flow of Index Consumption
"This diagram traces how a document index from a JSON asset is used to select data during the inference stage."

```mermaid
graph LR
    subgraph "Asset Space"
        IndexFile["groupN.json [List of Ints]"]
    end

    subgraph "Execution Space (save_lm_perplexity_data.py)"
        Load["json.load(indices)"]
        Stream["lm_dataformat.Reader"]
        Match["if doc_idx in indices:"]
        Model["GPT2LM / GPT3LM .get_perplexity_data()"]
    end

    IndexFile --> Load
    Load --> Match
    Stream --> Match
    Match --> Model
```
**Sources:** [assets/test_subsample_indices/arxiv/group1.json:1-255](), [assets/test_subsample_indices/arxiv/group2.json:1-233]()

---
**Sources:**
- [assets/test_subsample_indices/arxiv/group0.json:1-240]()
- [assets/test_subsample_indices/arxiv/group1.json:1-255]()
- [assets/test_subsample_indices/arxiv/group2.json:1-233]()
- [assets/test_subsample_indices/arxiv/group3.json:1-253]()
- [assets/test_subsample_indices/arxiv/group4.json:1-248]()
- [assets/test_subsample_indices/arxiv/group5.json:1-225]()

---

