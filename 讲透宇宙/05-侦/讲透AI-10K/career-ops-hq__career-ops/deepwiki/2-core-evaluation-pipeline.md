<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 2 Core Evaluation Pipeline · fetched 2026-11-19 -->

# Core Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze-patterns.mjs](analyze-patterns.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)

</details>



The Core Evaluation Pipeline is the engine of `career-ops`, transforming raw job descriptions (JDs) or URLs into structured decision intelligence. It moves beyond simple keyword matching to perform a holistic assessment of a role against the candidate's specific profile, career trajectory, work authorization, and corporate blacklist preferences.

The pipeline is designed to be **AI-agnostic** and **human-in-the-loop**, ensuring that while automated workflows and language models handle the heavy lifting of analysis, scoring, and document tailoring, the final decision to apply remains strictly under user control.

For deep technical details on individual blocks, batch processing, standalone runners, or calibration sets, refer to the child pages linked throughout this overview.

### Pipeline Architecture

The following diagram illustrates the end-to-end evaluation flow from initial discovery or manual ingestion through gating checks, AI evaluation, and persistence.

**End-to-End Evaluation Workflow**

```mermaid
graph TD
    subgraph "Ingestion Layer"
        A["scan.mjs / Manual URL"] --> B["Liveness Gate (modes/oferta.md)"]
        B -- "Live" --> C["Blacklist Gate (data/blacklist.md)"]
        B -- "Dead" --> D["Stop / Mark Inactive"]
    end

    subgraph "AI Evaluation (oferta mode)"
        C --> E["Step 0: Archetype Detection (modes/oferta.md)"]
        E --> F["Block A: Role Summary & Work Auth"]
        F --> G["Block B: CV Match (Two-Pass)"]
        G --> H["Blocks C-G: Strategy & Legitimacy"]
        H --> I["Block H: Customization (Score >= 4.5)"]
    end

    subgraph "Persistence & Output"
        I --> J["reports/*.md"]
        I --> K["data/applications.md"]
        I --> L["Tailored PDF / CV Generation"]
    end

    [modes/oferta.md:7-27]()
    [modes/auto-pipeline.md:5-68]()
    [batch/batch-prompt.md:85-106]()
    
    Sources: [modes/oferta.md](), [modes/auto-pipeline.md](), [batch/batch-prompt.md]()
```

### Subsystems and Child Pages

#### 1. Job Evaluation: The A-H Framework (`oferta` mode)
The core analytical workflow is defined in `modes/oferta.md` and executed via `modes/auto-pipeline.md`. It enforces strict preflight gates (liveness check for URLs and company blacklist checks against `data/blacklist.md`), archetype classification, a two-pass CV matching rule, 1-5 dimensional scoring, ghost-job detection, and work-authorization checks.

For details, see [Job Evaluation: The A-H Framework (oferta mode)](#2.1).

**Sources:** [modes/oferta.md:1-87](), [modes/auto-pipeline.md:1-68]()

#### 2. Batch Processing
For processing large volumes of job leads efficiently, the repository provides headless batch workers governed by `batch/batch-runner.sh` and `batch/batch-prompt.md`. This subsystem reads state from TSV files, runs parallel model inferences, and synchronizes updates using `reconcile-pipeline.mjs`.

For details, see [Batch Processing](#2.2).

**Sources:** [batch/batch-prompt.md:1-121]()

#### 3. Standalone AI Evaluators
To support environments outside of rich terminal interfaces, standalone headless evaluation scripts (`gemini-eval.mjs`, `ollama-eval.mjs`, `openai-eval.mjs`, `openrouter-runner.mjs`) execute single-item runs while maintaining the strict `SCORE_SUMMARY` reporting contract and token usage tracking.

For details, see [Standalone AI Evaluators](#2.3).

**Sources:** [modes/_shared.md:51-71]()

#### 4. Golden-Set Evaluation & Model Calibration
To maintain scoring stability and calibrate model judgment against real-world friction, the system utilizes the `evals/` test harness containing labeled synthetic JDs, fixture replays in CI, and the `calibrate.mjs` advisory report generator.

For details, see [Golden-Set Evaluation & Model Calibration](#2.4).

**Sources:** [analyze-patterns.mjs:1-24]()

### Data Entity Mapping & Feedback Loops

This diagram bridges natural language specifications with code entities, detailing how evaluation reports, tracker logs, and pattern detectors interact to form a closed-loop system.

**Pipeline Feedback and Data Flow**

```mermaid
graph LR
    subgraph "Natural Language & Config"
        CM["modes/_shared.md"]
        CP["config/profile.yml"]
        CV["cv.md"]
    end

    subgraph "Execution Scripts"
        OP["modes/oferta.md"]
        AP["analyze-patterns.mjs"]
        FP["followup-cadence.mjs"]
    end

    subgraph "Storage & Ledger"
        REP["reports/*.md"]
        APP["data/applications.md"]
        LOG["data/status-log.tsv"]
    end

    CM --> OP
    CP --> OP
    CV --> OP
    OP --> REP
    REP --> AP
    APP --> AP
    APP --> FP
    LOG --> AP

    [analyze-patterns.mjs:1-30]()
    [modes/_shared.md:11-35]()
    [modes/patterns.md:1-25]()
    
    Sources: [analyze-patterns.mjs](), [modes/_shared.md](), [modes/patterns.md]()
```

The pipeline concludes with downstream feedback loops implemented by scripts like `analyze-patterns.mjs` and `followup-cadence.mjs`. These scripts parse `data/applications.md` and linked reports in `reports/` to detect systemic rejection patterns, channel effectiveness across ATS vendors, and tech-stack gaps [analyze-patterns.mjs:1-54]().

**Sources:** [analyze-patterns.mjs:1-54](), [modes/patterns.md:1-54](), [modes/followup.md:1-40]()

---

