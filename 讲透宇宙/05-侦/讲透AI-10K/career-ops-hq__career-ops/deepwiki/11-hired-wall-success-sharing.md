<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 11 Hired Wall & Success Sharing · fetched 2026-11-19 -->

# Hired Wall & Success Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/i-got-hired.yml](.github/ISSUE_TEMPLATE/i-got-hired.yml)
- [.github/workflows/hired-wall.yml](.github/workflows/hired-wall.yml)
- [HIRED.md](HIRED.md)
- [docs/hired-count.json](docs/hired-count.json)
- [docs/hired-wall.svg](docs/hired-wall.svg)
- [hired-share.mjs](hired-share.mjs)
- [hired-wall-build.mjs](hired-wall-build.mjs)
- [tests/fixtures/avatar-8x8.png](tests/fixtures/avatar-8x8.png)
- [tests/hired-wall.test.mjs](tests/hired-wall.test.mjs)

</details>



The **Hired Wall** is a public ledger and visualization system that celebrates successful job placements achieved using career-ops. It implements a privacy-first, human-in-the-loop workflow where users opt-in to share their stories, which are then cryptographically linked to permanent ledger entries.

This page provides a high-level overview of the Hired Wall feature and its opt-in sharing pipeline. For detailed technical information, refer to the child pages:
*   [HIRED.md Ledger & Sharing Flow](#11.1) covers the `hired-share.mjs` opt-in success sharing, the `HIRED.md` entry format, the `i-got-hired` issue template, and the TUI hired win flow.
*   [Wall Rendering & CI Automation](#11.2) details `hired-wall-build.mjs` SVG generation, `docs/hired-count.json`, and the `hired-wall.yml` workflow that rebuilds the wall.

## System Architecture & Data Flow

The Hired Wall operates as a pipeline starting from a user's local `applications.md` tracker and ending in a synchronized set of public surfaces (ledger, README badge, and SVG strip).

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **The Ledger** | `HIRED.md` | [HIRED.md:1-18]() |
| **Public Counter** | `hired-count.json` | [docs/hired-count.json:1-4]() |
| **Visual Strip** | `hired-wall.svg` | [docs/hired-wall.svg:1-13]() |
| **Opt-in Assistant** | `hired-share.mjs` | [hired-share.mjs:12-16]() |
| **Wall Builder** | `hired-wall-build.mjs` | [hired-wall-build.mjs:3-10]() |
| **Automation** | `hired-wall.yml` | [.github/workflows/hired-wall.yml:1-16]() |

### Success Sharing Data Flow

The following diagram illustrates how a successful hire moves from a local tracker to the public wall.

```mermaid
graph TD
    subgraph "Local User Environment"
        A["applications.md (Status: Hired)"] --> B["hired-share.mjs"]
        B --> C["GitHub Issue Template (i-got-hired.yml)"]
    end

    subgraph "GitHub Repository (Public)"
        C --> D["New Issue (Label: hired)"]
        D -- "Maintainer Audit" --> E["Label: hired-verified"]
        E --> F["hired-wall.yml (Workflow)"]
        F --> G["hired-wall-build.mjs"]
        G --> H["HIRED.md (Ledger)"]
        G --> I["docs/hired-count.json"]
        G --> J["docs/hired-wall.svg"]
    end
```
**Sources:** [hired-share.mjs:3-10](), [.github/workflows/hired-wall.yml:1-11](), [hired-wall-build.mjs:3-10]()

## The HIRED.md Ledger

`HIRED.md` acts as the canonical flat-file database for the wall. It uses machine-readable HTML comments (ledger lines) to store metadata, followed by human-readable Markdown cards [hired-wall-build.mjs:5-10](). For details on its structure and how entries are managed, see [HIRED.md Ledger & Sharing Flow](#11.1).

### Ledger Entry Structure
Each entry follows a strict regex-backed format, for example:
`<!-- hire n=7 level=handle handle=logumani2112 role="..." sector="..." weeks=4 link="..." -->` [hired-wall-build.mjs:49-65]()

### Privacy Levels
The system supports three levels of anonymity, configured via the `level` attribute:
1.  **handle**: Full credit, showing GitHub handle and avatar [hired-wall-build.mjs:85-86]().
2.  **role**: Shows only the role, sector, and geography; hides the GitHub handle [hired-wall-build.mjs:87-89]().
3.  **count**: The hire is added to the total count, but no card is rendered [hired-wall-build.mjs:84]().

**Sources:** [HIRED.md:8-10](), [hired-wall-build.mjs:36-39](), [hired-wall-build.mjs:81-97]()

## Hired Share Assistant (`hired-share.mjs`)

This script helps users draft their success stories without telemetry. It scans the local `applications.md` for rows with a `Hired` status [hired-share.mjs:66-85](). This script is a key part of the opt-in sharing pipeline. For more information, see [HIRED.md Ledger & Sharing Flow](#11.1).

### Key Functions
*   `hiredRows(trackerText)`: Parses the tracker to find candidates for the wall [hired-share.mjs:66-73]().
*   `weeksFromScanHistory(scanHistoryText, endIso)`: Calculates the "time to hire" by comparing the offer date against the first time the job was seen in `scan-history.tsv` [hired-share.mjs:94-105]().
*   `buildIssueUrl(data)`: Constructs a pre-filled GitHub Issue URL using the `i-got-hired.yml` template, ensuring no data leaves the machine until the user clicks "Submit" [hired-share.mjs:112-127]().

**Sources:** [hired-share.mjs:3-10](), [hired-share.mjs:66-127]()

## Wall Builder (`hired-wall-build.mjs`)

The builder is responsible for maintaining synchronization between the ledger and derived assets. This includes generating the visual components of the Hired Wall. For a detailed explanation of its functions, refer to [Wall Rendering & CI Automation](#11.2).

### Core Logic
*   **Ledger Parsing**: `parseLedger()` extracts metadata from `HIRED.md` comments [hired-wall-build.mjs:52-65]().
*   **Card Rendering**: `renderCard()` generates the Markdown representation for the ledger [hired-wall-build.mjs:82-97]().
*   **SVG Generation**: `buildSvg()` creates `docs/hired-wall.svg`. To bypass GitHub's SVG sanitization (which blocks external images), it inlines user avatars as Base64 data URIs [hired-wall-build.mjs:23-27](), [hired-wall-build.mjs:131-138]().
*   **Sanitization**: The builder enforces a storage boundary, neutralizing hostile HTML/Markdown in untrusted issue fields before they are written to the ledger [tests/hired-wall.test.mjs:74-93]().

### SVG Layout
The SVG strip displays the three most recent stories. If fewer than three stories exist, it renders invitation placeholders [tests/hired-wall.test.mjs:62-72]().

**Sources:** [hired-wall-build.mjs:1-27](), [hired-wall-build.mjs:105-127](), [docs/hired-wall.svg:1-32]()

## CI Workflow (`hired-wall.yml`)

The wall is updated automatically when a maintainer applies the `hired-verified` label to a success story issue. This workflow is crucial for the automated rendering and maintenance of the Hired Wall. For more details, see [Wall Rendering & CI Automation](#11.2).

### Execution Steps
1.  **Verification Gate**: Checks if the user explicitly checked the permission box in the issue body [ .github/workflows/hired-wall.yml:55-58]().
2.  **Field Extraction**: Parses the issue form (YAML-based) to extract `role`, `sector`, `geo`, and `story` [ .github/workflows/hired-wall.yml:46-84]().
3.  **Idempotency Check**: Uses `grep` to ensure the same issue link isn't added twice [ .github/workflows/hired-wall.yml:101-111]().
4.  **Atomic Commit**: Updates `HIRED.md`, `docs/hired-count.json`, and `docs/hired-wall.svg` in a single commit by the `@careerops-ledger` bot [ .github/workflows/hired-wall.yml:112-124]().

**Sources:** [.github/workflows/hired-wall.yml:1-31](), [.github/workflows/hired-wall.yml:112-134]()

## Integrity & Constraints

The system maintains several invariants verified by `tests/hired-wall.test.mjs`:
*   **Permanence**: Numbers are never reused. If a story is withdrawn, the entry is marked "withdrawn" but the count remains [HIRED.md:8-10](), [tests/hired-wall.test.mjs:40-44]().
*   **Consistency**: The count in `docs/hired-count.json` must exactly match the number of `<!-- hire ... -->` comments in `HIRED.md` [hired-wall-build.mjs:18-20](), [tests/hired-wall.test.mjs:46-54]().
*   **Security**: Only links from `github.com` or `santifer.io` are permitted in the ledger to prevent phishing [tests/hired-wall.test.mjs:98-106]().

**Sources:** [tests/hired-wall.test.mjs:1-109](), [HIRED.md:1-10]()

---

