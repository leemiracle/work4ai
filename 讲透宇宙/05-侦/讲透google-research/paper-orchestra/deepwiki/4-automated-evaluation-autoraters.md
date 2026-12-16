<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/paper-orchestra · page 4 Automated Evaluation (Autoraters) · fetched 2026-11-24 -->

# Automated Evaluation (Autoraters)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/agent_review.py](autoraters/agent_review.py)
- [autoraters/citation_f1.py](autoraters/citation_f1.py)
- [autoraters/lit_review_quality.py](autoraters/lit_review_quality.py)

</details>



The `autoraters/` subsystem provides a suite of tools for the objective and automated evaluation of generated academic papers. These evaluators measure quality across three primary dimensions: overall technical quality (simulated peer review), literature review depth, and citation accuracy. Additionally, the system supports side-by-side (SxS) comparisons to benchmark different model outputs or pipeline configurations.

### Evaluation Architecture

The subsystem bridges the "Natural Language Space" of academic writing with the "Code Entity Space" by mapping PDF content and LaTeX strings to structured JSON schemas and quantitative metrics.

**Autorater System Flow**

```mermaid
graph TD
    subgraph "Input Space"
        PDF["final_paper.pdf"]
        TEX["final_paper.tex"]
    end

    subgraph "Evaluation Entities (Code)"
        AR["agent_review.py"]
        LRQ["lit_review_quality.py"]
        CF1["citation_f1.py"]
        SXS["sxs_paper_quality.py"]
    end

    subgraph "External Knowledge"
        S2["Semantic Scholar API"]
        LLM["Gemini / OpenAI"]
    end

    PDF --> AR
    PDF --> LRQ
    PDF --> SXS
    TEX --> CF1
    
    AR -- "Ensemble Reviews" --> LLM
    LRQ -- "Multimodal Analysis" --> LLM
    CF1 -- "ID Resolution" --> S2
    CF1 -- "Priority Scoring" --> LLM
    SXS -- "Head-to-Head" --> LLM

    subgraph "Output Space"
        JSON["Evaluation JSONs"]
        Metrics["F1 / Scores / Rankings"]
    end

    AR --> JSON
    LRQ --> JSON
    CF1 --> Metrics
    SXS --> JSON
```

Sources: [autoraters/agent_review.py:15-30](), [autoraters/lit_review_quality.py:24-49](), [autoraters/citation_f1.py:74-89]()

---

### AgentReview: Simulated Peer Review

The `agent_review.py` module implements a simulated peer-review process based on the AgentReview framework. It constructs specialized reviewer personas (defined by `is_knowledgeable`, `is_responsible`, and `is_benign` flags) to scrutinize papers [autoraters/agent_review.py:44-70](). 

The system typically generates an ensemble of reviews (defaulting to 3) and uses a meta-reviewer to aggregate these into a final decision and set of scores [autoraters/agent_review.py:112-135](). Scores are mapped to a 1-10 scale based on specific rubrics that describe the paper's impact and contribution [autoraters/agent_review.py:23-39]().

For details, see [AgentReview: Simulated Peer Review](#4.1).

Sources: [autoraters/agent_review.py:23-135]()

---

### Literature Review Quality Rater

The `lit_review_quality.py` evaluator focuses specifically on the "Related Work" and "Introduction" sections of the generated paper. It uses the `call_llm_with_pdf` utility to analyze the visual and textual content of the paper [autoraters/lit_review_quality.py:77-83]().

The evaluation is structured around a Pydantic schema, `PaperReview`, which captures scores for clarity, technical depth, connectivity, and presentation [autoraters/lit_review_quality.py:39-49](). It also incorporates an `avg_citation_count` parameter (default 58) to penalize papers that fall significantly below typical citation density [autoraters/lit_review_quality.py:57-61]().

For details, see [Literature Review Quality Rater](#4.2).

Sources: [autoraters/lit_review_quality.py:32-85]()

---

### Citation F1 Evaluator

The `citation_f1.py` module provides a quantitative metric for citation accuracy and relevance. It operates in two stages:
1.  **Priority Classification**: An LLM categorizes every reference in the paper as **P0 (Must-Have)** or **P1 (Good-To-Have)** based on their role (e.g., baselines vs. general background) [autoraters/citation_f1.py:43-71]().
2.  **Resolution & Scoring**: The `ReferenceF1V1Evaluator` class resolves these citations to unique Semantic Scholar IDs and calculates Precision, Recall, and F1 scores against a ground-truth set of papers [autoraters/citation_f1.py:74-140]().

The evaluator uses `joblib` and `ThreadPoolExecutor` for parallel processing of citation strings and API queries [autoraters/citation_f1.py:22-31]().

For details, see [Citation F1 Evaluator](#4.3).

Sources: [autoraters/citation_f1.py:43-168]()

---

### Side-by-Side (SxS) Quality Comparison

The SxS tools (`sxs_paper_quality.py` and `sxs_lit_review_quality.py`) facilitate direct head-to-head comparisons between two different paper versions. This is used to evaluate the impact of different prompts, models, or pipeline stages.

**SxS Code Entity Association**

```mermaid
graph LR
    subgraph "Code Entity Space"
        SXS_P["sxs_paper_quality.py"]
        SXS_L["sxs_lit_review_quality.py"]
        PDF_U["pdf_to_grid_images"]
    end

    subgraph "Logic Flow"
        SXS_P --> PDF_U
        PDF_U -->|"Grid Images"| LLM_M["Multimodal LLM"]
        LLM_M -->|"A vs B"| Winner["Result Aggregation"]
    end
```

The system converts PDF pages into grid images so the LLM can assess formatting, figure placement, and visual density alongside the text. It uses specialized `sxs_quality_prompts` to guide the model in selecting a "winner" based on technical rigor and presentation.

For details, see [Side-by-Side (SxS) Quality Comparison](#4.4).

Sources: [autoraters/lit_review_quality.py:19-27](), [utils/pdf_utils.py:1-30]() (referenced via import logic)

---

### Child Pages
- [AgentReview: Simulated Peer Review](#4.1)
- [Literature Review Quality Rater](#4.2)
- [Citation F1 Evaluator](#4.3)
- [Side-by-Side (SxS) Quality Comparison](#4.4)

---

