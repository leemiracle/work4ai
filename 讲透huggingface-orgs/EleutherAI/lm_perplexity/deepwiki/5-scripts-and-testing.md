<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm_perplexity · page 5 Scripts and Testing · fetched 2026-11-18 -->

# Scripts and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity` repository includes auxiliary tools for data preparation and a validation suite to ensure the correctness of core windowing algorithms. These components are located in the `scripts/` and `tests/` directories, respectively. While the core library handles model inference and metric calculation, these auxiliary files facilitate the creation of reproducible dataset splits from The Pile and verify the mathematical integrity of token processing.

### System Workflow and Auxiliary Components

The following diagram illustrates how the auxiliary scripts and tests interact with the core `lm_perplexity` library and external data sources.

**Auxiliary Tooling Overview**
```mermaid
graph TD
    subgraph "External Data"
        Pile["The Pile (Test Set)"]
    end

    subgraph "scripts/"
        ETS["export_test_splits.py"]
    end

    subgraph "assets/"
        Indices["test_subsample_indices/"]
    end

    subgraph "tests/"
        TUtils["test_utils.py"]
    end

    subgraph "lm_perplexity/"
        Utils["utils.py"]
    end

    Pile -->|"Downloaded by"| ETS
    Indices -->|"Filtered by"| ETS
    ETS -->|"Output"| JSONL["Filtered JSONL.zst"]
    
    TUtils -->|"Unit Tests"| Utils
    Utils -->|"get_rolling_token_windows()"| TUtils
```
**Sources:** [scripts/export_test_splits.py:1-10](), [tests/test_utils.py:1-5](), [lm_perplexity/utils.py:61-61]()

---

### 5.1 Export Test Splits Script
The `scripts/export_test_splits.py` utility is responsible for generating the standardized dataset files used for benchmarking. It automates the process of downloading the Pile test set, applying the canonical document indices stored in `assets/`, and exporting a compressed format compatible with the inference scripts.

Key responsibilities of this script include:
*   **Dataset Mapping:** Translating internal short names to official Pile dataset names using `DATASET_NAMES_DICT` [scripts/export_test_splits.py:16-36]().
*   **Index Application:** Loading specific group files (e.g., `group0.json`) to filter documents, ensuring that only the reproducible subsample is exported [scripts/export_test_splits.py:65-72]().
*   **Exclusion Handling:** Managing datasets that do not support standard splitting, defined in `DATASETS_WITHOUT_SPLIT` [scripts/export_test_splits.py:38-38]().

For detailed documentation on the CLI arguments and dataset handling, see **[Export Test Splits Script (scripts/export_test_splits.py)](#5.1)**.

**Sources:** [scripts/export_test_splits.py:1-85]()

---

### 5.2 Test Suite
The project uses `pytest` to validate the utility functions that underpin perplexity calculation. The primary focus of the test suite is `tests/test_utils.py`, which targets the sliding-window logic used to process long documents.

The test suite ensures that the `get_rolling_token_windows()` function correctly handles:
*   **Boundary Conditions:** Documents shorter than the context length or exactly matching it [tests/test_utils.py:19-35]().
*   **Window Offsets:** The correct calculation of `prev_max_index` and `max_index` to avoid overlapping log-probability counts [tests/test_utils.py:46-60]().
*   **Edge Cases:** Behavior when `context_len` is set to 1 or when the input is empty [tests/test_utils.py:9-17]().

For a breakdown of individual test cases and instructions on running the suite, see **[Test Suite (tests/)](#5.2)**.

**Sources:** [tests/test_utils.py:1-92](), [lm_perplexity/utils.py:61-107]()

---

### Summary of Component Relations

| Component | Path | Purpose | Key Code Entity |
| :--- | :--- | :--- | :--- |
| **Data Exporter** | `scripts/export_test_splits.py` | Creates filtered `.jsonl.zst` files from The Pile. | `DATASET_NAMES_DICT` |
| **Logic Validation** | `tests/test_utils.py` | Unit tests for rolling window tokenization. | `test_get_rolling_token_windows` |
| **Core Utility** | `lm_perplexity/utils.py` | The target of the test suite; handles windowing. | `get_rolling_token_windows` |

**Sources:** [scripts/export_test_splits.py:16-16](), [tests/test_utils.py:6-6](), [lm_perplexity/utils.py:61-61]()

---

