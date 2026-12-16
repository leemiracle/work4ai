<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · extra page Evaluation Metrics and Benchmarks · fetched 2026-11-13 -->

# Evaluation Metrics and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/evaluation/deep_research_bench_eval/README.md](agent/evaluation/deep_research_bench_eval/README.md)
- [agent/evaluation/deep_research_bench_eval/drb_formatter.py](agent/evaluation/deep_research_bench_eval/drb_formatter.py)
- [agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh](agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh)
- [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py](agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py)
- [agent/evaluation/short_form_qa_eval/short_form_eval.py](agent/evaluation/short_form_qa_eval/short_form_eval.py)
- [agent/evaluation/sqa_eval/convert_to_asta_format.py](agent/evaluation/sqa_eval/convert_to_asta_format.py)
- [agent/evaluation/sqa_eval/test.jsonl](agent/evaluation/sqa_eval/test.jsonl)
- [agent/evaluation/sqa_eval/test_asta_format.jsonl](agent/evaluation/sqa_eval/test_asta_format.jsonl)
- [agent/scripts/evaluate.py](agent/scripts/evaluate.py)

</details>



## Purpose and Scope

This page documents the evaluation metrics and benchmarks used to assess DR-Tulu's deep research capabilities. It provides detailed specifications for each metric type (citation quality, accuracy, coverage, rubric-based) and describes how different benchmarks are evaluated. For practical instructions on running evaluations, see [Running Evaluations](#2.5.1). For the overall evaluation system architecture, see [Evaluation Framework](#2.5).

The evaluation system supports two broad categories:
- **Long-form benchmarks**: Require detailed research reports with citations (DRB, ResearchQA, HealthBench, SQA-CS-V2, Genetic Diseases QA)
- **Short-form benchmarks**: Require concise factual answers (SimpleQA, 2wiki, webwalker, DSQA)

---

## Metric Categories Overview

The evaluation framework employs four primary metric categories, each tailored to specific aspects of research quality:

```mermaid
graph TB
    subgraph "Evaluation Metrics"
        Citation["Citation Quality<br/>RACE, FACT"]
        Accuracy["Accuracy<br/>F1, Exact Match, LLM Judge"]
        Coverage["Coverage<br/>Information Completeness"]
        Rubric["Rubric-Based<br/>Custom Criteria"]
    end
    
    subgraph "Long-Form Benchmarks"
        DRB["Deep Research Bench"]
        ResearchQA["ResearchQA"]
        HealthBench["HealthBench"]
        GeneticQA["Genetic Diseases QA"]
        SQACSV2["SQA-CS-V2"]
    end
    
    subgraph "Short-Form Benchmarks"
        SimpleQA["SimpleQA"]
        TwoWiki["2wiki"]
        WebWalker["webwalker"]
        DSQA["DSQA"]
    end
    
    Citation --> DRB
    Citation --> GeneticQA
    Coverage --> ResearchQA
    Rubric --> HealthBench
    Rubric --> SQACSV2
    Rubric --> GeneticQA
    
    Accuracy --> SimpleQA
    Accuracy --> TwoWiki
    Accuracy --> WebWalker
    Accuracy --> DSQA
```

**Metric to Benchmark Mapping**

| Metric Category | Primary Benchmarks | Key Characteristics |
|-----------------|-------------------|---------------------|
| Citation Quality (RACE, FACT) | DRB, Genetic Diseases QA | Validates source attribution and claim support |
| Coverage | ResearchQA | Measures information completeness against reference facts |
| Rubric-Based | HealthBench, SQA-CS-V2, Genetic Diseases QA | LLM judges score against predefined criteria |
| Accuracy (F1, Exact Match) | SimpleQA, 2wiki, webwalker, DSQA | Token-level matching for factual correctness |

Sources: [agent/scripts/evaluate.py:1-340](), [agent/evaluation/deep_research_bench_eval/README.md:1-86]()

---

## Citation Quality Metrics

### RACE (Reference-based and Adaptive Criteria-driven Evaluation)

RACE evaluates the quality of generated research articles using an LLM judge with adaptive criteria. It focuses on content quality, structure, and research methodology rather than citation accuracy.

**Evaluation Process:**
1. Article is submitted to the Deep Research Bench evaluation framework
2. LLM judge (typically Gemini) scores the article across multiple dimensions
3. Scores are aggregated into an overall RACE metric

**Key Configuration:**
- External evaluation through [Deep Research Bench repository](https://github.com/Ayanami0730/deep_research_bench)
- Requires Gemini API key for LLM evaluation
- Model: `gemini-2.5-flash-preview-09-2025` (updated from deprecated version)

**Implementation Note:** RACE evaluation requires format conversion via `drb_formatter.py` before submission to the external repository.

Sources: [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh:1-91]()

### FACT (Factual Abundance and Citation Trustworthiness)

FACT measures citation accuracy by validating whether claims in the generated text are supported by their cited sources.

**Evaluation Pipeline:**

```mermaid
graph LR
    Response["Generated Response<br/>with Citations"]
    Extract["Extract Citations<br/>drb_formatter.py"]
    Parse["Parse Claim-Source Pairs"]
    Validate["Validate Each Claim<br/>validate.py"]
    Aggregate["Compute FACT Score<br/>stat.py"]
    
    Response --> Extract
    Extract --> Parse
    Parse --> Validate
    Validate --> Aggregate
```

**FACT Components:**
1. **Citation Extraction**: Parses `<cite id="...">...</cite>` tags and matches them to source content
2. **Claim-Source Mapping**: Associates each cited span with the corresponding snippet/webpage content
3. **Validation**: LLM judge determines if source content supports the claim
4. **Aggregation**: Computes percentage of supported claims

**Key Implementation Details:**
- Citation format: `<cite id="snippet_id">claim text</cite>`
- Source content extracted from `<snippet>` or `<webpage>` tags in full traces
- Validation handled by external DRB repository tools
- Output: `results/fact/<task_name>/fact_result.txt`

Sources: [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/deep_research_bench_eval/drb_formatter.py:1-301]()

---

## Accuracy Metrics

### F1 Score

F1 score measures token-level overlap between predicted and ground-truth answers, balancing precision and recall.

**Computation:**
```python
def f1_score(prediction, ground_truth):
    # Normalize both texts (lowercase, remove punctuation/articles)
    prediction_tokens = normalize_answer(prediction).split()
    ground_truth_tokens = normalize_answer(ground_truth).split()
    
    # Count common tokens
    common = Counter(prediction_tokens) & Counter(ground_truth_tokens)
    num_same = sum(common.values())
    
    # Calculate F1
    precision = num_same / len(prediction_tokens)
    recall = num_same / len(ground_truth_tokens)
    f1 = (2 * precision * recall) / (precision + recall)
    return f1
```

**Usage:** Primary metric for short-form QA tasks (2wiki, webwalker, DSQA) and optional for other tasks.

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:145-182]()

### Exact Match

Exact match determines if the normalized prediction exactly matches any of the ground-truth answers.

**Normalization Process:**
1. Convert to lowercase
2. Remove punctuation
3. Remove articles (a, an, the)
4. Collapse whitespace

**Implementation:**
```python
def is_exact_match(prediction: str, golds: Iterable[str]) -> bool:
    pred_norm = normalize_text(prediction)
    for g in golds:
        if normalize_text(str(g)) == pred_norm:
            return True
    return False
```

**Usage:** Alternative metric for short-form QA, particularly for GPQA and tasks requiring precise answers.

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:110-143]()

### LLM Judge

LLM judge uses a language model to determine answer correctness when exact matching is insufficient.

**Evaluation Template:**
```
Judge whether the following [response] to [question] is correct 
based on the precise and unambiguous [correct_answer].

[question]: <question>
[response]: <response>
[correct_answer]: <correct_answer>

Your judgement must include:
- extracted_final_answer: the final exact answer from response
- reasoning: rationale focusing on equivalence to correct_answer
- correct: yes or no
```

**Configuration:**
- Default grader model: `gpt-4.1-2025-04-14` (configurable via `--grader-model`)
- Temperature: 0 (deterministic)
- Max tokens: 1000
- System message: `OPENAI_SYSTEM_MESSAGE_API`

**Usage:** Used when `metric="judge"` in `ShortFormQAEval` initialization.

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:221-244](), [agent/scripts/evaluate.py:286-289]()

---

## Coverage and Rubric-Based Metrics

### ResearchQA Coverage

Coverage measures how completely a response addresses all aspects of a research question by comparing against reference facts.

**Evaluation Process:**
1. Load ResearchQA test set with reference facts
2. Extract coverage-relevant information from generated answer
3. LLM judge compares answer to reference facts
4. Compute coverage score as percentage of reference facts addressed

**Implementation:**
```python
results, coverages = compute_coverage(
    data_path="evaluation/research_qa_eval/data/test.json",
    response_map=response_map,  # Maps orig_id to answer
    output_path=None,
    batch_size=10,
    model="gpt-4.1-mini"
)
score = sum(coverages) / len(coverages)
```

**Key Configuration:**
- Grader model: `gpt-4.1-mini-2025-04-14` (hardcoded for ResearchQA)
- Batch size: 10
- Output includes per-example coverage scores

Sources: [agent/scripts/evaluate.py:71-121](), [agent/evaluation/research_qa_eval/compute_coverage.py]()

### Genetic Diseases QA Rubrics

Genetic Diseases QA employs custom rubrics that evaluate responses across multiple dimensions with instance-specific criteria.

**Rubric Structure:**

```mermaid
graph TB
    Example["Example with Question Type"]
    GeneralRubrics["General Rubrics<br/>correct_answer, synthesis"]
    InstanceRubrics["Instance-Specific Rubrics<br/>evidence_quality, consistency"]
    
    LLMJudge["LLM Judge<br/>Per-Rubric Evaluation"]
    CitationValidator["Citation Validator<br/>Claim Support"]
    
    Scores["Individual Rubric Scores"]
    Overall["Overall Score<br/>weighted average"]
    
    Example --> GeneralRubrics
    Example --> InstanceRubrics
    
    GeneralRubrics --> LLMJudge
    InstanceRubrics --> LLMJudge
    InstanceRubrics --> CitationValidator
    
    LLMJudge --> Scores
    CitationValidator --> Scores
    Scores --> Overall
```

**Rubric Types:**

| Rubric Name | Type | Evaluation Method | Purpose |
|-------------|------|-------------------|---------|
| `correct_answer` | Binary | LLM Judge | Validates factual accuracy |
| `synthesis` | Binary | LLM Judge | Assesses information integration |
| `evidence_quality` | Binary | LLM Judge | Checks source reliability |
| `consistency` | Continuous (0-1) | Citation Validator | Measures claim support rate |

**Citation Consistency Evaluation:**
```python
# For each cited source:
# 1. Extract claims that reference it
# 2. LLM judge validates each claim against source content
# 3. Compute: claims_supported / total_claims
# 4. Binary pass if > 50% claims supported

if rubric_item["name"] == "consistency":
    claims_supported = 0
    total_claims = 0
    for snippet_id, payload in citation_map.items():
        content = payload["original_source"]
        cite_spans = payload["cited_spans"]
        # Validate each claim against content
        grading_response = grader_model(citation_grader_prompt)
        claims_supported += num_supported
        total_claims += len(claims)
    criteria_met = (total_claims > 0 and 
                   claims_supported / total_claims > 0.5)
```

**Overall Score Calculation:**
```python
def calculate_score(rubric_items, grading_response_list):
    achieved_points = 0
    for response in grading_response_list:
        if "claims_supported" in response:
            # Citation consistency rubric
            cite_acc = response["claims_supported"] / response["total_claims"]
            achieved_points += cite_acc
        elif response["criteria_met"]:
            # Binary rubric
            achieved_points += 1
    return achieved_points / len(rubric_items)
```

**Configuration:**
- Grader model: `gpt-4.1-2025-04-14` (default)
- Run mode: Required parameter specifying citation format (`auto_search_sft`, `auto_reason_search`, `oai_search`, `gemini_search`, `asta`)
- Concurrent evaluation: Configurable threads (default: 10)

Sources: [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:1-533](), [agent/scripts/evaluate.py:123-167]()

---

## Benchmark Categories

### Long-Form vs. Short-Form Distinction

```mermaid
graph LR
    subgraph "Long-Form Benchmarks"
        LF1["Require detailed reports"]
        LF2["Citations mandatory"]
        LF3["Multi-paragraph responses"]
        LF4["Research synthesis"]
    end
    
    subgraph "Short-Form Benchmarks"
        SF1["Concise factual answers"]
        SF2["No citation requirement"]
        SF3["Single sentence typical"]
        SF4["Direct fact retrieval"]
    end
    
    subgraph "Evaluation Approach"
        LFEval["Content quality<br/>Citation accuracy<br/>Coverage depth"]
        SFEval["Answer correctness<br/>Token-level metrics<br/>Fast validation"]
    end
    
    LF1 --> LFEval
    LF2 --> LFEval
    LF3 --> LFEval
    LF4 --> LFEval
    
    SF1 --> SFEval
    SF2 --> SFEval
    SF3 --> SFEval
    SF4 --> SFEval
```

**Task Distribution:**

| Category | Benchmarks | Typical Metrics | Workflow |
|----------|-----------|-----------------|----------|
| Long-Form | DRB, ResearchQA, HealthBench, SQA-CS-V2, Genetic Diseases QA | RACE, FACT, Coverage, Rubric-Based | `auto_search_sft` workflow |
| Short-Form | SimpleQA, 2wiki, webwalker, DSQA | F1, Exact Match, LLM Judge | Direct QA with concise answers |

Sources: [agent/scripts/evaluate.py:1-340]()

---

## Long-Form Benchmark Details

### Deep Research Bench (DRB)

Deep Research Bench evaluates comprehensive research reports using RACE and FACT metrics through an external evaluation framework.

**Evaluation Workflow:**

```mermaid
sequenceDiagram
    participant Gen as Workflow Generation
    participant Format as drb_formatter.py
    participant DRBRepo as Deep Research Bench Repo
    participant RACE as RACE Evaluator
    participant FACT as FACT Evaluator
    
    Gen->>Format: Output JSONL with full_traces
    Format->>Format: Extract citations from traces
    Format->>Format: Parse cite tags and sources
    Format->>DRBRepo: Write to data/test_data/raw_data/
    Format->>DRBRepo: Write to results/fact/<task>/scraped.jsonl
    
    DRBRepo->>RACE: deepresearch_bench_race.py
    RACE->>RACE: LLM judge evaluates article
    RACE-->>DRBRepo: output_<task>.log
    
    DRBRepo->>FACT: validate.py (validate citations)
    FACT->>FACT: Check claim support
    FACT->>FACT: stat.py (aggregate results)
    FACT-->>DRBRepo: results/fact/<task>/fact_result.txt
```

**Data Format Conversion:**

The system uses a custom citation format that must be converted to DRB's expected format:

```python
# Input format (DR-Tulu):
# <cite id="snippet-id">claim text</cite>
# <snippet id="snippet-id">Title: ...\nURL: ...\nSnippet: ...</snippet>

# Output format (DRB):
# {
#   "id": "example_id",
#   "prompt": "question",
#   "article": "text with [1] [2] citations",
#   "citations_deduped": {
#     "url": {
#       "facts": ["claim1", "claim2"],
#       "url_content": "snippet content"
#     }
#   }
# }
```

**Running DRB Evaluation:**
1. Generate output: `agent/scripts/auto_search.sh` with `deep_research_bench` task
2. Convert format:
```bash
python drb_formatter.py \
    --input_file_path /path/to/drb-output.jsonl \
    --task_name drb-task-name \
    --drb_repo_path /path/to/deep_research_bench
```
3. Run evaluation in DRB repo:
```bash
bash run_benchmark_scraped.sh  # Runs both RACE and FACT
```

**Configuration:**
- RACE results: `output_<task_name>.log` in DRB repo root
- FACT results: `results/fact/<task_name>/fact_result.txt`
- API keys required: `GEMINI_API_KEY`, `JINA_API_KEY`

Sources: [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/deep_research_bench_eval/drb_formatter.py:1-301](), [agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh:1-91]()

### ResearchQA

ResearchQA evaluates coverage of research questions by comparing generated answers against curated reference facts.

**Dataset Structure:**
- Test set: `evaluation/research_qa_eval/data/test.json`
- Each example includes:
  - `orig_id`: Unique identifier
  - Question/prompt
  - Reference facts (ground truth)

**Evaluation Process:**
```python
# 1. Load dataset and responses
download_researchqa_dataset(split="test.json", 
                           output_dir="evaluation/research_qa_eval/data")
response_map = {
    example["original_data"]["orig_id"]: {"answer": example["final_response"]}
    for example in examples
}

# 2. Compute coverage
results, coverages = compute_coverage(
    data_path="evaluation/research_qa_eval/data/test.json",
    response_map=response_map,
    batch_size=10,
    model="gpt-4.1-mini-2025-04-14"
)

# 3. Aggregate
final_score = sum(coverages) / len(coverages)
```

**Invocation:**
```bash
python evaluate.py researchqa /path/to/output.jsonl \
    --grader-model gpt-4.1-mini-2025-04-14
```

Sources: [agent/scripts/evaluate.py:71-121]()

### HealthBench

HealthBench uses rubric-based evaluation for medical/health research questions. Implementation details are similar to the generic rubric-based evaluation in the framework.

**Evaluation Class:**
- Class: `HealthBenchEval`
- Location: `evaluation/health_bench_eval/healthbench_eval.py`
- Metric type: Rubric-based LLM judge

**Invocation:**
```bash
python evaluate.py healthbench /path/to/output.jsonl \
    --grader-model gpt-4.1-2025-04-14
```

Sources: [agent/scripts/evaluate.py:25-40](), [agent/scripts/evaluate.py:194-266]()

### SQA-CS-V2

SQA-CS-V2 (not to be confused with short-form QA) evaluates science question answering with rubric-based criteria.

**Format Conversion for ASTA:**

The system supports converting outputs to ASTA format for external evaluation:

```python
# Convert citations from:
# <cite id="id">text</cite>
# To:
# text [id]

def change_citations_astabench_format(text: str) -> str:
    pattern = r'<cite id=["\']?([^"\'>\s]+)["\']?>\s*(.*?)\s*</cite>'
    def repl(match):
        ids = match.group(1).split(",")
        snippet = match.group(2).strip()
        cites = "".join(f"[{cid}]" for cid in ids)
        if snippet[-1] in ".!?,":
            return snippet[:-1] + " " + cites + snippet[-1]
        return snippet + " " + cites
    return re.sub(pattern, repl, text)
```

**Usage:**
```bash
python convert_to_asta_format.py \
    --folder /path/to/eval_output \
    --file sqa-cs-v2-output.jsonl
```

Sources: [agent/evaluation/sqa_eval/convert_to_asta_format.py:1-180]()

### Genetic Diseases QA

Genetic Diseases QA evaluates clinical genetics research with highly detailed rubrics including citation validation.

**Key Features:**
1. **Hybrid Rubric System**: Combines binary criteria and continuous citation metrics
2. **Citation Validation**: Extracts and validates claims against cited sources
3. **Run-Mode Specific**: Citation parsing depends on workflow used (`auto_search_sft`, `auto_reason_search`, etc.)

**Citation Extraction by Run Mode:**

```mermaid
graph TB
    GenData["Generated Output"]
    RunMode{"Run Mode?"}
    
    AutoSearch["auto_search_sft/<br/>auto_reason_search"]
    OtherModes["oai_search/<br/>gemini_search/asta"]
    
    ExtractTags["Extract from<br/>&lt;snippet&gt;/&lt;webpage&gt; tags"]
    ExtractPrecomputed["Use precomputed<br/>cited_snippets"]
    
    ParseCites["Parse &lt;cite id=...&gt;<br/>in response"]
    
    CitationMap["Citation Map:<br/>{id: {source, spans}}"]
    
    GenData --> RunMode
    RunMode -->|auto_* modes| AutoSearch
    RunMode -->|other modes| OtherModes
    
    AutoSearch --> ExtractTags
    OtherModes --> ExtractPrecomputed
    
    ExtractTags --> ParseCites
    ExtractPrecomputed --> ParseCites
    
    ParseCites --> CitationMap
```

**Rubric Evaluation:**
```python
# Example rubric item structure
{
    "name": "consistency",  # or "correct_answer", "synthesis", etc.
    "criterion": "Citations accurately support claims",
    "points": 1.0
}

# Evaluation for citation consistency:
for snippet_id, payload in citation_map.items():
    grader_prompt = CITATION_GRADER_TEMPLATE.replace(
        "<<content>>", payload["original_source"]
    ).replace("<<claims>>", payload["cited_spans"])
    
    response = grader_model(grader_prompt)
    # Response: {"claims": [{"text": "...", "is_supported": bool}]}
    claims_supported += sum(1 for c in response["claims"] 
                           if c["is_supported"])
    total_claims += len(response["claims"])

# Pass if > 50% claims supported
criteria_met = (claims_supported / total_claims > 0.5)
```

**Invocation:**
```bash
python evaluate.py genetic_diseases_qa /path/to/output.jsonl \
    --run_mode auto_reason_search \
    --grader-model gpt-4.1-2025-04-14
```

**Critical Configuration:**
- `--run_mode` is **required** to correctly parse citations
- Different run modes use different citation formats
- Default grader: `gpt-4.1-2025-04-14`

Sources: [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:1-533](), [agent/scripts/evaluate.py:123-167]()

---

## Short-Form Benchmark Details

### Supported Short-Form Tasks

The system supports multiple short-form QA datasets through a unified evaluation interface:

```python
SUPPORTED_TASKS = {
    "2wiki": "akariasai/2wiki_rand1k",
    "webwalker": "rl-research/webwalker_test",
    "dsqa": "rl-research/dsqa",
    "simpleqa": "<simpleqa_dataset>",
    "tqa": "rulins/tqa_rlvr_no_prompt",
    "nq": "rulins/nq_rlvr_no_prompt",
    "hotpotqa": "rulins/hotpotqa_rlvr_no_prompt",
    "gpqa": "rl-rag/gpqa_diamond_rlvr_no_prompt",
    # ... and others
}
```

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:57-75]()

### SimpleQA

SimpleQA evaluates factual knowledge with straightforward questions requiring brief, accurate answers.

**Evaluation Class:**
- Class: `SimpleQAEval`
- Inherits from: `Eval` base class
- Primary metric: LLM judge (can also use F1 or exact match)

**Invocation:**
```bash
python evaluate.py simpleqa /path/to/output.jsonl \
    --grader-model gpt-4.1-2025-04-14
```

Sources: [agent/scripts/evaluate.py:228-239](), [agent/evaluation/simple_qa_eval/simpleqa_eval.py]()

### 2wiki, webwalker, DSQA

These multi-hop and web-based QA benchmarks use the `ShortFormQAEval` class with configurable metrics.

**Unified Evaluation Interface:**

```mermaid
graph TB
    Task["Task Name<br/>(2wiki/webwalker/dsqa)"]
    Loader["Dataset Loader"]
    
    Metric{"Metric Type"}
    F1["F1 Score"]
    Exact["Exact Match"]
    Judge["LLM Judge"]
    
    Eval["ShortFormQAEval"]
    Results["SingleEvalResult<br/>per example"]
    Aggregate["Aggregate Score"]
    
    Task --> Loader
    Loader --> Eval
    
    Eval --> Metric
    Metric -->|"default"| F1
    Metric -->|"GPQA"| Exact
    Metric -->|"--metric judge"| Judge
    
    F1 --> Results
    Exact --> Results
    Judge --> Results
    
    Results --> Aggregate
```

**Key Implementation Details:**

1. **Dataset Loading:**
```python
if task == "dsqa":
    rows = load_dsqa_data(num_examples)
else:
    dataset_repo = SUPPORTED_TASKS[task]
    rows = load_shortformqa_data(dataset_repo, num_examples)
```

2. **Metric Selection:**
```python
# Auto-select exact match for GPQA
if "gpqa" in dataset_repo:
    metric = "exact"

# Evaluate based on metric
if metric == "exact":
    is_correct = is_exact_match(pred, row["answers"])
elif metric == "f1":
    score = is_f1_match(pred, row["answers"])
elif metric == "judge":
    is_correct = _grade_with_judge(question, gold, pred)
```

3. **Normalization:**
- All answers normalized before comparison
- Lowercase, remove punctuation, remove articles (a/an/the)
- Collapse whitespace

**Invocation:**
```bash
# Default F1 metric
python evaluate.py 2wiki /path/to/output.jsonl

# Use exact match
python evaluate.py webwalker /path/to/output.jsonl --task_type exact

# Use LLM judge
python evaluate.py dsqa /path/to/output.jsonl --task_type judge
```

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:184-367](), [agent/scripts/evaluate.py:194-266]()

---

## Evaluation Script Integration

### Main Evaluation Entry Point

The `evaluate.py` script provides a unified interface for all evaluation tasks:

```mermaid
graph TB
    CLI["evaluate.py CLI"]
    
    TaskDetect{"Task Type"}
    
    ResearchQA["evaluate_researchqa()"]
    GeneticQA["evaluate_genetic_disease_qa()"]
    Other["run_evaluation()"]
    
    LoadData["Load JSONL Data"]
    Convert["convert_to_evaluate_format()"]
    
    EvalClass["Task-Specific Eval Class"]
    Results["Evaluation Results"]
    Save["save_evaluation_results()"]
    
    CLI --> TaskDetect
    
    TaskDetect -->|"researchqa"| ResearchQA
    TaskDetect -->|"genetic_diseases_qa"| GeneticQA
    TaskDetect -->|"others"| Other
    
    Other --> LoadData
    LoadData --> Convert
    Convert --> EvalClass
    
    EvalClass -->|"simpleqa"| SimpleQAEval
    EvalClass -->|"healthbench"| HealthBenchEval
    EvalClass -->|"2wiki/dsqa/..."| ShortFormQAEval
    
    ResearchQA --> Results
    GeneticQA --> Results
    EvalClass --> Results
    
    Results --> Save
```

**Format Conversion:**
```python
def convert_to_evaluate_format(original_examples):
    """Convert workflow output to evaluation format"""
    return [{
        "id": ele["example_id"],
        "row": ele["original_data"],
        "response_text": ele["final_response"],
        "actual_queried_prompt_messages": [
            {"content": ele["problem"], "role": "user"}
        ]
    } for ele in original_examples]
```

**Result Structure:**
```python
{
    "task": "task_name",
    "run_mode": "evaluation",
    "score": 0.85,
    "metrics": {
        "coverage": 0.85,  # or "is_correct", "f1", etc.
        # ... other metrics
    },
    "metadata": {},
    "num_examples": 100,
    "per_example_results": [...]  # Optional
}
```

**Common Parameters:**
- `--save_path`: Custom output path (default: `<input_stem>_eval_results.json`)
- `--grader-model`: LLM judge model (default: `gpt-4.1-2025-04-14`)
- `--run_mode`: Citation format for genetic diseases QA
- `--debug`: Limit to first 5 examples

Sources: [agent/scripts/evaluate.py:1-340]()

---

## Metric Selection Guidelines

**Choosing the Right Metric:**

| Benchmark Type | Recommended Metric | Rationale |
|----------------|-------------------|-----------|
| Research reports with citations | RACE + FACT | Validates both content quality and citation accuracy |
| Long-form QA requiring coverage | Coverage | Ensures all aspects of question are addressed |
| Medical/domain-specific research | Rubric-based | Allows custom criteria for specialized evaluation |
| Short factual QA | F1 or Exact Match | Fast, deterministic validation |
| Ambiguous short-form QA | LLM Judge | Handles paraphrasing and equivalence |
| Multi-hop reasoning | F1 + LLM Judge | Balances recall of facts with semantic correctness |

**Performance Considerations:**

| Metric | Speed | Cost | Deterministic | Best For |
|--------|-------|------|---------------|----------|
| Exact Match | ⚡⚡⚡ | Free | ✓ | Precise factual answers |
| F1 Score | ⚡⚡⚡ | Free | ✓ | Token-level overlap |
| LLM Judge | ⚡ | $$ | ✗ | Semantic equivalence |
| RACE | ⚡ | $$$ | ✗ | Article quality |
| FACT | ⚡ | $$$ | ✗ | Citation accuracy |
| Coverage | ⚡ | $$ | ✗ | Information completeness |
| Rubric-based | ⚡ | $$ | ✗ | Custom criteria |

Sources: [agent/scripts/evaluate.py:1-340](), [agent/evaluation/short_form_qa_eval/short_form_eval.py:184-367]()

---

## Summary

The DR-Tulu evaluation framework provides comprehensive assessment across multiple dimensions:

1. **Citation Quality**: RACE and FACT metrics validate source attribution in research reports
2. **Accuracy**: F1, exact match, and LLM judge metrics measure factual correctness
3. **Coverage**: ResearchQA-specific metric ensures comprehensive information retrieval
4. **Rubrics**: Flexible criterion-based evaluation for domain-specific benchmarks

The system supports **5 long-form benchmarks** (DRB, ResearchQA, HealthBench, SQA-CS-V2, Genetic Diseases QA) and **4+ short-form benchmarks** (SimpleQA, 2wiki, webwalker, DSQA), with unified evaluation through [agent/scripts/evaluate.py:1-340](). For practical usage instructions, see [Running Evaluations](#2.5.1).

Sources: [agent/scripts/evaluate.py:1-340](), [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:1-533](), [agent/evaluation/short_form_qa_eval/short_form_eval.py:1-367]()

---

