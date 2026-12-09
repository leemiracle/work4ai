<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 10 Arena Mode · fetched 2026-11-28 -->

# Arena Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/evaluator/state.py](evalscope/api/evaluator/state.py)
- [evalscope/benchmarks/alpaca_eval/__init__.py](evalscope/benchmarks/alpaca_eval/__init__.py)
- [evalscope/benchmarks/arena_hard/__init__.py](evalscope/benchmarks/arena_hard/__init__.py)
- [evalscope/benchmarks/arena_hard/utils.py](evalscope/benchmarks/arena_hard/utils.py)
- [evalscope/benchmarks/data_collection/data_collection_adapter.py](evalscope/benchmarks/data_collection/data_collection_adapter.py)
- [evalscope/benchmarks/frames/frames_adapter.py](evalscope/benchmarks/frames/frames_adapter.py)
- [evalscope/benchmarks/general_arena/general_arena_adapter.py](evalscope/benchmarks/general_arena/general_arena_adapter.py)
- [evalscope/benchmarks/general_arena/utils.py](evalscope/benchmarks/general_arena/utils.py)
- [evalscope/benchmarks/healthbench/__init__.py](evalscope/benchmarks/healthbench/__init__.py)
- [evalscope/benchmarks/healthbench/healthbench_adapter.py](evalscope/benchmarks/healthbench/healthbench_adapter.py)
- [evalscope/benchmarks/healthbench/utils.py](evalscope/benchmarks/healthbench/utils.py)
- [evalscope/benchmarks/longmemeval/longmemeval_adapter.py](evalscope/benchmarks/longmemeval/longmemeval_adapter.py)
- [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py](evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py)
- [evalscope/benchmarks/ocr_bench/ocr_bench_v2/ocr_bench_v2_adapter.py](evalscope/benchmarks/ocr_bench/ocr_bench_v2/ocr_bench_v2_adapter.py)
- [evalscope/benchmarks/wide_search/wide_search_adapter.py](evalscope/benchmarks/wide_search/wide_search_adapter.py)
- [tests/benchmark/test_wide_search.py](tests/benchmark/test_wide_search.py)

</details>



Arena mode provides pairwise comparative evaluation of multiple models through head-to-head competitions scored by judge models. Instead of evaluating models in isolation, arena mode runs candidate models against each other on the same evaluation tasks, uses LLM judges to determine winners, and calculates Elo ratings with statistical confidence intervals. This approach produces intuitive relative performance metrics and model rankings.

EvalScope implements arena evaluation through specialized benchmark adapters: `ArenaHardAdapter` for the ArenaHard benchmark dataset and `GeneralArenaAdapter` for custom datasets. Both use Maximum Likelihood Estimation (MLE) to compute Elo ratings from battle outcomes.

Sources: [evalscope/benchmarks/arena_hard/utils.py:1-187](), [evalscope/benchmarks/general_arena/utils.py:1-224]()

## Arena Battle Structure

Arena evaluation implements pairwise model comparison using a two-game battle structure with position swapping to eliminate position bias. Each model pair competes twice on the same question, with positions (Model A vs Model B) swapped between games.

### Battle Execution Flow

The following diagram maps the logical flow of a battle to the specific code entities responsible for processing judgments and extracting results.

**Battle Execution and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Question["User Prompt / Question"]
        ResponseA["Assistant A Answer"]
        ResponseB["Assistant B Answer"]
    end

    subgraph "Code Entity Space: Arena Evaluation Logic"
        Adapter["ArenaHardAdapter / GeneralArenaAdapter"]
        
        subgraph "Judgment Process"
            JudgeTemplate["PROMPT_TEMPLATE / USER_PROMPT_TEMPLATE"]
            LLM_Judge["LLMJudge.judge()"]
        end

        subgraph "Result Extraction"
            PostProcess["post_process_arenahard() / post_process_result()"]
            ScoreCalc["get_judge_score()"]
            BattleRow["get_battles_from_row()"]
        end
    end

    Question --> JudgeTemplate
    ResponseA --> JudgeTemplate
    ResponseB --> JudgeTemplate
    
    JudgeTemplate --> LLM_Judge
    
    LLM_Judge --> PostProcess
    PostProcess --> ScoreCalc
    ScoreCalc --> BattleRow
    BattleRow --> "Battle Record {model_a, model_b, winner}"
```

The two-game structure ensures fairness by removing position bias. The judge model sees Model A first in game 1 and Model B first in game 2. In arena logic, two prompts are typically generated with reversed model answers to facilitate this.

Sources: [evalscope/benchmarks/arena_hard/utils.py:56-107](), [evalscope/benchmarks/general_arena/utils.py:88-141](), [evalscope/benchmarks/arena_hard/utils.py:13-18]()

### Judge Scoring System

Arena evaluation uses a five-level judgment system that captures both outcome and confidence. This is implemented in the `get_judge_score` function:

| Judgment | Meaning | Winner | Weight Multiplier |
|----------|---------|---------|-------------------|
| `[[A>>B]]` | Assistant A is significantly better | model_a | 3x |
| `[[A>B]]` | Assistant A is slightly better | model_a | 1x |
| `[[A=B]]` | Tie, relatively the same | tie | 1x |
| `[[B>A]]` | Assistant B is slightly better | model_b | 1x |
| `[[B>>A]]` | Assistant B is significantly better | model_b | 3x |

High-confidence judgments (`>>`) are weighted three times more heavily in Elo calculations to reflect the judge's certainty. The judgment is extracted using regex in `post_process_arenahard()` or `post_process_result()`.

Sources: [evalscope/benchmarks/arena_hard/utils.py:13-18](), [evalscope/benchmarks/arena_hard/utils.py:21-53](), [evalscope/benchmarks/general_arena/utils.py:45-50](), [evalscope/benchmarks/general_arena/utils.py:53-85]()

### Battle Records

The `get_battles_from_row()` function processes each question's two games into battle records. Position swapping means that in game 2, the judgment is interpreted in reverse to maintain consistency for the model identifiers. If a judgment is `A>>B` in the second game (where positions were swapped), it is recorded as a win for `model_b`.

Sources: [evalscope/benchmarks/arena_hard/utils.py:56-107](), [evalscope/benchmarks/general_arena/utils.py:88-141]()

## Elo Rating Calculation

Arena mode uses Maximum Likelihood Estimation (MLE) with logistic regression to compute Elo ratings from battle outcomes. This is implemented in `compute_mle_elo()`.

### Elo Computation Algorithm

The system transforms battle records into a mathematical optimization problem using `sklearn.linear_model.LogisticRegression`.

**MLE Elo Calculation Pipeline**

```mermaid
graph TB
    subgraph "Data Preparation"
        Battles["Battle DataFrame"]
        Models["Unique Models Series"]
    end

    subgraph "Feature Engineering: compute_mle_elo()"
        MatrixX["Matrix X (n_battles, p_models)"]
        TargetY["Vector Y (1.0 for model_a win)"]
        LogBase["X[i, model_a] = +log(BASE)<br/>X[i, model_b] = -log(BASE)"]
    end

    subgraph "Optimization: LogisticRegression"
        LR["LogisticRegression(fit_intercept=False)"]
        Fit["lr.fit(X, Y)"]
        Coef["lr.coef_"]
    end

    subgraph "Rating Normalization"
        RawElo["Elo = SCALE * coef + INIT_RATING"]
        Anchor["Anchor to baseline_model (e.g. gpt4-0314)"]
    end

    Battles --> Models
    Battles --> MatrixX
    MatrixX --> LogBase
    LogBase --> Fit
    TargetY --> Fit
    Fit --> Coef
    Coef --> RawElo
    RawElo --> Anchor
```

Sources: [evalscope/benchmarks/arena_hard/utils.py:110-153](), [evalscope/benchmarks/general_arena/utils.py:144-187]()

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `SCALE` | 400 | Elo scaling factor (standard chess Elo). |
| `BASE` | 10 | Base for logarithm in feature encoding. |
| `INIT_RATING` | 1000 | Initial rating before anchoring. |
| `baseline_model` | `'gpt4-0314'` | Anchor model for rating normalization. |

Sources: [evalscope/benchmarks/arena_hard/utils.py:110](), [evalscope/benchmarks/general_arena/utils.py:144]()

## Bootstrap Analysis

To quantify uncertainty in Elo ratings, arena mode uses bootstrap resampling. The `get_bootstrap_result()` function repeatedly samples battles with replacement and recomputes Elo ratings to determine the stability of the rankings.

### Bootstrap Procedure

1. **Sampling**: Sample battles with replacement using `battles.sample(frac=1.0, replace=True)`.
2. **Iteration**: Repeat the Elo calculation for `num_round` iterations.
3. **Aggregation**: Collect all Elo scores into a `pandas.DataFrame`.
4. **Statistics**: The system returns a DataFrame sorted by the median Elo score across all bootstrap rounds.

Sources: [evalscope/benchmarks/arena_hard/utils.py:156-163](), [evalscope/benchmarks/general_arena/utils.py:190-200]()

### Win Rate Prediction

Once Elo ratings are established, the system can predict win rates between any pair of models using the Elo formula:

```python
# Predicted Win Rate of A over B
ea = 1 / (1 + BASE**((elo_ratings[b] - elo_ratings[a]) / SCALE))
```

The `predict_win_rate()` function generates a full win-rate matrix for all participating models.

Sources: [evalscope/benchmarks/arena_hard/utils.py:166-180](), [evalscope/benchmarks/general_arena/utils.py:203-217]()

## Implementation Notes

- **Data Processing**: The `process_review_item` function in `general_arena/utils.py` handles the conversion of `ReviewResult` objects into a format suitable for arena analysis, extracting predictions, targets, and scores [evalscope/benchmarks/general_arena/utils.py:15-42]().
- **Robustness**: The MLE calculation includes a fallback if only one class (all wins or all losses) is present in the data, preventing the logistic regression from failing [evalscope/benchmarks/arena_hard/utils.py:133-140]().
- **Anchoring**: Ratings are shifted so that a baseline model (defaulting to `gpt4-0314`) has a fixed rating of 1000, making scores comparable across different evaluation runs [evalscope/benchmarks/arena_hard/utils.py:151-152](), [evalscope/benchmarks/general_arena/utils.py:185-186]().

Sources: [evalscope/benchmarks/arena_hard/utils.py:133-153](), [evalscope/benchmarks/general_arena/utils.py:15-42](), [evalscope/benchmarks/general_arena/utils.py:185-187]()

---

