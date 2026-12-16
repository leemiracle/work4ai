<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 5 Evaluation System · fetched 2026-11-19 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/llm_judge/README.md](fastchat/llm_judge/README.md)
- [fastchat/llm_judge/common.py](fastchat/llm_judge/common.py)
- [fastchat/llm_judge/gen_api_answer.py](fastchat/llm_judge/gen_api_answer.py)
- [fastchat/llm_judge/gen_model_answer.py](fastchat/llm_judge/gen_model_answer.py)
- [fastchat/llm_judge/qa_browser.py](fastchat/llm_judge/qa_browser.py)
- [fastchat/serve/monitor/classify/README.md](fastchat/serve/monitor/classify/README.md)
- [fastchat/serve/monitor/classify/category.py](fastchat/serve/monitor/classify/category.py)
- [fastchat/serve/monitor/classify/config.yaml](fastchat/serve/monitor/classify/config.yaml)
- [fastchat/serve/monitor/classify/display_score.py](fastchat/serve/monitor/classify/display_score.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)

</details>



The FastChat Evaluation System provides robust mechanisms for assessing and comparing the quality of Large Language Models (LLMs). It combines automated LLM-as-judge evaluation, human crowdsourced assessment, and prompt classification to create comprehensive model benchmarks. This system is the engine behind the [Chatbot Arena Leaderboard](https://lmarena.ai).

For information about training models, see [Training System](#6), and for deploying and serving models, see [Serving System](#3).

## System Architecture Overview

The evaluation system consists of three primary pillars: human-centric crowdsourcing, automated benchmarking, and data classification for granular analysis.

```mermaid
flowchart TD
    subgraph "FastChat Evaluation System"
        direction TB
        subgraph "Human-in-the-loop"
            A["Chatbot Arena"] --> B["Battle Data Cleaning"]
            B --> C["Elo/Bradley-Terry Rating"]
            C --> D["Leaderboard System"]
        end
        
        subgraph "Automated Judge"
            E["MT-bench Questions"] --> F["gen_model_answer.py"]
            F --> G["gen_judgment.py (LLM Judge)"]
            G --> H["show_result.py"]
        end
        
        subgraph "Data Analysis"
            I["Prompt Classification"] --> J["Category Taxonomy"]
            J --> K["Leaderboard Filtering"]
        end
    end
    
    D -.-> K
    H -.-> D
```

Sources:
- [fastchat/llm_judge/README.md:1-14]()
- [fastchat/serve/monitor/monitor.py:82-100]()
- [fastchat/serve/monitor/classify/category.py:15-44]()

## Leaderboard System

The Leaderboard System processes human voting data from the Chatbot Arena to produce statistically significant model rankings. It uses the `report_elo_analysis_results` function to calculate relative model strengths based on pairwise battles [fastchat/serve/monitor/monitor.py:93-93]().

### Key Features
*   **Elo & Bradley-Terry Ratings**: Employs statistical models to convert win/loss data into numerical scores [fastchat/serve/monitor/elo_analysis.py:321-464]().
*   **Bootstrapping**: Calculates 95% confidence intervals to ensure ranking stability [fastchat/serve/monitor/monitor.py:57-67]().
*   **Live Updates**: A background `update_worker` periodically recomputes rankings from raw logs [fastchat/serve/monitor/monitor.py:125-136]().
*   **Style Control**: Adjusts for model verbosity and formatting biases to ensure fair comparison.

For details, see [Leaderboard System](#5.1).

Sources:
- [fastchat/serve/monitor/monitor.py:57-136]()
- [fastchat/serve/monitor/elo_analysis.py:321-464]()

## MT-bench & LLM Judge

MT-bench (Multi-Turn Benchmark) consists of 80 challenging multi-turn questions across domains like coding, math, and roleplay [fastchat/llm_judge/README.md:4-6](). The LLM Judge framework automates the grading of these questions by using strong models (e.g., GPT-4) as evaluators [fastchat/llm_judge/common.py:59-71]().

### Core Pipeline
1.  **`gen_model_answer.py`**: Generates responses from the target model [fastchat/llm_judge/gen_model_answer.py:74-191]().
2.  **`gen_judgment.py`**: Prompts a judge model to score responses (single-answer grading) or compare pairs (pairwise grading) [fastchat/llm_judge/common.py:135-189]().
3.  **`qa_browser.py`**: Provides a Gradio-based interface to visually inspect model answers and judge justifications [fastchat/llm_judge/qa_browser.py:196-240]().

For details, see [MT-bench & LLM Judge](#5.2).

Sources:
- [fastchat/llm_judge/README.md:38-120]()
- [fastchat/llm_judge/common.py:59-232]()
- [fastchat/llm_judge/gen_model_answer.py:74-191]()
- [fastchat/llm_judge/qa_browser.py:1-240]()

## Prompt Classification

The Prompt Classification system categorizes user queries to allow the leaderboard to be filtered by specific capabilities, such as "Coding" or "Hard Prompts" [fastchat/serve/monitor/classify/category.py:15-44]().

### Components
*   **Category Taxonomy**: Defined in `category.py`, including classes like `CategoryHardPrompt`, `CategoryMath`, and `CategoryIF` (Instruction Following) [fastchat/serve/monitor/classify/category.py:50-123]().
*   **Labeling Pipeline**: `label.py` uses the `config.yaml` settings to batch-process conversations and assign tags using LLM-based classifiers [fastchat/serve/monitor/classify/config.yaml:1-29]().
*   **Vision Support**: Specialized classifiers for multimodal inputs defined via `vision_config.yaml`.

For details, see [Prompt Classification](#5.3).

Sources:
- [fastchat/serve/monitor/classify/category.py:15-123]()
- [fastchat/serve/monitor/classify/config.yaml:1-29]()
- [fastchat/serve/monitor/classify/display_score.py:7-12]()

## Data Entity Mapping

This diagram bridges the conceptual evaluation tasks with the specific code entities and data structures used in the implementation.

```mermaid
classDiagram
    class MTBench {
        +gen_model_answer()
        +gen_judgment()
        +show_result()
    }
    class LLMJudge {
        +Judge dataclass
        +MatchSingle dataclass
        +MatchPair dataclass
        +run_judge_single()
    }
    class Leaderboard {
        +report_elo_analysis_results()
        +clean_battle_data()
        +recompute_final_ranking()
    }
    class Classifier {
        +CategoryFactory
        +CategoryHardPrompt
        +CategoryIF
        +CategoryMath
    }

    MTBench --|> LLMJudge : uses
    Leaderboard --|> MTBench : incorporates scores
    Classifier --|> Leaderboard : filters data
    
    style MTBench stroke-width:2px
    style LLMJudge stroke-width:2px
    style Leaderboard stroke-width:2px
    style Classifier stroke-width:2px
```

Sources:
- [fastchat/llm_judge/common.py:59-86]()
- [fastchat/serve/monitor/monitor.py:57-93]()
- [fastchat/serve/monitor/classify/category.py:15-44]()

## Usage Summary

| Task | Command / Module |
| :--- | :--- |
| **Run MT-bench** | `python gen_model_answer.py` & `python gen_judgment.py` |
| **Inspect Answers** | `python qa_browser.py` |
| **Update Leaderboard** | `python -m fastchat.serve.monitor.monitor` |
| **Classify Prompts** | `python label.py --config config.yaml` |

Sources:
- [fastchat/llm_judge/README.md:40-89]()
- [fastchat/serve/monitor/classify/README.md:25-30]()

---

