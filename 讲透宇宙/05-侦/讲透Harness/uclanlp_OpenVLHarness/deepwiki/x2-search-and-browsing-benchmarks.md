<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · extra page Search and Browsing Benchmarks · fetched 2026-11-13 -->

# Search and Browsing Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/browsecomp_vl.py](evaluation_kit/dataset/browsecomp_vl.py)
- [evaluation_kit/dataset/freak.py](evaluation_kit/dataset/freak.py)
- [evaluation_kit/dataset/mmbrowsecomp.py](evaluation_kit/dataset/mmbrowsecomp.py)
- [evaluation_kit/dataset/mmsearch.py](evaluation_kit/dataset/mmsearch.py)
- [evaluation_kit/dataset/mmsearch_plus.py](evaluation_kit/dataset/mmsearch_plus.py)
- [evaluation_kit/dataset/realxbench.py](evaluation_kit/dataset/realxbench.py)
- [evaluation_kit/dataset/utils/mmbrowsecomp_judge.py](evaluation_kit/dataset/utils/mmbrowsecomp_judge.py)
- [evaluation_kit/dataset/utils/visbrowse_bench_judge.py](evaluation_kit/dataset/utils/visbrowse_bench_judge.py)
- [evaluation_kit/dataset/vdrbench.py](evaluation_kit/dataset/vdrbench.py)
- [evaluation_kit/dataset/visbrowse_bench.py](evaluation_kit/dataset/visbrowse_bench.py)

</details>



This section covers the architecture, data loading pipelines, decryption routines, prompt instructions, and evaluation metrics for the search-intensive and visual web-browsing benchmarks integrated into the OpenVLHarness evaluation kit (`evaluation_kit/dataset/`). These benchmarks evaluate an MLLM's ability to interleave perception, multi-step web search, webpage traversal, and deep visual reasoning.

---

## 1. Benchmark Overview & Inventory

The harness implements eight distinct search and browsing benchmarks. Each dataset integrates custom downloading/caching logic, normalization functions, and specialized grading pipelines (combining token-level F1, exact match, and LLM-as-a-judge protocols).

| Benchmark | Source / HuggingFace ID | Modality | Primary Evaluation Metric | Key Implementation Files |
| :--- | :--- | :--- | :--- | :--- |
| **MMSearch** | `CaraJ/MMSearch` [evaluation_kit/dataset/mmsearch.py:21-22]() | VQA + Search | Token F1 + HLE LLM Judge [evaluation_kit/dataset/mmsearch.py:153-167]() | `evaluation_kit/dataset/mmsearch.py` [evaluation_kit/dataset/mmsearch.py:1-177]() |
| **MMSearch-Plus** | `Cie1/MMSearch-Plus` [evaluation_kit/dataset/mmsearch_plus.py:35-36]() | VQA + Multi-image | Token F1, Exact Match, HLE Judge [evaluation_kit/dataset/mmsearch_plus.py:152-170]() | `evaluation_kit/dataset/mmsearch_plus.py` [evaluation_kit/dataset/mmsearch_plus.py:1-197]() |
| **BrowseComp-VL** | Alibaba DeepResearch (Sparse Git) [evaluation_kit/dataset/browsecomp_vl.py:61-64]() | Web Browsing + VQA | Binary HLE Judge Accuracy [evaluation_kit/dataset/browsecomp_vl.py:154-156]() | `evaluation_kit/dataset/browsecomp_vl.py` [evaluation_kit/dataset/browsecomp_vl.py:1-156]() |
| **MMBrowseComp** | `mmbrowsecomp/MMBrowseComp` [evaluation_kit/dataset/mmbrowsecomp.py:101-102]() | Multimodal Web | Checklist Score & Overall Correctness [evaluation_kit/dataset/utils/mmbrowsecomp_judge.py:55-125]() | `evaluation_kit/dataset/mmbrowsecomp.py`, `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py` |
| **VisBrowseBench** | `Zhengbo-Zhang/VisBrowse-Bench` [evaluation_kit/dataset/visbrowse_bench.py:57-58]() | Visual-Native Browsing | Semantic Yes/No (VBB) & VDR Judge [evaluation_kit/dataset/visbrowse_bench.py:27-30]() | `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/utils/visbrowse_bench_judge.py` |
| **VDRBench** | `Osilly/VDR-Bench-testmini` [evaluation_kit/dataset/vdrbench.py:31-33]() | Vision-DeepResearch | Token F1 + HLE Judge [evaluation_kit/dataset/vdrbench.py:138-150]() | `evaluation_kit/dataset/vdrbench.py` [evaluation_kit/dataset/vdrbench.py:1-191]() |
| **RealXBench** | `glowol/RealXBench` [evaluation_kit/dataset/realxbench.py:29-29]() | VQA (Perception/Search/Reason) | Token F1 + RealXBench Judge [evaluation_kit/dataset/realxbench.py:137-149]() | `evaluation_kit/dataset/realxbench.py` [evaluation_kit/dataset/realxbench.py:1-195]() |
| **FREAK** | `hansQAQ/FREAK` [evaluation_kit/dataset/freak.py:1-6]() | MCQ & Open-ended VQA | Accuracy / Verifier Grade [evaluation_kit/dataset/freak.py:96-110]() | `evaluation_kit/dataset/freak.py` [evaluation_kit/dataset/freak.py:1-179]() |

Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/mmsearch_plus.py`, `evaluation_kit/dataset/browsecomp_vl.py`, `evaluation_kit/dataset/mmbrowsecomp.py`, `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/vdrbench.py`, `evaluation_kit/dataset/realxbench.py`, `evaluation_kit/dataset/freak.py`.

---

## 2. Dataset Implementation Architecture

### 2.1 MMSearch and MMSearch-Plus
Both benchmarks require models to verify claims against search results and provide concise answers using a strict answer-formatting instruction (`MMSEARCH_ANSWER_FORMAT_INSTRUCTION`) [evaluation_kit/dataset/mmsearch.py:169-177]().
* **MMSearch**: Loads via `_mmsearch_load_hf_dataset()`, handling cache corruption by falling back to `LMUDataRoot()` [evaluation_kit/dataset/mmsearch.py:24-63](). Answers are normalized by lowercasing, stripping punctuation, removing English articles ("a", "an", "the"), and collapsing whitespace [evaluation_kit/dataset/mmsearch.py:113-145]().
* **MMSearch-Plus**: Uses an encrypted HuggingFace repository (`Cie1/MMSearch-Plus`) with canary `"MMSearch-Plus"` [evaluation_kit/dataset/mmsearch_plus.py:35-36](). Text fields (`question`, `video_url`, `arxiv_id`, `answer`) are decrypted using SHA-256 key derivation (`_derive_key` and `_decrypt_text`) [evaluation_kit/dataset/mmsearch_plus.py:48-64]() before tokenizing and evaluating via set-based F1 [evaluation_kit/dataset/mmsearch_plus.py:152-165]().

Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/mmsearch_plus.py`.

### 2.2 BrowseComp-VL and MMBrowseComp
* **BrowseComp-VL**: Materializes data dynamically via `_ensure_browsecompvl_data()` [evaluation_kit/dataset/browsecomp_vl.py:37-151](). It performs a sparse Git clone of the upstream `DeepResearch` repository (`WebAgent/WebWatcher/browsecomp-vl/`), extracts tar archives (`level1.tar`, `level2.tar`), and merges them into a standardized TSV file (`BrowseCompVL.tsv`) with categorical L1/L2 domain tags [evaluation_kit/dataset/browsecomp_vl.py:54-150]().
* **MMBrowseComp**: Loads JSONL files (via environment variable `MMBROWSECOMP_JSONL` or local discovery paths) and resolves image paths, base64 strings (`data:image/...`), and URLs through `_resolve_to_local_path()` [evaluation_kit/dataset/mmbrowsecomp.py:34-93](). It supports custom row limits and random sampling modes (`MMBROWSECOMP_MAX_SAMPLES`, `MMBROWSECOMP_SAMPLE_MODE`) [evaluation_kit/dataset/mmbrowsecomp.py:152-168]().

Sources: `evaluation_kit/dataset/browsecomp_vl.py`, `evaluation_kit/dataset/mmbrowsecomp.py`.

### 2.3 VisBrowseBench and VDRBench
* **VisBrowseBench**: A visual-native web browsing benchmark (`Zhengbo-Zhang/VisBrowse-Bench`) containing encrypted canary records [evaluation_kit/dataset/visbrowse_bench.py:1-31](). It decrypts records per-item via SHA-256 XOR derivation using the `canary` string as the password [evaluation_kit/dataset/visbrowse_bench.py:112-123](). Images are fetched from GitHub raw pointers on first build [evaluation_kit/dataset/visbrowse_bench.py:8-11]().
* **VDRBench**: Integrates `Osilly/VDR-Bench-testmini` [evaluation_kit/dataset/vdrbench.py:31-33](). Sample IDs encode difficulty (`base`, `hard`, `hard1`) and category (Game, Art&Music, Sci&Tech, Sports, Nature, etc.) [evaluation_kit/dataset/vdrbench.py:6-8](). Evaluation uses token-level F1 and HLE-style LLM judging [evaluation_kit/dataset/vdrbench.py:10-11]().

Sources: `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/vdrbench.py`.

### 2.4 RealXBench and FREAK
* **RealXBench**: Loads `glowol/RealXBench` [evaluation_kit/dataset/realxbench.py:29](), exposing binary task flags (`perception`, `search`, `reason`) combined into a task type label (`_task_type_label`) [evaluation_kit/dataset/realxbench.py:5-7, 164-174]().
* **FREAK**: Implements two dataset classes: `FREAKMCQDataset` (multiple-choice questions with dynamically shuffled options converted into A, B, C, D columns) [evaluation_kit/dataset/freak.py:22-63]() and `FREAKVQADataset` (open-ended VQA requiring strict LLM verification via `QUESTION_QUALITY_PROMPT_EN_NO_COT`) [evaluation_kit/dataset/freak.py:114-173]().

Sources: `evaluation_kit/dataset/realxbench.py`, `evaluation_kit/dataset/freak.py`.

---

## 3. Data Flow & Evaluation Bridge

The following diagram bridges the natural language dataset space to the concrete Python code entities responsible for loading, decryption, and evaluation execution across the search and browsing benchmarks.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] --> sub6["CodeEntitySpace"]

    sub5_1["MMSearch / MMSearch-Plus HF Dataset"] --> sub6_1["_mmsearch_load_hf_dataset() / _load_hf_dataset()"]
    sub5_2["VisBrowseBench Encrypted Canary"] --> sub6_2["_decrypt() / _derive_key() in visbrowse_bench.py"]
    sub5_3["BrowseComp-VL Sparse Git / Tar"] --> sub6_3["_ensure_browsecompvl_data() in browsecomp_vl.py"]
    sub5_4["MMBrowseComp JSONL / Images"] --> sub6_4["_resolve_to_local_path() in mmbrowsecomp.py"]

    sub6_1 --> sub6_5["ImageBaseDataset Subclasses"]
    sub6_2 --> sub6_5
    sub6_3 --> sub6_5
    sub6_4 --> sub6_5

    sub6_5 --> sub6_6["evaluate() method execution"]
    sub6_6 --> sub6_7["_f1_score() / HLEJudge / MMBrowseCompJudge"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/mmsearch_plus.py`, `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/browsecomp_vl.py`, `evaluation_kit/dataset/mmbrowsecomp.py`*

---

## 4. Judge Protocols and Scoring Pipelines

Evaluation results are processed through specialized evaluation loops that normalize model predictions, extract final answers via regular expressions, and query LLM judges with caching support.

```mermaid
graph TD
    sub1["InferenceOutput"] --> sub2["_extract_answer() / extract_answer_from_item()"]
    sub2 --> sub3["NormalizePrediction (lowercase, strip punc, articles)"]
    sub3 --> sub4["ComputeMetrics (Token F1 / Exact Match / Hit Rate)"]
    
    sub3 --> sub5["LLMJudgeEvaluation"]
    sub5 --> sub6["build_judge() in utils/__init__.py"]
    sub6 --> sub7["Judge Prompt Selection"]
    
    sub7 --> sub8["HLE_JUDGE_PROMPT (MMSearch, MMSearch-Plus, VDRBench, BCVL)"]
    sub7 --> sub9["VISBROWSE_BENCH_JUDGE_PROMPT (VisBrowse-Bench)"]
    sub7 --> sub10["construct_judge_prompt() (MMBrowseComp)"]
    sub7 --> sub11["QUESTION_QUALITY_PROMPT_EN_NO_COT (FREAK VQA)"]

    sub8 --> sub12["parse_hle_judgement()"]
    sub9 --> sub13["parse_visbrowse_bench_verdict()"]
    sub10 --> sub14["parse_judge_response()"]
    sub11 --> sub15["_parse_judgment()"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/vdrbench.py`, `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/utils/visbrowse_bench_judge.py`, `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py`, `evaluation_kit/dataset/freak.py`*

### Key Evaluation Functions
* **Answer Extraction**: Most search benchmarks use regex patterns searching for `Answer: <text>` to isolate the model's final conclusion from its Chain-of-Thought reasoning block [evaluation_kit/dataset/vdrbench.py:152-159]().
* **LLM Judge Caching**: Guard decorators (`guard_cache`, `require_judge`) prevent redundant API calls during multi-run evaluations across datasets [evaluation_kit/dataset/vdrbench.py:27]().
* **MMBrowseComp Checklist Scoring**: Evaluates models against both a reference checklist (vector of fulfilled constraints) and overall correctness (`OVERALL_CORRECTNESS: YES/NO`) [evaluation_kit/dataset/utils/mmbrowsecomp_judge.py:72-102]().

Sources: `evaluation_kit/dataset/vdrbench.py`, `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py`, `evaluation_kit/dataset/freak.py`.

---

