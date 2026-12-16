<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · extra page Short-Answer and VQA Datasets · fetched 2026-11-13 -->

# Short-Answer and VQA Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/countqa.py](evaluation_kit/dataset/countqa.py)
- [evaluation_kit/dataset/image_mcq.py](evaluation_kit/dataset/image_mcq.py)
- [evaluation_kit/dataset/image_shortqa.py](evaluation_kit/dataset/image_shortqa.py)
- [evaluation_kit/dataset/image_vqa.py](evaluation_kit/dataset/image_vqa.py)
- [evaluation_kit/dataset/image_yorn.py](evaluation_kit/dataset/image_yorn.py)
- [evaluation_kit/dataset/pixmo_count.py](evaluation_kit/dataset/pixmo_count.py)
- [evaluation_kit/dataset/simplevqa.py](evaluation_kit/dataset/simplevqa.py)
- [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py](evaluation_kit/dataset/utils/spatial_bench/cal_scores.py)
- [evaluation_kit/dataset/utils/spatial_bench/matching_func.py](evaluation_kit/dataset/utils/spatial_bench/matching_func.py)
- [evaluation_kit/dataset/utils/yorn.py](evaluation_kit/dataset/utils/yorn.py)
- [tests/evaluation/test_judge_precheck.py](tests/evaluation/test_judge_precheck.py)

</details>



## Purpose and Scope
This page details the implementation of short-answer, Visual Question Answering (VQA), Multiple Choice (MCQ), Yes/No (Y/N), counting, and spatial benchmarks within the OpenVLHarness evaluation kit. It covers core dataset classes, ground-truth candidate normalizers, LLM judge integration wrappers, heuristic evaluation methods, counting pipeline dataflows, and specialized spatial scoring algorithms (`cal_scores.py` and `matching_func.py`).

---

## 1. Short-Answer Datasets (`ImageShortQA` and `SimpleVQA`)

Short-answer datasets require open-ended response generation, evaluated either via rigid alternative matching or advanced LLM-as-a-judge protocols. 

The function `_gt_with_alternatives` parses items from TSV files, handling single string answers, JSON-encoded lists, and auxiliary synonym columns such as `alternative_gt_answers` (FVQA format) or `answer_eval` (Infoseek_GDM format) [evaluation_kit/dataset/image_shortqa.py:16-55]().

```python
# Conceptual extraction flow in _gt_with_alternatives
answer = item.get('answer', '')
# Parses JSON lists and merges alternative columns into a unique candidate list
```

LLM judge evaluations for short-answer formats are dispatched through specific auxiliary evaluation hooks:
- `HLE_style_auxeval`: Uses `HLE_JUDGE_PROMPT` and `parse_hle_judgement` to extract binary accuracy and reasoning logs [evaluation_kit/dataset/image_shortqa.py:58-96]().
- `Judge_RS_auxeval`: Invokes `grade_with_judge_rs` with separate system and user prompts [evaluation_kit/dataset/image_shortqa.py:99-121]().
- `Judge_VDR_auxeval`: Invokes `grade_with_judge_vdr` for VDR contains-based evaluation [evaluation_kit/dataset/image_vqa.py:123-143]().

`SimpleVQA` inherits from `ImageBaseDataset` (`TYPE = "VQA"`) and implements custom evaluation logic in `SimpleVQA.get_scores()` [evaluation_kit/dataset/simplevqa.py:99-143](). It uses an OpenAI client to grade model predictions against ground-truth answers using `COMPARE_ANSWER_PROMPT`, classifying responses into `【正确】` (Correct), `【错误】` (Incorrect), or `【未尝试】` (Not Attempted), and dumps results into `gpt_eval.json` [evaluation_kit/dataset/simplevqa.py:19-179]().

Benchmarks flagged with `REQUIRES_LLM_JUDGE = True` enforce pre-inference checks (`_check_judge`), rejecting execution if an LLM judge is omitted [tests/evaluation/test_judge_precheck.py:1-79]().

```mermaid
graph TD
    A["RawItem"] --> B["_gt_with_alternatives"]
    B --> C{"Judge Protocol"}
    C -->|HLE| D["HLE_style_auxeval"]
    C -->|Judge_RS| E["Judge_RS_auxeval"]
    C -->|Judge_VDR| F["Judge_VDR_auxeval"]
    C -->|SimpleVQA| G["SimpleVQA.get_scores"]
    D --> H["VerdictDict"]
    E --> H
    F --> H
    G --> I["gpt_eval.json"]

    sub: "Sources: evaluation_kit/dataset/image_shortqa.py:16-143, evaluation_kit/dataset/simplevqa.py:19-179"
```

Sources: `evaluation_kit/dataset/image_shortqa.py:16-143`, `evaluation_kit/dataset/simplevqa.py:19-179`, `tests/evaluation/test_judge_precheck.py:1-80`

---

## 2. VQA, MCQ, and Y/N Datasets (`image_vqa`, `image_mcq`, `image_yorn`)

### `ImageVQADataset`
`ImageVQADataset` defines data structures for OCRVQA, TextVQA, DocVQA, InfoVQA, ChartQA, and GQA (`TYPE = 'VQA'`) [evaluation_kit/dataset/image_vqa.py:12-46](). 
- `_get_eval_method()` maps dataset names to metric types such as `vqa_score`, `relaxed_accuracy`, `accuracy`, or `anls` [evaluation_kit/dataset/image_vqa.py:58-71]().
- `evaluate_heuristic()` performs parallelized evaluation using `mp.Pool` or falls back to `_extract_with_judge()` if a non-exact LLM judge is configured, utilizing `guard_cache()` for intermediate caching [evaluation_kit/dataset/image_vqa.py:73-156]().

### `ImageMCQDataset`
`ImageMCQDataset` manages multiple-choice datasets (`TYPE = 'MCQ'`) including MMBench variants, SEEDBench series, ScienceQA, MMT-Bench, AesBench, Q-Bench, and AI2D [evaluation_kit/dataset/image_mcq.py:42-101](). Prompts are structured to extract single-letter options.

### `ImageYORNDataset`
`ImageYORNDataset` handles Yes/No benchmarks (`TYPE = 'Y/N'`) like MME, HallusionBench, POPE, AMBER, and VSR-zeroshot [evaluation_kit/dataset/image_yorn.py:10-29](). 
- `evaluate()` extracts structured Yes/No decisions via `YOrN_Extraction`, invoking `YOrN_auxeval` for unknown responses [evaluation_kit/dataset/image_yorn.py:41-92]().
- Dataset-specific aggregators—`MME_rating`, `Hallusion_rating`, `POPE_rating`, `AMBER_rating`, and `VSR_rating`—compute specialized sub-metrics and F1 scores [evaluation_kit/dataset/image_yorn.py:104-115](), [evaluation_kit/dataset/utils/yorn.py:5-192]().

```mermaid
graph TD
    A["ImageBaseDataset"] --> B["ImageVQADataset"]
    A --> C["ImageMCQDataset"]
    A --> D["ImageYORNDataset"]
    B --> E["evaluate_heuristic"]
    C --> F["compute_mcq_score"]
    D --> G["YOrN_Extraction"]
    G --> H["MME_rating / POPE_rating"]

    sub: "Sources: evaluation_kit/dataset/image_vqa.py:12-156, evaluation_kit/dataset/image_mcq.py:42-101, evaluation_kit/dataset/image_yorn.py:10-120"
```

Sources: `evaluation_kit/dataset/image_vqa.py:12-156`, `evaluation_kit/dataset/image_mcq.py:42-101`, `evaluation_kit/dataset/image_yorn.py:10-120`, `evaluation_kit/dataset/utils/yorn.py:5-192`

---

## 3. Counting Benchmarks (`CountQA` and `PixmoCount`)

Counting benchmarks measure precise object enumeration in complex visual scenes.

### `CountQA`
- `build_countqa_tsv()` downloads the HuggingFace dataset (`Jayant-Sravan/CountQA`), flattens per-image multi-question lists into individual TSV rows, saves JPEG images to `$LMUData/images/CountQA/`, and appends ` Your final answer should be a single integer.` to questions [evaluation_kit/dataset/countqa.py:21-54]().
- `CountQA.evaluate()` parses integer predictions using `parse_count` without LLM auxiliary extractors, computing Exact Match (`acc`), Relative Accuracy at 5% (`RA@5`), and 10% (`RA@10`) [evaluation_kit/dataset/countqa.py:78-108](). Per-row metrics are emitted via `emit_counting_per_row` [evaluation_kit/dataset/countqa.py:113-135]().

### `PixmoCount`
- `build_pixmo_count_tsv()` downloads Flickr image URLs from `allenai/pixmo-count`, caches them as SHA256-named JPEGs under `$LMUData/images/PixmoCount/`, and drops unavailable images [evaluation_kit/dataset/pixmo_count.py:32-82]().
- `PixmoCount.evaluate()` calculates Mean Absolute Error (`mae`), Root Mean Squared Error (`rmse`), and Exact Match accuracy (`acc`), outputting detailed sidecars through `emit_counting_per_row` [evaluation_kit/dataset/pixmo_count.py:106-151]().

Sources: `evaluation_kit/dataset/countqa.py:21-136`, `evaluation_kit/dataset/pixmo_count.py:32-151`

---

## 4. Spatial Bench Scoring and Option Matching (`cal_scores.py` & `matching_func.py`)

Spatial reasoning benchmarks utilize specialized rule-based and metric calculation functions defined in `evaluation_kit/dataset/utils/spatial_bench/` [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:1-153]().

### Key Metrics in `cal_scores.py`
- `exact_match(pred, target)`: Computes strict string equality after strip and lower [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:18-21]().
- `mean_relative_accuracy(pred, target, start=0.5, end=0.95, interval=0.05)`: Computes Mean Relative Accuracy (MRA) across ten confidence thresholds ($\theta \in [0.50, 0.95]$) based on normalized absolute error [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:31-44]().
- `compute_na_score(df)`: Evaluates numerical-answer (NA) items using MRA [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:97-126]().
- `compute_caa_score(df_all)`: Computes Class-Adjusted Accuracy (CAA) for multiple-choice questions accounting for option count cardinality ($n_i$) [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:129-153]().

### Robust Extraction in `matching_func.py`
`can_match_option(answer_text, choices=None)` extracts option letters ('A'..'F') from free-form model generations through a multi-step heuristic pipeline [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:41-48]():
1. Dynamic letter set bounding based on allowed choices [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:68-78]().
2. Block-level search for `<answer>...</answer>` tags [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:79-82]().
3. Tail anchor matching preceding `</answer>` or `</think>` tags [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:84-105]().
4. Scan of the last N lines following think blocks or within global tail windows [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:150-165]().
5. Phrase-style conclusion matching (e.g., `final answer: B`) [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:168-178]().

```mermaid
graph TD
    A["RawModelPrediction"] --> B["can_match_option"]
    B --> C["CheckTagBlock"]
    C -->|Found| D["ExtractedOption"]
    C -->|Not Found| E["CheckTailAnchors"]
    E -->|Found| D
    E -->|Not Found| F["ScanLastLines"]
    F -->|Found| D
    F -->|Not Found| G["PhraseStyleConclusion"]
    G --> D
    D --> H["compute_mcq_score"]
    H --> I["HitIndicator"]

    sub: "Sources: evaluation_kit/dataset/utils/spatial_bench/matching_func.py:41-178, evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:79-94"
```

Sources: `evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:1-153`, `evaluation_kit/dataset/utils/spatial_bench/matching_func.py:1-178`

---

