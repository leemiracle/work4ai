<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 11 Testing and Quality Assurance · fetched 2026-11-13 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTER_GUIDE.md](docs/TESTER_GUIDE.md)
- [docs/TESTER_GUIDE_CN.md](docs/TESTER_GUIDE_CN.md)
- [docs/TESTER_GUIDE_JA.md](docs/TESTER_GUIDE_JA.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_rc_checkpoint.py](tests/test_rc_checkpoint.py)

</details>



This page provides comprehensive guidance for testers evaluating the AutoResearchClaw pipeline. It covers environment setup, execution procedures, output evaluation criteria, and systematic quality assessment. For detailed instructions on submitting structured feedback reports, see [Feedback Reporting](#11.1). For benchmarking against standardized scientific topics, see [ARC-Bench Evaluation Framework](#11.2).

## Purpose and Scope

Testing AutoResearchClaw requires domain expertise to assess whether the automatically generated research outputs meet academic standards. Testers evaluate:

- **Scientific correctness**: Technical soundness of experiments, methods, and results.
- **Code quality**: Executability, use of real datasets, and implementation fidelity.
- **Writing quality**: Adherence to conference publication standards.
- **Pipeline robustness**: Success rate across the 23 stages for diverse topics.

Sources: [docs/TESTER_GUIDE.md:21-28]()

---

## Testing Prerequisites

### Hardware and Software Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| OS | macOS / Linux / WSL2 | Linux (Ubuntu 22.04+) |
| Python | 3.11+ | 3.11 or 3.12 |
| Disk | 500 MB | 2 GB+ |
| RAM | 8 GB | 16 GB+ |
| GPU | Not required (sandbox) | NVIDIA GPU + CUDA 12.x (docker) |
| LLM API | **Required** | OpenAI or Anthropic |

### LLM Model Selection

Pipeline quality is highly sensitive to the model used. [docs/TESTER_GUIDE.md:59-67]() strongly recommends top-tier models to avoid weak output in code generation and reasoning.

| Provider | Recommended Model | Fallback Models |
|----------|------------------|-----------------|
| **OpenAI** | **GPT-5.4** (best) | GPT-5.1, GPT-4.1 |
| **Anthropic** | **Claude Opus 4.6** (best) | Claude Sonnet 4.6 |

Sources: [docs/TESTER_GUIDE.md:43-67]()

---

## Installation and Configuration

### Manual Installation

```bash
git clone https://github.com/aiming-lab/AutoResearchClaw.git
cd AutoResearchClaw
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Configuration Setup

Testers must configure `config.arc.yaml` [docs/TESTER_GUIDE.md:137-179](). Key fields include:

- `project.mode`: Set to `"full-auto"` for autonomous runs.
- `research.topic`: A 1-2 sentence description of the idea.
- `llm.primary_model`: Specify the strongest available model (e.g., `gpt-5.4`).
- `experiment.mode`: Choose `sandbox` (local) or `docker` (isolated/GPU).

Sources: [docs/TESTER_GUIDE.md:112-179]()

---

## Running Test Pipelines

### Execution Commands

To run a test with automatic gate approval:
```bash
researchclaw run --config config.arc.yaml --auto-approve
```

To override the topic via CLI:
```bash
researchclaw run --config config.arc.yaml --topic "Your Topic Here" --auto-approve
```

### Checkpoint and Recovery
If a run is interrupted, use the `--resume` flag to continue from the last successful stage [docs/TESTER_GUIDE.md:244](). The system uses `read_checkpoint` and `resume_from_checkpoint` to determine the starting point [tests/test_rc_checkpoint.py:15-16]().

Sources: [docs/TESTER_GUIDE.md:198-246](), [tests/test_rc_checkpoint.py:15-16]()

---

## Testing Workflow

### High-Level Testing Process
The following diagram maps the logical testing steps to the CLI and artifact structure.

```mermaid
graph TB
    Setup["Setup: Clone & Install<br/>researchclaw CLI"]
    Config["Configure RCConfig<br/>Topic & LLM Settings"]
    Execute["Execute Pipeline<br/>researchclaw run --auto-approve"]
    Monitor["Monitor 23 Stages<br/>(30 min - 4 hours)"]
    Inspect["Inspect Deliverables<br/>artifacts/rc-*/deliverables/"]
    Assess["Quality Assessment<br/>Scientific & Technical Review"]
    Feedback["Submit Feedback<br/>(See Page 11.1)"]

    Setup --> Config
    Config --> Execute
    Execute --> Monitor
    Monitor --> Inspect
    Inspect --> Assess
    Assess --> Feedback
```

Sources: [docs/TESTER_GUIDE.md:198-246](), [docs/TESTER_GUIDE.md:306-310]()

---

## Output Inspection and Evaluation

### Deliverables Manifest
Final outputs are stored in the `deliverables/` subdirectory of the artifact folder [docs/TESTER_GUIDE_CN.md:251-264]().

| File | Content |
|------|---------|
| `paper_final.md` | Final Markdown paper (5k-6.5k words). |
| `paper.tex` | LaTeX source for conference submission. |
| `references.bib` | Verified BibTeX citations. |
| `code/main.py` | Auto-generated experiment code. |
| `charts/` | Visualization PNGs. |
| `manifest.json` | Metadata and file list. |

### Evaluation Criteria
Testers should verify the following [docs/TESTER_GUIDE_CN.md:266-291]():
1. **Consistency**: Does the paper describe the same method implemented in `code/main.py`?
2. **Data Integrity**: Does the code use real datasets or just `numpy.random`?
3. **Scientific Validity**: Are the results meaningful (not `NaN` or all zeros)?
4. **Citation Accuracy**: Are the papers in `references.bib` real and relevant?

Sources: [docs/TESTER_GUIDE_CN.md:251-291]()

---

## Automated Quality Assessment (Stage 20)

Stage 20 (`Stage.QUALITY_GATE`) generates an automated review [docs/TESTER_GUIDE_CN.md:294-302](). Testers should compare their manual review with the findings in `stage-20/quality_report.json`:

- `score_1_to_10`: Overall quality score.
- `verdict`: Recommendation (Accept/Reject).
- `strengths`/`weaknesses`: Specific technical points.

Sources: [docs/TESTER_GUIDE_CN.md:294-302](), [tests/test_rc_checkpoint.py:18-23]()

---

## Bug Categorization and Analysis

Testers are encouraged to categorize issues found during runs.

### Standard Bug Categories
- **🔴 CRITICAL**: Pipeline crashes, hallucinated hardware/results, or unrunnable code.
- **🟠 HIGH**: Contradictions between paper sections, missing numeric stability like `NaN/Inf`.
- **🟡 MEDIUM**: Formatting issues, missing citations, or UX friction.

### Bug Analysis Workflow
Analysts use the following logic to bridge reported issues with the internal codebase.

```mermaid
graph TD
    Issue["Detected Issue<br/>(Bug/Requirement/UX)"]
    Verify["Verify in Code<br/>researchclaw/pipeline/runner.py"]
    CheckVersion["Check Version<br/>(Is it already fixed in main?)"]
    RootCause["Identify Root Cause<br/>(e.g., stage sequence error)"]
    Report["Document in Feedback<br/>(See Page 11.1)"]

    Issue --> Verify
    Verify --> CheckVersion
    CheckVersion --> RootCause
    RootCause --> Report
```

**Note**: Testers often use older versions. Analysts must verify if a reported bug still exists in the current `main` branch by checking the `git log` [docs/TESTER_GUIDE.md:85-87]().

Sources: [docs/TESTER_GUIDE.md:85-87](), [researchclaw/pipeline/runner.py:11-17]()

---

## Testing Utilities

### Unit Tests
The codebase includes a suite of unit tests that testers can run to verify environment integrity:
- `tests/test_rc_checkpoint.py`: Validates the checkpointing system including `_write_checkpoint` and `_collect_content_metrics` [tests/test_rc_checkpoint.py:27-155]().
- `tests/conftest.py`: Contains shared pytest fixtures [tests/conftest.py:1-2]().

### Content Metrics
The pipeline automatically collects metrics to detect degradation, such as the `template_ratio` (to check for LLM boilerplate) and `citation_verify_score` [tests/test_rc_checkpoint.py:83-155]().

Sources: [tests/test_rc_checkpoint.py:27-155](), [tests/conftest.py:1-2]()

---

