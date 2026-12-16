<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page Modernization Command Suite · fetched 2026-11-22 -->

# Modernization Command Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-modernization/.claude-plugin/plugin.json](plugins/code-modernization/.claude-plugin/plugin.json)
- [plugins/code-modernization/CHANGELOG.md](plugins/code-modernization/CHANGELOG.md)
- [plugins/code-modernization/README.md](plugins/code-modernization/README.md)
- [plugins/code-modernization/agents/architecture-critic.md](plugins/code-modernization/agents/architecture-critic.md)
- [plugins/code-modernization/agents/test-engineer.md](plugins/code-modernization/agents/test-engineer.md)
- [plugins/code-modernization/commands/modernize-assess.md](plugins/code-modernization/commands/modernize-assess.md)
- [plugins/code-modernization/commands/modernize-brief.md](plugins/code-modernization/commands/modernize-brief.md)
- [plugins/code-modernization/commands/modernize-preflight.md](plugins/code-modernization/commands/modernize-preflight.md)
- [plugins/code-modernization/commands/modernize-reimagine.md](plugins/code-modernization/commands/modernize-reimagine.md)
- [plugins/code-modernization/commands/modernize-status.md](plugins/code-modernization/commands/modernize-status.md)
- [plugins/code-modernization/commands/modernize-transform.md](plugins/code-modernization/commands/modernize-transform.md)
- [plugins/code-modernization/commands/modernize-uplift.md](plugins/code-modernization/commands/modernize-uplift.md)
- [plugins/code-modernization/commands/modernize.md](plugins/code-modernization/commands/modernize.md)

</details>



## Purpose and scope

The `code-modernization` plugin guides a legacy system through discovery, planning, implementation, and verification. Its three build methods are `uplift`, `transform`, and `reimagine`; the workflow also includes human review and approval checkpoints. The source tree is treated as read-only, while analysis and modernization outputs go to `analysis/<system>/` and `modernized/` [plugins/code-modernization/README.md:1-3]()[plugins/code-modernization/README.md:17-29](). This page covers the command sequence, approval gates, and build-method distinctions [plugins/code-modernization/README.md:30-49]().

Sources: [plugins/code-modernization/README.md:1-3](), [plugins/code-modernization/README.md:17-29](), [plugins/code-modernization/README.md:30-49]()

---

## Sequence of Modernize Commands

The standard path begins with `/code-modernization:modernize`, which records the user’s goal in `analysis/<system>/INTENT.md`. The subsequent commands consume that intent and produce analysis, planning, implementation, and verification artifacts [plugins/code-modernization/commands/modernize.md:49-68]()[plugins/code-modernization/README.md:34-45](). Use `/code-modernization:modernize-status <system>` to inspect progress and get the recommended next command; it can also refresh `REPORT.html` [plugins/code-modernization/commands/modernize-status.md:7-10]()[plugins/code-modernization/commands/modernize-status.md:48-57]().

| Order | Command | Main purpose and output |
|---|---|---|
| 0 | `/code-modernization:modernize` | Collects the goal and constraints and writes `INTENT.md`; directs the user to preflight [plugins/code-modernization/commands/modernize.md:25-68](). |
| 1 | `/code-modernization:modernize-preflight <system> [target-stack] [--source <path>]` | Records human answers, checks the environment and source completeness, and reports readiness issues in `PREFLIGHT.md` [plugins/code-modernization/commands/modernize-preflight.md:7-15]()[plugins/code-modernization/commands/modernize-preflight.md:17-31]()[plugins/code-modernization/commands/modernize-preflight.md:33-64](). |
| 2 | `/code-modernization:modernize-assess <system>` | Produces an inventory and assessment of the system, including complexity, technical debt, security findings, and a recommended modernization pattern [plugins/code-modernization/README.md:37-39]()[plugins/code-modernization/commands/modernize-assess.md:59-98](). |
| 3 | `/code-modernization:modernize-map <system>` | Produces a topology and interactive system map [plugins/code-modernization/README.md:38-40]()[plugins/code-modernization/commands/modernize-status.md:19-23](). |
| 4 | `/code-modernization:modernize-extract-rules <system>` | Extracts testable business rules with source citations; the rules are re-checked by a second agent [plugins/code-modernization/README.md:40-42](). |
| 4b | `/code-modernization:modernize-review <system>` | Lets a person confirm or correct flagged rules; review results are inputs to the brief and build [plugins/code-modernization/README.md:40-42]()[plugins/code-modernization/commands/modernize-brief.md:20-23](). |
| 5 | `/code-modernization:modernize-brief <system> [target-stack]` | Synthesizes discovery into `MODERNIZATION_BRIEF.md`, the phased plan used by the build commands [plugins/code-modernization/commands/modernize-brief.md:7-18]()[plugins/code-modernization/commands/modernize-brief.md:46-48](). |
| 6 | One of `/code-modernization:modernize-uplift`, `/code-modernization:modernize-transform`, or `/code-modernization:modernize-reimagine` | Executes the approved modernization approach [plugins/code-modernization/README.md:42-45](). |
| 7 | `/code-modernization:modernize-verify <system>` | Re-checks the result and computes a verdict for each module from current evidence [plugins/code-modernization/README.md:44-62](). |
| 8 | `/code-modernization:modernize-harden <system>` | Scans the legacy system and produces a reviewed security patch for a person to apply [plugins/code-modernization/README.md:44-49](). |

The sequence is not a requirement to proceed straight through every stage. Each step can stand alone, and users can stop to review its outputs. For an “understand it first” goal, the path ends after the brief rather than rebuilding code [plugins/code-modernization/README.md:19-19]()[plugins/code-modernization/README.md:30-32]().

### Pipeline sequence

The diagram shows the principal path. Rule review is conditional on flagged rules, while the build stage branches into exactly one of the three methods. Verification follows a build; hardening is a subsequent security step [plugins/code-modernization/README.md:34-49]().

```mermaid
flowchart TD
  M["/code-modernization:modernize"] --> I["analysis/<system>/INTENT.md"]
  I --> PF["/code-modernization:modernize-preflight"]
  PF --> A["/code-modernization:modernize-assess"]
  A --> MP["/code-modernization:modernize-map"]
  MP --> ER["/code-modernization:modernize-extract-rules"]
  ER --> RV["/code-modernization:modernize-review when needed"]
  RV --> B["/code-modernization:modernize-brief"]
  B --> G["Human approves brief"]
  G --> U["/code-modernization:modernize-uplift"]
  G --> T["/code-modernization:modernize-transform"]
  G --> R["/code-modernization:modernize-reimagine"]
  U --> V["/code-modernization:modernize-verify"]
  T --> V
  R --> V
  V --> H["/code-modernization:modernize-harden"]
```

Sources: [plugins/code-modernization/README.md:19-19](), [plugins/code-modernization/README.md:30-49]()

### Bridge diagram: discovery concepts to code entities

This diagram connects user-facing concepts to the command files and artifacts that carry them through the workflow. The command files specify how the workflow uses `INTENT.md`, `PREFLIGHT.md`, and `MODERNIZATION_BRIEF.md` [plugins/code-modernization/commands/modernize.md:49-68]()[plugins/code-modernization/commands/modernize-preflight.md:60-64]()[plugins/code-modernization/commands/modernize-brief.md:46-48]().

```mermaid
flowchart LR
  subgraph NLS["Natural Language Space"]
    Goal["User goal and constraints"]
    Readiness["Environment readiness and scope"]
    Plan["Phased plan for approval"]
    Rules["Business rules and human verdicts"]
  end
  subgraph CES["Code Entity Space"]
    Modernize["commands/modernize.md"]
    Intent["analysis/<system>/INTENT.md"]
    Preflight["commands/modernize-preflight.md"]
    Pref["analysis/<system>/PREFLIGHT.md"]
    BriefCmd["commands/modernize-brief.md"]
    Brief["analysis/<system>/MODERNIZATION_BRIEF.md"]
    Review["commands/modernize-review"]
    Reviews["analysis/<system>/RULE_REVIEWS.json"]
  end
  Goal --> Modernize --> Intent
  Readiness --> Preflight --> Pref
  Plan --> BriefCmd --> Brief
  Rules --> Review --> Reviews
  Intent --> BriefCmd
  Pref --> BriefCmd
  Reviews --> BriefCmd
```

Sources: [plugins/code-modernization/commands/modernize.md:49-68](), [plugins/code-modernization/commands/modernize-preflight.md:60-64](), [plugins/code-modernization/commands/modernize-brief.md:7-33]()

---

## The Human-in-the-Loop (HITL) Approval Gate

Human decisions are part of the workflow, not inferred from source code. The README identifies decisions at preflight, rule review, brief approval, proof-difference acceptance, proof sign-off, and security-patch application [plugins/code-modernization/README.md:49-49]().

- **Preflight answers:** `/code-modernization:modernize-preflight` asks five questions about system scope, local build and test capability, bespoke build infrastructure, prior modernization attempts, and off-limits code. Answers are recorded verbatim in the `Answers` section of `PREFLIGHT.md`; unanswered questions remain open items [plugins/code-modernization/commands/modernize-preflight.md:33-64]().
- **Rule review:** `/code-modernization:modernize-review` records a person’s verdicts on individual rules. The brief must not treat rules marked `wrong` or `discuss` as settled behavior; it lists them as open questions and blocks the phase covering the affected module [plugins/code-modernization/README.md:40-42]()[plugins/code-modernization/commands/modernize-brief.md:20-23]().
- **Brief approval:** `/code-modernization:modernize-brief` writes `analysis/<system>/MODERNIZATION_BRIEF.md`, which defines objectives, target architecture, versions, and phased execution. The build must not begin until the plan is approved [plugins/code-modernization/commands/modernize-brief.md:7-18]()[plugins/code-modernization/commands/modernize-brief.md:46-55]()[plugins/code-modernization/README.md:42-44]().
- **Build-plan approval:** `transform` presents its plan and stops before writing implementation code until the user explicitly approves [plugins/code-modernization/commands/modernize-transform.md:43-51](). `reimagine` has a separate architecture approval checkpoint and must not scaffold services until the user explicitly approves [plugins/code-modernization/commands/modernize-reimagine.md:61-65]().
- **Proof decisions:** Verification reports differences and human decisions that remain open; a person accepts differences and signs off on the proof rather than having the plugin decide on their behalf [plugins/code-modernization/README.md:49-62]().
- **Security patch:** `modernize-harden` produces a reviewed patch that the person applies themselves [plugins/code-modernization/README.md:44-49]().

The brief is an execution contract: build commands locate the matching phase and honor its scope, entry criteria, exit criteria, and user edits. An unmet entry criterion is the next task, not a reason to silently re-plan [plugins/code-modernization/commands/modernize-brief.md:72-97]()[plugins/code-modernization/commands/modernize-transform.md:43-46]()[plugins/code-modernization/commands/modernize-uplift.md:58-64]()[plugins/code-modernization/commands/modernize-reimagine.md:15-19]().

Sources: [plugins/code-modernization/README.md:40-49](), [plugins/code-modernization/README.md:53-62](), [plugins/code-modernization/commands/modernize-preflight.md:33-64](), [plugins/code-modernization/commands/modernize-brief.md:20-23](), [plugins/code-modernization/commands/modernize-brief.md:72-97](), [plugins/code-modernization/commands/modernize-transform.md:43-51](), [plugins/code-modernization/commands/modernize-uplift.md:58-64](), [plugins/code-modernization/commands/modernize-reimagine.md:15-19](), [plugins/code-modernization/commands/modernize-reimagine.md:61-65]()

---

## The Three Modernization Methods

The brief selects a build command based on the goal: a newer version of the same technology uses `uplift`; a rewrite in another technology uses `transform`; and a rebuild on a new architecture uses `reimagine` [plugins/code-modernization/commands/modernize.md:32-47]()[plugins/code-modernization/commands/modernize-brief.md:24-27](). These methods differ in how they treat the existing code and how work is organized [plugins/code-modernization/commands/modernize-uplift.md:7-14]()[plugins/code-modernization/commands/modernize-transform.md:7-14]()[plugins/code-modernization/commands/modernize-reimagine.md:11-19]().

### 1. Uplift (`/code-modernization:modernize-uplift`)

`uplift` moves code to a newer version of the same stack. It preserves the existing structure and aims for the smallest changes that compile and behave identically on the target [plugins/code-modernization/commands/modernize-uplift.md:7-14]().

- **Version and toolchain checks:** The command pins source and target versions, checks whether the target runtime and existing test suite work, and identifies whether ecosystem migration tools are present and have actually run [plugins/code-modernization/commands/modernize-uplift.md:23-55]().
- **Working copy:** The recommended approach copies the whole solution to `modernized/$system-uplifted/`, preserving project references while leaving `legacy/$system` as the baseline. A user may choose a Git worktree for a large Git-tracked source [plugins/code-modernization/commands/modernize-uplift.md:66-77]().
- **Order of work:** The default project order is leaf-first, with exceptions for shared test infrastructure and cross-cutting dependency changes [plugins/code-modernization/commands/modernize-uplift.md:79-86](). The brief also requires an uplift `DELTA_CATALOG.md` before it can plan version-delta sequencing [plugins/code-modernization/commands/modernize-brief.md:34-40]().
- **Equivalence:** Where both runtimes can execute, the same test suite can run against both. If the legacy runtime cannot run locally, equivalence falls back to recorded outputs and must be labelled accordingly [plugins/code-modernization/commands/modernize-uplift.md:16-21]()[plugins/code-modernization/commands/modernize-uplift.md:32-42]().

Sources: [plugins/code-modernization/commands/modernize-uplift.md:7-21](), [plugins/code-modernization/commands/modernize-uplift.md:23-55](), [plugins/code-modernization/commands/modernize-uplift.md:66-86](), [plugins/code-modernization/commands/modernize-brief.md:34-40]()

### 2. Transform (`/code-modernization:modernize-transform`)

`transform` rewrites one legacy module in a different target stack. It is described as a vertical slice of a strangler-fig approach, with output under `modernized/$system/$module/` [plugins/code-modernization/commands/modernize-transform.md:7-14]().

- **Plan gate:** The command checks that the target toolchain is available, reads the applicable brief and business rules, presents scope and proof strategy, and waits for explicit approval before writing code [plugins/code-modernization/commands/modernize-transform.md:16-27]()[plugins/code-modernization/commands/modernize-transform.md:43-51]().
- **Characterization tests first:** The `test-engineer` agent writes tests from observed legacy behavior before implementation; each test names the `RULE-NNN` rules it pins [plugins/code-modernization/commands/modernize-transform.md:53-61]()[plugins/code-modernization/agents/test-engineer.md:7-24]().
- **Idiomatic implementation:** The implementation is written to the target stack’s idioms, rather than mirroring legacy structure [plugins/code-modernization/commands/modernize-transform.md:63-69]().
- **Proof checks:** Tests must execute cases, must fail when the oracle is missing, and must be shown to detect an intentional break. If the legacy system can run, both systems run on the same inputs and the comparison script processes the recorded outputs [plugins/code-modernization/commands/modernize-transform.md:71-91]()[plugins/code-modernization/agents/test-engineer.md:28-43]().

Sources: [plugins/code-modernization/commands/modernize-transform.md:7-14](), [plugins/code-modernization/commands/modernize-transform.md:16-27](), [plugins/code-modernization/commands/modernize-transform.md:43-69](), [plugins/code-modernization/commands/modernize-transform.md:71-91](), [plugins/code-modernization/agents/test-engineer.md:7-43]()

### 3. Reimagine (`/code-modernization:modernize-reimagine`)

`reimagine` rebuilds from extracted intent on a new architecture. It treats the legacy system as a specification source rather than a structural template [plugins/code-modernization/commands/modernize-reimagine.md:7-13]().

- **Specification mining:** The command reuses existing discovery artifacts where available and writes `AI_NATIVE_SPEC.md`, covering capabilities, domain model, interface contracts, non-functional requirements, and a behavior contract [plugins/code-modernization/commands/modernize-reimagine.md:21-40]().
- **Checkpoint 1 — priorities:** A person identifies which capabilities are priority requirements and whether any should be dropped; the answer is recorded in the specification [plugins/code-modernization/commands/modernize-reimagine.md:42-45]().
- **Architecture and critique:** The command produces a target architecture and has `architecture-critic` review it for missed requirements, over-engineering, scaling risks, alternatives, and version-recording gaps [plugins/code-modernization/commands/modernize-reimagine.md:47-59]()[plugins/code-modernization/agents/architecture-critic.md:11-26]().
- **Checkpoint 2 — approval:** The user reviews the architecture and any unverified target versions. Scaffolding is blocked until explicit approval [plugins/code-modernization/commands/modernize-reimagine.md:61-65]().
- **Scaffolding:** After approval, the command can use the `code-modernization:modernize-reimagine-scaffold` workflow to scaffold services in separate output directories. It reports service totals, pending rule IDs, and blockers [plugins/code-modernization/commands/modernize-reimagine.md:67-98]().

Sources: [plugins/code-modernization/commands/modernize-reimagine.md:7-13](), [plugins/code-modernization/commands/modernize-reimagine.md:21-45](), [plugins/code-modernization/commands/modernize-reimagine.md:47-65](), [plugins/code-modernization/commands/modernize-reimagine.md:67-98](), [plugins/code-modernization/agents/architecture-critic.md:11-26]()

---

## Technical Implementation & Data Flow

### Bridge diagram: execution concepts to code entities

The command files define method-specific orchestration, while `test-engineer.md` describes characterization-test principles. The plugin manifest also declares user settings for the system, modernization track, progress pane, and legacy directory [plugins/code-modernization/commands/modernize-uplift.md:23-42]()[plugins/code-modernization/commands/modernize-transform.md:53-91]()[plugins/code-modernization/commands/modernize-reimagine.md:21-98]()[plugins/code-modernization/agents/test-engineer.md:11-43]()[plugins/code-modernization/.claude-plugin/plugin.json:9-55]().

```mermaid
flowchart LR
  subgraph NLS["Natural Language Space"]
    UpliftIntent["Keep code; move to a newer stack version"]
    TransformIntent["Rewrite a module; preserve observed behavior"]
    ReimagineIntent["Rebuild from intent on a new architecture"]
    ProofIntent["Check the result against evidence"]
  end
  subgraph CES["Code Entity Space"]
    UpliftCmd["commands/modernize-uplift.md"]
    DeltaCatalog["analysis/<system>/DELTA_CATALOG.md"]
    TransformCmd["commands/modernize-transform.md"]
    TestEngineer["agents/test-engineer.md"]
    TransformTests["modernized/$system/$module/src/test/"]
    ReimagineCmd["commands/modernize-reimagine.md"]
    AiSpec["analysis/$system/AI_NATIVE_SPEC.md"]
    ScaffoldWorkflow["workflows/reimagine-scaffold.js"]
    CompareScript["scripts/compare.py"]
    ProofPack["scripts/proof_pack.py"]
    VerifyCmd["/code-modernization:modernize-verify"]
  end
  UpliftIntent --> UpliftCmd --> DeltaCatalog
  TransformIntent --> TransformCmd --> TestEngineer --> TransformTests
  ReimagineIntent --> ReimagineCmd --> AiSpec --> ScaffoldWorkflow
  TransformTests --> CompareScript
  ProofIntent --> VerifyCmd --> ProofPack
```

Sources: [plugins/code-modernization/commands/modernize-uplift.md:23-42](), [plugins/code-modernization/commands/modernize-transform.md:53-91](), [plugins/code-modernization/commands/modernize-reimagine.md:21-98](), [plugins/code-modernization/agents/test-engineer.md:11-43](), [plugins/code-modernization/README.md:53-62]()

### Evidence flow and verification

`modernize-verify` is intended to run after a build, ideally in a fresh session, and re-checks evidence rather than trusting build notes. The README describes evidence including clean test runs, old/new output comparisons where possible, newly generated inputs, tests that can fail, and execution of tests for critical business rules [plugins/code-modernization/README.md:51-60]().

`proof_pack.py` computes a module verdict from evidence. The verdict is `PROVEN`, `PARTLY PROVEN`, or `NOT PROVEN`; it is recomputed from current evidence, and unresolved human decisions remain waiting for a person [plugins/code-modernization/README.md:61-62]().

```mermaid
flowchart TD
  Build["Uplift, transform, or reimagine output"] --> Verify["/code-modernization:modernize-verify"]
  Verify --> Tests["Clean test run and runner evidence"]
  Verify --> Compare["Old/new outputs on shared inputs where possible"]
  Verify --> NewInputs["Generated inputs and comparison results"]
  Verify --> Rules["Critical business rules linked to executed tests"]
  Tests --> ProofPack["scripts/proof_pack.py"]
  Compare --> ProofPack
  NewInputs --> ProofPack
  Rules --> ProofPack
  ProofPack --> Verdict["PROVEN, PARTLY PROVEN, or NOT PROVEN"]
  Verdict --> Human["Human accepts differences and signs proof"]
```

Sources: [plugins/code-modernization/README.md:51-62]()

### State inspection

`modernize-status` inventories artifacts and modification times, flags stale outputs, checks secrets hygiene, and ends with the furthest completed stage, stale items, and one next command. Its stage inventory includes `INTENT.md`, `PREFLIGHT.md`, `ASSESSMENT.md`, `topology.json`, `BUSINESS_RULES.md`, `RULE_REVIEWS.json`, `MODERNIZATION_BRIEF.md`, build outputs, `EQUIVALENCE.json`, and `VERIFICATION.md` [plugins/code-modernization/commands/modernize-status.md:12-31]()[plugins/code-modernization/commands/modernize-status.md:33-57]().

Sources: [plugins/code-modernization/commands/modernize-status.md:7-10](), [plugins/code-modernization/commands/modernize-status.md:12-57]()

---

