<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [analyze-patterns.mjs](analyze-patterns.mjs)
- [batch/batch-prompt.md](batch/batch-prompt.md)
- [build-cv-html.mjs](build-cv-html.mjs)
- [build-cv-latex.mjs](build-cv-latex.mjs)
- [dedup-tracker.mjs](dedup-tracker.mjs)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [docs/SUPPORTED_JOB_BOARDS.md](docs/SUPPORTED_JOB_BOARDS.md)
- [merge-tracker.mjs](merge-tracker.mjs)
- [modes/_shared.md](modes/_shared.md)
- [modes/apply.md](modes/apply.md)
- [modes/auto-pipeline.md](modes/auto-pipeline.md)
- [modes/followup.md](modes/followup.md)
- [modes/oferta.md](modes/oferta.md)
- [modes/patterns.md](modes/patterns.md)
- [modes/pdf.md](modes/pdf.md)
- [modes/pipeline.md](modes/pipeline.md)
- [modes/scan.md](modes/scan.md)
- [modes/tracker.md](modes/tracker.md)
- [modes/training.md](modes/training.md)
- [normalize-statuses.mjs](normalize-statuses.mjs)
- [providers/echojobs.mjs](providers/echojobs.mjs)
- [providers/gem.mjs](providers/gem.mjs)
- [providers/getonbrd.mjs](providers/getonbrd.mjs)
- [providers/glints.mjs](providers/glints.mjs)
- [providers/jobstreet.mjs](providers/jobstreet.mjs)
- [scan.mjs](scan.mjs)
- [templates/cv-template.html](templates/cv-template.html)
- [templates/cv-template.zh-minimal.html](templates/cv-template.zh-minimal.html)
- [templates/portals.example.yml](templates/portals.example.yml)
- [templates/resume-template.html](templates/resume-template.html)
- [templates/states.yml](templates/states.yml)
- [test-all.mjs](test-all.mjs)
- [tests/analyze-patterns-cli-flags.test.mjs](tests/analyze-patterns-cli-flags.test.mjs)
- [tests/analyze-patterns-outcomes.test.mjs](tests/analyze-patterns-outcomes.test.mjs)
- [tests/board-title-entities.test.mjs](tests/board-title-entities.test.mjs)
- [tests/cv-dollar-pattern.test.mjs](tests/cv-dollar-pattern.test.mjs)
- [tests/cv-latex-bullet-bold.test.mjs](tests/cv-latex-bullet-bold.test.mjs)
- [tests/empty-tracker-exit-code.test.mjs](tests/empty-tracker-exit-code.test.mjs)
- [tests/pipeline-output-format-parity.test.mjs](tests/pipeline-output-format-parity.test.mjs)
- [tests/prompt-parity.test.mjs](tests/prompt-parity.test.mjs)
- [tests/providers/echojobs.test.mjs](tests/providers/echojobs.test.mjs)
- [tests/providers/gem.test.mjs](tests/providers/gem.test.mjs)
- [tests/providers/getonbrd.test.mjs](tests/providers/getonbrd.test.mjs)
- [tests/providers/jobstreet.test.mjs](tests/providers/jobstreet.test.mjs)
- [tests/states-alias-coverage.test.mjs](tests/states-alias-coverage.test.mjs)
- [tests/system-layer-under-data-root.test.mjs](tests/system-layer-under-data-root.test.mjs)
- [tests/theme-style.test.mjs](tests/theme-style.test.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [tests/verifiers-plugin-providers.test.mjs](tests/verifiers-plugin-providers.test.mjs)
- [tests/verify-portals-help-flag.test.mjs](tests/verify-portals-help-flag.test.mjs)
- [tests/zh-minimal-template.test.mjs](tests/zh-minimal-template.test.mjs)
- [tests/zh-minimal-theme.test.mjs](tests/zh-minimal-theme.test.mjs)
- [tracker-parse.mjs](tracker-parse.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)
- [verify-pipeline.mjs](verify-pipeline.mjs)
- [verify-portals.mjs](verify-portals.mjs)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the **career-ops** system. It serves as a technical reference for engineers to understand the implementation details and data flow associated with specific jargon.

---

## A-H Framework
The core evaluation methodology used to assess job descriptions (JDs). Instead of a simple keyword match, the system performs a holistic assessment across seven blocks (A-G), culminating in a final score and action plan (H).

| Block | Name | Description |
| :--- | :--- | :--- |
| **A** | Role Summary | High-level archetype and role essence. |
| **B** | CV Match | Two-pass evaluation of candidate fit against requirements. |
| **C** | Level Strategy | Assessment of seniority and career progression alignment. |
| **D** | Comp Research | Analysis of compensation data (if available). |
| **E** | Customization | Specific plan for tailoring the CV/Cover Letter. |
| **F** | STAR+R Stories | Selection of relevant behavioral stories for this specific role. |
| **G** | Legitimacy | Detection of "ghost jobs" or low-trust postings. |
| **H** | Action Draft | Drafted only for high-scoring roles (4.5+). |

*   **Implementation:** Defined primarily in the system prompt templates for evaluation modes [modes/oferta.md:1-105]().
*   **Sources:** [README.md:103-105](), [modes/oferta.md:1-156]()

---

## Archetype
A predefined role profile (e.g., "Staff Software Engineer," "Head of Applied AI") used to guide the evaluation and tailoring process. Archetypes help the system understand the user's target roles and align generated content accordingly.

*   **Implementation:** Archetypes are typically defined in `modes/_profile.md` or `config/profile.yml` as part of the user's personalization.
*   **Sources:** [AGENTS.md:13]()

---

## ATS Slug
A unique identifier for an Applicant Tracking System (ATS) instance, often derived from its URL (e.g., `greenhouse.io/company-name`). These slugs are used by providers to interact with specific ATS instances.

*   **Implementation:** Used by `verify-portals.mjs` to confirm ATS endpoints [docs/SCRIPTS.md:45](). `fix-slugs.mjs` can write suggested fixes back to `portals.yml` [docs/SCRIPTS.md:46]().
*   **Sources:** [docs/SCRIPTS.md:45-46]()

---

## Canonical Status
A standardized set of states for job applications (e.g., `Applied`, `Interview`, `Rejected`). These statuses are defined in `templates/states.yml` and enforced across the system to maintain data integrity in `applications.md`.

*   **Implementation:** `normalize-statuses.mjs` fixes non-canonical statuses [docs/SCRIPTS.md:12](). `verify-pipeline.mjs` validates `applications.md` against these statuses [docs/SCRIPTS.md:76]().
*   **Sources:** [templates/states.yml](), [docs/SCRIPTS.md:12](), [docs/SCRIPTS.md:76]()

---

## Data Contract
The strict boundary between **System Layer** files (managed by the project) and **User Layer** files (owned by the candidate). This ensures that running `update-system.mjs` never overwrites personal data like `cv.md` or `applications.md`.

### System vs. User Layer Mapping

```mermaid
graph TD
    subgraph "User Layer (Data Root)"
        A["cv.md"]
        B["config/profile.yml"]
        C["data/applications.md"]
        D["reports/*.md"]
        E["portals.yml"]
        F["modes/_profile.md"]
        G["modes/_custom.md"]
        H["data/scan-history.tsv"]
    end

    subgraph "System Layer (Code Root)"
        I["update-system.mjs"]
        J["modes/_shared.md"]
        K["providers/*.mjs"]
        L["dashboard/"]
        M["*.mjs scripts"]
        N["templates/"]
    end

    I -- "Updates Only" --> J
    I -- "Updates Only" --> K
    I -- "Updates Only" --> L
    I -- "Updates Only" --> M
    I -- "Updates Only" --> N
    I -. "NEVER Touches" .-> A
    I -. "NEVER Touches" .-> B
    I -. "NEVER Touches" .-> C
    I -. "NEVER Touches" .-> D
    I -. "NEVER Touches" .-> E
    I -. "NEVER Touches" .-> F
    I -. "NEVER Touches" .-> G
    I -. "NEVER Touches" .-> H
```

*   **Implementation:** Enforced by `update-system.mjs` via the `SYSTEM_PATHS` allowlist [update-system.mjs:128-156]() and gitignored patterns in `.gitignore` [ .gitignore:1-80](). The full list is in `DATA_CONTRACT.md` [DATA_CONTRACT.md:1-50]().
*   **Sources:** [AGENTS.md:9-16](), [update-system.mjs:1-21](), [.gitignore:1-80](), [DATA_CONTRACT.md:1-50]()

---

## Fact Gate
A mechanism to verify factual claims, especially those related to a candidate's CV or experience. It prevents the system from "hallucinating" or misrepresenting information.

*   **Implementation:** `verify-cv-facts.mjs` acts as a fact gate, checking `cv.md` against an allowlist and forbidden phrases in `config/cv-facts.json`.
*   **Sources:** [DATA_CONTRACT.md:12]()

---

## Ghost Job
A job posting that is technically "live" but likely inactive, stale, or used for resume harvesting rather than active hiring. The system detects these in **Block G** of the evaluation and via `detect-reposts.mjs`.

*   **Implementation:** Checked during evaluation in `modes/oferta.md` and flagged by `detect-reposts.mjs` [docs/SCRIPTS.md:45]().
*   **Sources:** [README.md:103-105](), [docs/SCRIPTS.md:45]()

---

## Liveness
The status of a job URL. A "live" URL points to an active recruitment page; a "dead" URL returns a 404, 410, or contains DOM markers indicating the position is filled.

*   **Implementation:** Handled by `check-liveness.mjs` and the `--verify` flag in `scan.mjs` [scan.mjs:27-30](). It uses Playwright to detect DOM-based expiration markers [docs/SCRIPTS.md:27-28]().
*   **Sources:** [scan.mjs:27-30](), [docs/SCRIPTS.md:27-28]()

---

## Pipeline Lock
A mechanism to prevent race conditions and ensure data integrity when multiple processes or scripts try to modify shared pipeline files (e.g., `pipeline.md`, `applications.md`).

*   **Implementation:** Managed by `pipeline-lock.mjs` and used by `scan.mjs` [scan.mjs:70]() and `merge-tracker.mjs` [merge-tracker.mjs:70]().
*   **Sources:** [scan.mjs:70](), [merge-tracker.mjs:70]()

---

## Portal Scanner
The zero-token discovery engine that finds new job listings without consuming LLM API credits. It uses a 4-level strategy: Local Parsers, Playwright, HTTP APIs, and Web Search.

### Scan Data Flow

```mermaid
graph TD
    U[User (portals.yml)] --> S[scan.mjs]
    S --> R[providers/_registry.mjs]
    R --> P[Provider (e.g., ashby.mjs)]
    P --> S
    S --> H[data/scan-history.tsv]
    H --> S: Deduplication (SimHash)
    S --> F[Title/Location Filters]
    F --> O[data/pipeline.md (atomicWriteFile)]

    subgraph "Provider Types"
        PL[Local Parser]
        PW[Playwright]
        HTTP[HTTP JSON (WebFetch)]
        WS[WebSearch]
    end

    P --> PL
    P --> PW
    P --> HTTP
    P --> WS
```

*   **Key Files:** `scan.mjs` [scan.mjs:1-145](), `providers/_registry.mjs` [scan.mjs:63](), `templates/portals.example.yml` [templates/portals.example.yml:1-146]().
*   **Sources:** [scan.mjs:1-145](), [templates/portals.example.yml:1-23]()

---

## Provider
A module located in the `providers/` directory responsible for fetching job postings from a specific job board or ATS. Each provider implements a common interface (`_types.js`) and handles the specifics of interacting with its target source (e.g., API calls, HTML parsing).

*   **Implementation:** Providers export a default object with `id`, `detect`, and `fetch` methods [scan.mjs:7-11](). Shared helpers are prefixed with `_` [scan.mjs:13]().
*   **Sources:** [scan.mjs:7-13](), [docs/SUPPORTED_JOB_BOARDS.md:1-26]()

---

## Provenance (Story Bank)
The audit trail for quantified claims (metrics, dates, scale) in a candidate's experience. The system distinguishes between **Primary** (User-authored) and **Derived** (AI-generated or accumulated) facts to prevent "hallucination drift" where AI-invented numbers in one interview prep doc become "facts" in the next.

*   **Categories:**
    *   `cv.md`: Ground truth.
    *   `derived-unverified`: Phrasing suggested by AI but not yet confirmed by the user.
    *   `user-cannot-confirm`: Explicitly marked as non-quantifiable texture.
*   **Implementation:** Managed via `story-provenance-check.mjs` [AGENTS.md:43-45]().
*   **Sources:** [AGENTS.md:29-52]()

---

## SimHash Dedup
A technique using SimHash (Similarity Hashing) to detect near-duplicate job postings. This helps prevent the system from re-adding jobs that have been slightly altered or reposted.

*   **Implementation:** `fingerprint-core.mjs` provides `fingerprintText` and `findCrossListings` [scan.mjs:66](). The SimHash fingerprint is stored in `data/scan-history.tsv` [DATA_CONTRACT.md:35]().
*   **Sources:** [scan.mjs:66](), [DATA_CONTRACT.md:35]()

---

## Spend Tier
A classification of LLM models (e.g., economy, standard, premium) that allows the system to route requests to different models based on cost and performance requirements. This enables cost-effective use of AI.

*   **Implementation:** Not directly visible in the provided files, but implied by the AI-agnostic design and cost management strategies mentioned in the overall project description.
*   **Sources:** [README.md:105]()

---

## Tracker
The `data/applications.md` file, which acts as the flat-file database for all job applications. It uses a pipe-delimited Markdown table format. The system often generates a `tracker.db` (SQLite) as a high-performance index for the TUI and Web dashboards.

*   **Canonical Statuses:** `Evaluated`, `Applied`, `Responded`, `Interview`, `Offer`, `Hired`, `Rejected`, `Discarded`, `SKIP` [merge-tracker.mjs:141]().
*   **Implementation:** `merge-tracker.mjs` [merge-tracker.mjs:1-72]() handles ingesting new evaluations, while `tracker.mjs` manages the SQLite index [docs/SCRIPTS.md:33]().
*   **Sources:** [merge-tracker.mjs:1-144](), [docs/SCRIPTS.md:33](), [.gitignore:107-127]()

---

## Zero-Token Scanner
Refers to operations that do not require an LLM (Large Language Model) call, thus costing zero API tokens. Discovery (scanning), status normalization, and basic filtering are all zero-token by design.

*   **Implementation:** `scan.mjs` is explicitly documented as a "Zero-token portal scanner" [scan.mjs:4-21]().
*   **Sources:** [scan.mjs:4-21](), [README.md:105]()