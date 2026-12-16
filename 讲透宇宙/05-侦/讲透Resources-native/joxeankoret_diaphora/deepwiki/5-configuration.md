<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 5 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_config.py](diaphora_config.py)

</details>



Diaphora offers a comprehensive configuration system that controls all aspects of the binary diffing tool's behavior. This page documents the configuration options available in Diaphora and explains how to customize them for different binary diffing scenarios.

For information about the overall architecture of Diaphora, see [Architecture Overview](#1.2). For details on the heuristics system that many configuration options affect, see [Heuristics System](#3).

## Configuration System Overview

Diaphora's configuration is centralized in a single Python module, `diaphora_config.py`. This file contains numerous parameters organized into logical categories that control different aspects of the tool's behavior.

Title: Configuration Logic Flow
```mermaid
graph TD
    subgraph "diaphora_config.py"
        [Visual_UI_Settings] --> [UIComponents]
        [Export_Diffing_Options] --> [CoreDiffing]
        [Export_Diffing_Options] --> [IDAIntegration]
        [SQL_SQLite_Options] --> [DatabaseSystem]
        [Heuristics_Config] --> [HeuristicsSystem]
        [ML_Config] --> [MLSystem]
    end
    
    subgraph "Code Entities"
        [UIComponents]:::code
        [CoreDiffing]:::code
        [IDAIntegration]:::code
        [HeuristicsSystem]:::code
        [MLSystem]:::code
        [DatabaseSystem]:::code
    end

    classDef code font-family:monospace,fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [diaphora_config.py:1-223]()

As noted in the file comments, the configuration file is a regular Python script, allowing users to add custom code if needed:

```python
# Behold, Diaphora 3.X configuration options ahead!
# This configuration file is a normal python script...
```

Sources: [diaphora_config.py:1-6]()

## Configuration Categories

For a deep dive into every available setting, see **[Configuration Options](#5.1)**.

### Visual/UI Configuration
These settings control the visual appearance of Diaphora's user interface in IDA Pro, such as `CALLGRAPH_COLOR_TARGET` or `DIFF_COLOR_ADDED`.
Sources: [diaphora_config.py:16-42]()

### Export and Diffing Options
These settings control what gets exported from binary files and how the diffing process works. This includes flags like `EXPORTING_USE_DECOMPILER` and `DIFFING_ENABLE_SLOW_HEURISTICS`.
Sources: [diaphora_config.py:44-77](), [diaphora_config.py:84-84]()

### SQL and SQLite Options
These settings configure database behavior for Diaphora's SQLite databases, including `SQLITE_JOURNAL_MODE` (defaulting to "WAL") and `SQL_MAX_PROCESSED_ROWS`.
Sources: [diaphora_config.py:87-98]()

### Heuristics Configuration
These settings fine-tune the heuristic matching algorithms, such as `MATCHES_BONUS_RATIO` and `DEFAULT_PARTIAL_RATIO`.
Sources: [diaphora_config.py:101-183]()

## Machine Learning Integration

Diaphora can use machine learning to improve function matching accuracy by using a trained `DecisionTreeClassifier`. This functionality is primarily handled by the `ml/basic_engine.py` module.

Title: ML Feature Extraction and Prediction
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        [Config_Enable_ML] --> [Load_Model]
        [Load_Model] --> [Predict_Match]
        [Predict_Match] --> [Boost_Ratio]
    end
    
    subgraph "Code Entity Space"
        [ML_USE_TRAINED_MODEL]:::code --> [diaphora-amalgamation-model.pkl]:::code
        [diaphora-amalgamation-model.pkl]:::code --> [get_model_comparison_data]:::code
        [get_model_comparison_data]:::code --> [ML_TRAINED_MODEL_MATCH_SCORE]:::code
    end

    [Config_Enable_ML] --- [ML_USE_TRAINED_MODEL]
    [Load_Model] --- [diaphora-amalgamation-model.pkl]
    [Predict_Match] --- [get_model_comparison_data]
    [Boost_Ratio] --- [ML_TRAINED_MODEL_MATCH_SCORE]

    classDef code font-family:monospace,fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [diaphora_config.py:204-213](), [ml/basic_engine.py:151-157]()

For details on how the ML engine extracts features and how the `DecisionTreeClassifier` is applied, see **[Machine Learning Integration](#5.2)**.

## Adaptive Performance Thresholds

Diaphora automatically adjusts its behavior based on the size of the binary being analyzed to maintain performance.

| Threshold Variable | Value | Impact |
|--------------------|-------|--------|
| `MIN_FUNCTIONS_TO_DISABLE_SLOW` | 4001 | Automatically disables slow SQL queries |
| `MIN_FUNCTIONS_TO_CONSIDER_MEDIUM` | 8001 | Disables resource-intensive exports like microcode |
| `MIN_FUNCTIONS_TO_CONSIDER_HUGE` | 100000 | Recommends exporting function summaries only |

Sources: [diaphora_config.py:69-77]()

## How to Modify Configuration

1. **Locate**: Find `diaphora_config.py` in the root directory.
2. **Edit**: Modify variables directly. Since it is a Python script, you can use logic (e.g., `if os.environ.get(...)`).
3. **Apply**: Changes take effect upon the next execution of the exporter or the diffing engine.

For advanced customization via code, see the [Hooks System](#6.1).

---

