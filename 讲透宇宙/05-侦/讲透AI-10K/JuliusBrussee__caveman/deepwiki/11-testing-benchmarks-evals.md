<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 11 Testing, Benchmarks & Evals · fetched 2026-11-19 -->

# Testing, Benchmarks & Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)
- [evals/llm_run.py](evals/llm_run.py)
- [evals/measure.py](evals/measure.py)
- [evals/prompts/en.txt](evals/prompts/en.txt)
- [evals/prompts/es.txt](evals/prompts/es.txt)
- [evals/prompts/fidelity.json](evals/prompts/fidelity.json)
- [evals/prompts/fr.txt](evals/prompts/fr.txt)
- [evals/prompts/pt.txt](evals/prompts/pt.txt)
- [evals/reminder_run.py](evals/reminder_run.py)
- [evals/score_fidelity.py](evals/score_fidelity.py)
- [evals/snapshot_contract.py](evals/snapshot_contract.py)
- [evals/snapshots/reminder.json](evals/snapshots/reminder.json)
- [evals/snapshots/results.json](evals/snapshots/results.json)
- [src/hooks/caveman-activate.js](src/hooks/caveman-activate.js)
- [src/hooks/caveman-config.js](src/hooks/caveman-config.js)
- [src/hooks/caveman-mode-tracker.js](src/hooks/caveman-mode-tracker.js)
- [src/hooks/checksums.sha256](src/hooks/checksums.sha256)
- [tests/hooks/statusline-nudge.test.mjs](tests/hooks/statusline-nudge.test.mjs)
- [tests/test_eval_fidelity.py](tests/test_eval_fidelity.py)
- [tests/test_eval_llm_run.py](tests/test_eval_llm_run.py)
- [tests/test_eval_measure.py](tests/test_eval_measure.py)
- [tests/test_eval_snapshot_contract.py](tests/test_eval_snapshot_contract.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_mode_tracker.py](tests/test_mode_tracker.py)
- [tests/test_mode_tracker_ruleset.js](tests/test_mode_tracker_ruleset.js)
- [tests/test_repo_local_config.js](tests/test_repo_local_config.js)
- [tests/test_symlink_flag.js](tests/test_symlink_flag.js)
- [tests/verify_repo.py](tests/verify_repo.py)

</details>



Overview of the multi-language test and measurement stack: Python verification, JS runtime tests, Go suites, offline evals and live benchmarks.

The caveman project employs a multi-layered testing, measurement, and benchmarking strategy to ensure the integrity of its token compression engine, the reliability of its multi-platform installers, the accuracy of its offline evaluations, and the honesty of its performance numbers. The stack spans Python-based verification and eval harnesses, JavaScript runtime and hook tests, Go suites, and structured benchmark pipelines.

### System Integration Map

The following diagram illustrates how the testing and evaluation infrastructure bridges natural language definitions (such as prompt style specs and test prompts) with the executable code entities and harness scripts across the monorepo.

**Testing & Evaluation Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SKILL["SKILL.md & prompt files (evals/prompts/*.txt)"]
        DOCS["README.md / CLAUDE.md docs audits"]
    end

    subgraph "Code Entity Space"
        VR["tests/verify_repo.py"]
        LLM["evals/llm_run.py"]
        MEAS["evals/measure.py"]
        HOOK["tests/test_hooks.py"]
    end

    subgraph "Target Entities"
        SNAPSHOT["evals/snapshots/results.json"]
        HOOKS["src/hooks/*.js"]
        CLI_TESTS["packages/cli/tests/*.runtime.mjs"]
    end

    VR -- "validates sync & docs" --> SKILL
    VR -- "audits README" --> DOCS
    LLM -- "generates" --> SNAPSHOT
    MEAS -- "reads & counts" --> SNAPSHOT
    HOOK -- "simulates SessionStart" --> HOOKS
```
Sources: [tests/verify_repo.py:27-159](), [evals/llm_run.py:3-43](), [evals/measure.py:1-23](), [tests/test_hooks.py:17-46]()

---

## 11.1 Test Suites & Repository Verification

`tests/verify_repo.py` acts as the primary repository gatekeeper [tests/verify_repo.py:1-46](). It ensures that single-source-of-truth models are maintained, frontmatter specifications are valid, and documentation matches all shipped skills in `skills/*/SKILL.md` [tests/verify_repo.py:87-159]().

The suite also includes comprehensive JavaScript/Node runtime tests (`packages/cli/tests/*.runtime.mjs`) and hook test suites (`tests/test_hooks.py`) that validate session activation, shell quoting resilience, and settings injection across POSIX and Windows environments [tests/hooks/checksums.sha256:1-11](), [tests/test_hooks.py:11-46](), [tests/hooks/statusline-nudge.test.mjs:1-76]().

For details, see [Test Suites & Repository Verification](#11.1).

Sources: [tests/verify_repo.py:1-194](), [tests/test_hooks.py:1-174](), [tests/hooks/statusline-nudge.test.mjs:1-151]()

---

## 11.2 Eval Harness

The evaluation harness in `evals/` measures real token compression of caveman response styles and workflow skills [evals/README.md:1-28](). It executes a three-arm design comparing baseline runs, terse control prompts (`Answer concisely.`), and skill-injected prompts [evals/README.md:9-22]().

Key components include:
*   `llm_run.py`: Executes isolated `claude -p` runs across prompt sets (`evals/prompts/en.txt`, `pt.txt`, `fr.txt`, `es.txt`, or `fidelity.json`), capturing model output and usage metadata into snapshot files (`evals/snapshots/results.json`) [evals/README.md:40-83](), [evals/llm_run.py:34-53]().
*   `measure.py`: Reads snapshots, tokenizes outputs using `tiktoken` (`o200k_base`), and outputs detailed statistical breakdown tables (median, mean, min, max, stdev) [evals/README.md:68-73](), [evals/measure.py:1-64]().
*   `snapshot_contract.py` & `score_fidelity.py`: Validate schema completeness and correctness constraints [evals/README.md:74-79]().

For details, see [Eval Harness](#11.2).

Sources: [evals/README.md:1-161](), [evals/llm_run.py:1-53](), [evals/measure.py:1-64]()

---

## 11.3 Benchmarks & Honest Numbers

The benchmarking framework (`benchmarks/`) governs live performance measurements, prompt category analysis, and reporting standards under the strict `HONEST-NUMBERS` policy. It measures structural engine compression vs. skill-layer compression without inflating control deltas.

For details, see [Benchmarks & Honest Numbers](#11.3).

Sources: [evals/README.md:17-22]()

---

